"""安全的数学表达式求值。AST 白名单方式，禁止任意调用与属性访问。"""
from __future__ import annotations

import ast
import math
import operator as op

_BIN_OPS = {
    ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv, ast.Mod: op.mod, ast.Pow: op.pow,
}
_UNARY_OPS = {ast.UAdd: op.pos, ast.USub: op.neg}

_FUNCTIONS = {
    "abs": abs, "round": round, "min": min, "max": max,
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10, "exp": math.exp,
    "sin": math.sin, "cos": math.cos, "tan": math.tan, "pi": math.pi, "e": math.e,
}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"不允许的常量: {node.value!r}")
    if isinstance(node, ast.BinOp):
        fn = _BIN_OPS.get(type(node.op))
        if not fn:
            raise ValueError(f"不允许的运算: {type(node.op).__name__}")
        return fn(_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp):
        fn = _UNARY_OPS.get(type(node.op))
        if not fn:
            raise ValueError(f"不允许的一元运算: {type(node.op).__name__}")
        return fn(_eval(node.operand))
    if isinstance(node, ast.Name):
        if node.id in _FUNCTIONS:
            return _FUNCTIONS[node.id]
        raise ValueError(f"未知标识符: {node.id}")
    if isinstance(node, ast.Call):
        fn = _eval(node.func)
        if fn not in _FUNCTIONS.values():
            raise ValueError("只允许调用白名单函数")
        return fn(*[_eval(a) for a in node.args])
    raise ValueError(f"不允许的语法: {type(node).__name__}")


def run(expression: str) -> str:
    tree = ast.parse(expression, mode="eval")
    result = _eval(tree)
    return str(result)

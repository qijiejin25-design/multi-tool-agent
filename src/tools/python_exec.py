"""受限 Python 表达式执行。AST 白名单，禁止 IO / 导入 / 属性访问。
仅作演示，不可用于生产；生产应使用 firejail/Docker 沙箱。"""
from __future__ import annotations

import ast

_ALLOWED_NODES = {
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare,
    ast.IfExp, ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Set,
    ast.Name, ast.Load, ast.Store, ast.Call, ast.keyword,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
    ast.UAdd, ast.USub, ast.Not,
    ast.And, ast.Or,
    ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn,
    ast.Subscript, ast.Slice, ast.Index,  # type: ignore[attr-defined]
    ast.comprehension, ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.DictComp,
}

_SAFE_BUILTINS = {
    "abs": abs, "len": len, "max": max, "min": min, "sum": sum,
    "round": round, "sorted": sorted, "reversed": reversed,
    "range": range, "enumerate": enumerate, "zip": zip,
    "any": any, "all": all,
    "int": int, "float": float, "str": str, "bool": bool,
    "list": list, "dict": dict, "set": set, "tuple": tuple,
}


def _check(node):
    if type(node) not in _ALLOWED_NODES:
        raise ValueError(f"不允许的语法节点: {type(node).__name__}")
    if isinstance(node, ast.Name):
        # 拒绝下划线开头的标识符（如 __import__、__class__）
        if node.id.startswith("_"):
            raise ValueError("禁止访问下划线开头的标识符")
        # 未在白名单的 Load 必须由推导式 / 表达式本地定义；交给 eval 时若未定义自然报 NameError
    for child in ast.iter_child_nodes(node):
        _check(child)


def run(expression: str) -> str:
    tree = ast.parse(expression, mode="eval")
    _check(tree)
    result = eval(  # noqa: S307 — 已通过白名单校验
        compile(tree, "<python_exec>", "eval"),
        {"__builtins__": {}},
        dict(_SAFE_BUILTINS),
    )
    return repr(result)

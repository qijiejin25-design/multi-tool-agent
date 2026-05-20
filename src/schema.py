"""工具的 OpenAI Function Calling JSON Schema。"""
from __future__ import annotations

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "数学表达式求值，支持加减乘除幂、abs/round/sqrt/log/sin 等。例如 '22 * 9 / 5 + 32'。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "要计算的数学表达式"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "current_time",
            "description": "返回当前日期时间。可指定 IANA 时区，默认 Asia/Shanghai。",
            "parameters": {
                "type": "object",
                "properties": {
                    "tz": {"type": "string", "description": "时区，如 Asia/Shanghai、UTC、America/New_York"}
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "weather",
            "description": "查询城市当前天气。",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名，如 北京 / Shanghai"}
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_fetch",
            "description": "抓取 URL 网页的纯文本内容，剥离 HTML 标签。",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "http/https URL"},
                    "max_chars": {"type": "integer", "description": "最多返回多少字符，默认 4000"},
                },
                "required": ["url"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "file_read",
            "description": "读取 workspace/ 沙箱目录下的文件内容。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "相对 workspace/ 的文件路径"},
                    "max_chars": {"type": "integer", "description": "最多返回多少字符，默认 4000"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "python_exec",
            "description": "执行受限 Python 表达式（无 IO、无导入），用于复杂数据处理。例如 'sum([1,2,3])' 或 '[x*x for x in range(5)]'。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "要计算的 Python 表达式"}
                },
                "required": ["expression"],
            },
        },
    },
]

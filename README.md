# 多工具智能助手 Multi-Tool Agent

[![CI](https://github.com/qijiejin25-design/multi-tool-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/qijiejin25-design/multi-tool-agent/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![OpenAI](https://img.shields.io/badge/Function%20Calling-OpenAI%2FDeepSeek-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red)

一个基于 **Function / Tool Calling** 的多工具智能助手，演示标准的 **Agent Loop** 模式：用户提问 → LLM 自主选择工具 → 执行工具 → 把结果回喂给 LLM → 综合生成回答。支持多轮对话与多步工具调用。

提供 Streamlit Web UI 与 CLI 两种方式运行。

## 已注册的工具

| 工具 | 说明 |
|------|------|
| `calculator` | 安全的数学表达式求值（支持 `+ - * / ** %` 与常用函数） |
| `current_time` | 返回当前时间，可指定时区 |
| `weather` | 查询城市天气（默认 mock，配置 `WEATHER_API_KEY` 后用 wttr.in 真实数据） |
| `web_fetch` | 抓取 URL 网页文本，截取前 N 字符 |
| `file_read` | 读取沙箱目录 `workspace/` 下的本地文件 |
| `python_exec` | 执行受限 Python 表达式（只允许数学/数据处理，无 IO） |

## 技术栈

| 类别 | 技术 |
|------|------|
| LLM | OpenAI / DeepSeek（OpenAI 兼容协议） |
| Agent | 手写 Agent Loop（不依赖 LangChain，便于学习） |
| UI | Streamlit |
| 工具协议 | OpenAI Function Calling JSON Schema |
| HTTP | `httpx` |

## 目录结构

```
multi-tool-agent/
├── app.py                 # Streamlit UI
├── cli.py                 # 命令行 demo
├── requirements.txt
├── .env.example
├── src/
│   ├── agent.py           # Agent Loop 实现
│   ├── llm.py             # OpenAI 兼容客户端
│   ├── config.py
│   ├── schema.py          # 工具 → OpenAI Function 定义
│   └── tools/
│       ├── calculator.py
│       ├── current_time.py
│       ├── weather.py
│       ├── web_fetch.py
│       ├── file_io.py
│       └── python_exec.py
├── workspace/             # file_read 工具的沙箱目录
└── tests/
    └── test_tools.py
```

## 快速开始

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# 在 .env 中填入 DEEPSEEK_API_KEY 或 OPENAI_API_KEY
```

**Streamlit UI：**
```bash
streamlit run app.py
```

**CLI：**
```bash
python cli.py "今天上海天气怎么样？换算成华氏度告诉我。"
```

## Agent Loop 工作原理

```
┌─────────┐  user msg  ┌─────────┐
│  User   │ ─────────► │  LLM    │
└─────────┘            └────┬────┘
                            │
            ┌───────────────┴──────────────┐
            │                              │
       no tool                       tool_calls
            │                              │
            ▼                              ▼
       ┌────────┐                  ┌──────────────┐
       │ Answer │                  │ Execute Tool │
       └────────┘                  └──────┬───────┘
                                          │
                                          ▼ (loop, max N steps)
                                   ┌─────────────┐
                                   │ Feed result │
                                   │ back to LLM │
                                   └─────────────┘
```

伪代码：
```python
def run(user_input, history, max_steps=6):
    history.append({"role": "user", "content": user_input})
    for _ in range(max_steps):
        msg = llm.chat(history, tools=TOOL_SCHEMAS)
        if not msg.tool_calls:
            return msg.content                  # ★ 终止
        history.append(msg.dict())
        for tc in msg.tool_calls:
            result = TOOLS[tc.name](**tc.args)
            history.append({"role": "tool", ..., "content": result})
    return "已达最大步数"
```

## 示例对话

> **User**: 今天北京天气怎么样？换算成华氏度。
>
> **Agent**:
> 1. 调用 `current_time(tz="Asia/Shanghai")` → 2026-05-20 19:30
> 2. 调用 `weather(city="北京")` → 22℃ 多云
> 3. 调用 `calculator(expression="22 * 9 / 5 + 32")` → 71.6
> 4. 综合回答：北京今天 22℃（约 71.6℉），多云。

## 安全性

- `calculator` 和 `python_exec` 使用 AST 白名单，禁止 `import / open / exec / eval / __` 等危险操作
- `file_read` 限定在 `workspace/` 目录，禁止路径穿越
- `web_fetch` 限定 http/https 协议，超时 8 秒，截断 8KB

## 测试

```bash
pytest tests/ -v
```

工具层全部覆盖（无需 LLM Key 即可跑）。

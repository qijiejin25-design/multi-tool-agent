"""天气查询。默认 mock 数据；如设置 WEATHER_API_KEY 则走 wttr.in。"""
from __future__ import annotations

import httpx

from ..config import settings

_MOCK = {
    "北京": {"temp": 22, "desc": "多云"},
    "上海": {"temp": 25, "desc": "晴"},
    "广州": {"temp": 30, "desc": "雷阵雨"},
    "深圳": {"temp": 29, "desc": "多云转晴"},
    "杭州": {"temp": 24, "desc": "小雨"},
}


def run(city: str) -> str:
    if settings.weather_api_key:
        # wttr.in 不需要 key，但保留分支演示真实接入
        try:
            r = httpx.get(f"https://wttr.in/{city}", params={"format": "j1"}, timeout=8)
            r.raise_for_status()
            data = r.json()["current_condition"][0]
            return f"{city} 当前 {data['temp_C']}℃，{data['weatherDesc'][0]['value']}"
        except Exception as e:
            return f"[ERROR] 远程天气服务失败: {e}"

    item = _MOCK.get(city)
    if item:
        return f"{city} 当前 {item['temp']}℃，{item['desc']}（mock 数据）"
    return f"{city} 暂无 mock 数据，可设置 WEATHER_API_KEY 启用真实查询"

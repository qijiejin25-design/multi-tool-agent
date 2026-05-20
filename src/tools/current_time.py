"""返回指定时区的当前时间。"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def run(tz: str = "Asia/Shanghai") -> str:
    try:
        zone = ZoneInfo(tz)
    except ZoneInfoNotFoundError:
        return f"[ERROR] 未知时区: {tz}"
    now = datetime.now(zone)
    return now.strftime("%Y-%m-%d %H:%M:%S %Z")

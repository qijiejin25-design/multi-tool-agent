"""工具层全部覆盖。无需 LLM Key 即可跑。"""
import pytest

from src.tools import dispatch
from src.tools import calculator, current_time, file_io, python_exec, weather


def test_calculator_basic():
    assert calculator.run("1+2*3") == "7"
    assert calculator.run("sqrt(16)") == "4.0"
    assert calculator.run("22 * 9 / 5 + 32") == "71.6"


def test_calculator_rejects_dangerous():
    with pytest.raises(Exception):
        calculator.run("__import__('os').system('ls')")
    with pytest.raises(Exception):
        calculator.run("open('/etc/passwd').read()")


def test_python_exec_basic():
    assert python_exec.run("sum([1, 2, 3])") == "6"
    assert python_exec.run("[x*x for x in range(4)]") == "[0, 1, 4, 9]"


def test_python_exec_rejects_dangerous():
    with pytest.raises(Exception):
        python_exec.run("__import__('os')")
    with pytest.raises(Exception):
        python_exec.run("open('/etc/passwd')")


def test_current_time_default():
    out = current_time.run()
    assert "20" in out  # 至少含年份前缀


def test_current_time_invalid_tz():
    assert "ERROR" in current_time.run(tz="Mars/Phobos")


def test_weather_mock():
    out = weather.run(city="北京")
    assert "℃" in out and "北京" in out


def test_file_read_sandboxed():
    out = file_io.read(path="example.txt")
    assert "file_read" in out

    # 路径穿越
    out = file_io.read(path="../README.md")
    assert "ERROR" in out


def test_dispatch_unknown_tool():
    out = dispatch("nonexistent", {})
    assert "未知工具" in out


def test_dispatch_propagates_args():
    out = dispatch("calculator", {"expression": "10 + 5"})
    assert out == "15"

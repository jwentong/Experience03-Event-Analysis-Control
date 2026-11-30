from src.numbering import analyze_number
from src.hooks import detect_hook_events
import pytest

def test_self_call_case():
    # 自拟测试：验证自呼逻辑（主叫拨打自己的号码）
    dial_plan = ['1001', '1002', '1003', '1004']
    res = analyze_number('1001', dial_plan, '1001')
    assert res == 'SELF_CALL'

def test_hook_event_invalid():
    # 自拟测试：验证非法采样值抛出 ValueError
    with pytest.raises(ValueError):
        detect_hook_events({'1001': 0}, {'1001': 2})
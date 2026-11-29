"""自拟测试：覆盖摘挂机事件、号码分析、忙线保护和旧定时器忽略。"""
from src.hooks import detect_hook_events
from src.numbering import analyze_number
from src.runtime import Exchange
from src.scenarios import dial
from src.switch_engine import sample_frame, exchange_frame


def test_hook_and_number_basics():
    # 同一时刻多人变化时按用户编号排序，且只报告真正变化的用户
    events = detect_hook_events(
        {'1001': 1, '1002': 1, '1003': 0, '1004': 0},
        {'1001': 0, '1002': 0, '1003': 1, '1004': 0},
    )
    assert [e['user'] for e in events] == ['1001', '1002', '1003']
    assert [e['kind'] for e in events] == ['ONHOOK', 'ONHOOK', 'OFFHOOK']
    assert analyze_number('100', ['1001', '1002'], '1001') == 'INCOMPLETE'
    assert analyze_number('1009', ['1001', '1002'], '1001') == 'INVALID'


def test_busy_keeps_existing_call_and_bytes():
    s = Exchange()
    dial(s, '1001', '1002', 0)
    s.enqueue(800, 'OFFHOOK', '1002')
    s.run(900)
    assert s.calls['C1'].state == 'CONNECTED'
    # 第二个主叫拨打已被占用的 1002：应判 USER_BUSY，且原话路保持
    dial(s, '1003', '1002', 1000)
    s.run(1500)
    assert s.calls['C2'].reason == 'USER_BUSY'
    assert len(s.tables.pairs) == 1
    frame = sample_frame(0)
    out = exchange_frame(frame, s.tables)
    assert out[0, 1] == frame[0, 2] and out[0, 2] == frame[0, 1]


def test_stale_dial_timeout_ignored_after_ringing():
    s = Exchange()
    dial(s, '1001', '1002', 0)
    # 400ms 已振铃，5000ms 到期的旧收号定时器不能结束呼叫
    s.run(5000)
    assert s.calls['C1'].state == 'RINGING'
    assert s.calls['C1'].timer_kind == 'RING'

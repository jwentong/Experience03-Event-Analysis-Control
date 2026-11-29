"""自拟反例：号码分析边界与旧定时器不干扰已振铃呼叫。"""
from src.numbering import analyze_number
from src.runtime import Exchange
from src.scenarios import dial


def test_analyze_number_edge_cases():
    # 输入与预期：四位号码分析的各种边界。
    plan = ['1001', '1002', '1003', '1004']
    assert analyze_number('', plan, '1001') == 'INCOMPLETE'      # 空串是合法前缀
    assert analyze_number('1002', plan, '1001') == 'LOCAL'       # 完整合法号
    assert analyze_number('1001', plan, '1001') == 'SELF_CALL'   # 自呼
    assert analyze_number('10022', plan, '1001') == 'INVALID'    # 超过四位
    assert analyze_number('12x3', plan, '1001') == 'INVALID'     # 非法字符
    assert analyze_number('9', plan, '1001') == 'INVALID'        # 无匹配前缀


def test_old_dial_timeout_ignored_after_ringing():
    # 输入与预期：拨完 1002 进入 RINGING 后，旧的收号超时（5000ms）必须被忽略，
    # 状态保持 RINGING，被叫归属与话路都不被破坏。
    s = Exchange()
    dial(s)                       # 1001 摘机并拨 1002，400ms 时进入 RINGING
    s.run(5000)                   # 处理到 5000ms（旧 DIAL 超时恰好到达）
    assert s.calls['C1'].state == 'RINGING'
    assert s.owners['1002'] == 'C1'   # 被叫仍被该呼叫预留
    assert not s.tables.pairs         # 尚未接通，不应建立话路

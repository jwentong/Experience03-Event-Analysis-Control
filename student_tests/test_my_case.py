from src.numbering import analyze_number

def test_my_analyze_incomplete_prefix():
    """测试号码分析：输入10，存在前缀匹配，返回INCOMPLETE"""
    dial_plan = ["1001", "1002", "1003", "1004"]
    caller = 1001
    res = analyze_number("10", dial_plan, caller)
    assert res == "INCOMPLETE"

def test_my_analyze_selfcall():
    """测试号码分析：主叫1001拨打自己1001，返回SELF_CALL"""
    dial_plan = ["1001", "1002", "1003", "1004"]
    caller = 1001
    res = analyze_number("1001", dial_plan, caller)
    assert res == "SELF_CALL"

def test_my_analyze_invalid_nonexist():
    """测试号码分析：不存在本局号码返回INVALID"""
    dial_plan = ["1001", "1002", "1003", "1004"]
    caller = 1001
    res = analyze_number("9999", dial_plan, caller)
    assert res == "INVALID"

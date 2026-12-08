def analyze_number(digits, dial_plan, caller):
    """
    digits: str 已收集的拨号字符
    dial_plan: list[str] 本局四位号码列表
    caller: int 主叫号码
    返回：INCOMPLETE / LOCAL / SELF_CALL / INVALID
    """
    caller_str = str(caller)

    if digits == "":
        return "INCOMPLETE"

    if not digits.isdigit():
        return "INVALID"

    if len(digits) > 4:
        return "INVALID"

    if len(digits) == 4:
        if digits == caller_str:
            return "SELF_CALL"
        if digits in dial_plan:
            return "LOCAL"
        return "INVALID"

    # 1~3位，判断前缀匹配
    prefix_match = any(num.startswith(digits) for num in dial_plan)
    if prefix_match:
        return "INCOMPLETE"
    else:
        return "INVALID"

def analyze_number(digits, dial_plan, caller):
    """四位号码; 合法前缀返回INCOMPLETE; 完整合法号LOCAL; 自己的号SELF_CALL; 非法字符、无匹配前缀、超过四位INVALID。"""
    
    # 1. 超过 4 位肯定非法
    if len(digits) > 4:
        return "INVALID"
        
    # 2. 如果不是空字符串，且包含非数字字符，才是非法
    # （空字符串 '' 代表刚开始拨号，是合法的前缀）
    if digits and not digits.isdigit():
        return "INVALID"

    # 3. 长度为 4，判断是否自呼、是否合法
    if len(digits) == 4:
        if digits == caller:
            return "SELF_CALL"
        if digits in dial_plan:
            return "LOCAL"
        return "INVALID"

    # 4. 长度小于 4（包括 ''），只要有号码以它开头，就是 INCOMPLETE
    for num in dial_plan:
        if num.startswith(digits):
            return "INCOMPLETE"
            
    return "INVALID"
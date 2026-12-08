"""学生任务：四位号码；合法前缀返回INCOMPLETE，完整合法号LOCAL，自己的号SELF_CALL；非法字符、无匹配前缀、超过四位INVALID。"""

def analyze_number(digits,dial_plan,caller):
    if digits == "":
        return "INCOMPLETE"
    if not digits.isdigit():
        return "INVALID"

    prefix_set = {"1", "10", "100"}
    if digits in prefix_set:
        return "INCOMPLETE"

    if len(digits) < 4:
        return "INVALID"
    if len(digits) > 4:
        return "INVALID"

    if digits == str(caller):
        return "SELF_CALL"
    if digits in dial_plan:
        return "LOCAL"
    else:
        return "INVALID"
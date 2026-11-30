from src.numbering import analyze_number

def handle_call_event(c, e, s, actions):
    """按README状态表修改Call并调用框架服务"""
    if c is None or c.state == "ENDED":
        return

    kind = e['kind']
    user = e['user']

    # 主叫或被叫摘机
    if kind == "OFFHOOK":
        if user == c.caller and c.state == "COLLECTING":
            # 框架创建时默认已经是 COLLECTING，直接发动作挂定时器
            s.action(actions, "DIAL_TONE")
            s.arm(c, "DIAL", 5000)
            
        elif user == c.callee and c.state == "RINGING":
            # 被叫应答
            s.cancel(c)
            if s.activate(c):
                c.state = "CONNECTED"
                s.action(actions, "STOP_RING")
                s.action(actions, "CONNECT")
            else:
                s.finish(c, "NETWORK_BUSY")
                s.action(actions, "FAIL_TONE")

    # 挂机
    elif kind == "ONHOOK":
        if c.state in ("COLLECTING", "RINGING", "CONNECTED"):
            reason = "NORMAL_CLEAR" if c.state == "CONNECTED" else "CALLER_CANCEL"
            s.finish(c, reason)
            s.action(actions, "RELEASE")

    # 收号
    elif kind == "DIGIT":
        if user == c.caller and c.state == "COLLECTING":
            c.digits += str(e['value'])
            s.action(actions, "STOP_DIAL_TONE")
            
            # 框架的服务对象 s 里面自带了 s.numbers
            res = analyze_number(c.digits, s.numbers, c.caller)
            
            if res == "INCOMPLETE":
                pass
            elif res in ("INVALID", "SELF_CALL"):
                s.finish(c, res)
                s.action(actions, "FAIL_TONE")
            elif res == "LOCAL":
                if s.reserve(c, c.digits):
                    s.cancel(c)
                    c.state = "RINGING"
                    s.arm(c, "RING", 10000)
                    s.action(actions, "RING")
                    s.action(actions, "RINGBACK")
                else:
                    s.finish(c, "USER_BUSY")
                    s.action(actions, "BUSY_TONE")
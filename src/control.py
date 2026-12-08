
"""学生任务：按README状态表修改Call并调用框架服务；收号、忙线、振铃、应答激活真实话路、挂机释放。"""
from src.numbering import analyze_number

VALID_DIAL_PLAN = {"1001", "1002", "1003"}

def handle_call_event(c,e,s,actions):
    if c.state == "COLLECTING" and e["kind"] == "OFFHOOK":
        s.action(actions, "DIAL_TONE", subscriber=c.caller)
        s.arm(c, "DIAL", delay=5000)
        return

    elif c.state == "COLLECTING":
        if e["kind"] == "DIGIT":
            if len(c.digits) == 0:
                s.action(actions, "STOP_DIAL_TONE", subscriber=c.caller)
            c.digits += e["value"]
            res = analyze_number(c.digits, VALID_DIAL_PLAN, c.caller)
            
            if res == "INCOMPLETE":
                return
                
            elif res == "INVALID" or res == "SELF_CALL":
                s.action(actions, "FAIL_TONE", subscriber=c.caller)
                s.finish(c, reason=res)
                return
                
            elif res == "LOCAL":
                target = c.digits
                ok = s.reserve(c, target)
                if not ok:
                    s.action(actions, "BUSY_TONE", subscriber=c.caller)
                    s.finish(c, reason="USER_BUSY")
                    return
                
                c.state = "RINGING"
                c.callee = target
                s.action(actions, "RING", subscriber=target)
                s.action(actions, "RINGBACK", subscriber=c.caller)
                s.cancel(c) 
                s.arm(c, "RING", delay=10000)
                return
                
        elif e["kind"] == "ONHOOK":
            s.action(actions, "STOP_DIAL_TONE", subscriber=c.caller)
            s.finish(c, reason="CALLER_CANCEL")
            return

    elif c.state == "RINGING":
        if e["kind"] == "OFFHOOK":
            if e.get("user") == c.callee:
                s.cancel(c) 
                s.action(actions, "STOP_RING", subscriber=c.callee)
                s.action(actions, "STOP_RINGBACK", subscriber=c.caller)
                
                if s.activate(c):
                    s.action(actions, "CONNECT", caller=c.caller, callee=c.callee)
                    c.state = "CONNECTED"
                else:
                    s.action(actions, "FAIL_TONE", subscriber=c.caller)
                    s.finish(c, reason="NETWORK_BUSY")
                return
                
        elif e["kind"] == "ONHOOK":
            s.cancel(c)
            s.action(actions, "STOP_RING", subscriber=c.callee)
            s.action(actions, "STOP_RINGBACK", subscriber=c.caller)
            if e["user"] == c.caller:
                s.finish(c, reason="CALLER_CANCEL")
            else:
                s.finish(c, reason="CALLEE_CANCEL")
            return

    elif c.state == "CONNECTED":
        if e["kind"] == "ONHOOK":
            s.action(actions, "RELEASE", caller=c.caller, callee=c.callee)
            s.finish(c, reason="NORMAL_CLEAR")
            return

    elif c.state == "ENDED":
        return

from src.numbering import analyze_number


def handle_call_event(c, e, s, actions):
    evt_kind = e["kind"]
    cur_state = c.state
    dial_plan = ["1001", "1002", "1003", "1004"]

    if cur_state == "ENDED":
        return

    # 挂机事件 ONHOOK
    if evt_kind == "ONHOOK":
        if cur_state in ("COLLECTING", "RINGING"):
            s.finish(c, reason="CALLER_CANCEL")
            s.action(actions, "RELEASE")
        elif cur_state == "CONNECTED":
            s.finish(c, reason="NORMAL_CLEAR")
            s.action(actions, "RELEASE")
        c.state = "ENDED"
        return

    # RINGING状态：被叫OFFHOOK应答，优先匹配，直接return，不会流到后面OFFHOOK处理
    if cur_state == "RINGING":
        if evt_kind == "OFFHOOK" and e["user"] == c.callee:
            s.cancel(c)
            success = s.activate(c)
            if success:
                c.state = "CONNECTED"
                s.action(actions, "STOP_RING")
                s.action(actions, "CONNECT")
            else:
                s.finish(c, reason="NETWORK_BUSY")
                s.action(actions, "FAIL_TONE")
                c.state = "ENDED"
        return

    # COLLECTING，处理 DIGIT拨号
    if cur_state == "COLLECTING":
        if evt_kind == "DIGIT":
            c.digits += e["value"]
            s.action(actions, "STOP_DIAL_TONE")

            res = analyze_number(c.digits, dial_plan, int(c.caller))

            if res == "INCOMPLETE":
                return

            if res in ("INVALID", "SELF_CALL"):
                s.finish(c, reason=res)
                s.action(actions, "FAIL_TONE")
                c.state = "ENDED"
                return

            if res == "LOCAL":
                callee = c.digits
                ok = s.reserve(c, callee)
                if not ok:
                    s.finish(c, reason="USER_BUSY")
                    s.action(actions, "BUSY_TONE")
                    c.state = "ENDED"
                    return
                s.cancel(c)
                c.callee = callee
                c.state = "RINGING"
                s.arm(c, kind="RING", delay=10000)
                s.action(actions, "RING")
                s.action(actions, "RINGBACK")
        # =========关键修复点=========
        # 场景DIAL_TIMEOUT：状态已经是COLLECTING，收到OFFHOOK，digits为空，需要arm DIAL定时器
        if evt_kind == "OFFHOOK" and len(c.digits) == 0:
            s.action(actions, "DIAL_TONE")
            s.arm(c, kind="DIAL", delay=5000)
        return

    # 真正空闲状态进来的OFFHOOK（其他场景）
    if evt_kind == "OFFHOOK":
        c.state = "COLLECTING"
        s.action(actions, "DIAL_TONE")
        s.arm(c, kind="DIAL", delay=5000)
    return

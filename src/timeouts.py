def handle_timeout(c, e, s, actions):
    """校验token、timer_kind和当前状态"""
    if c is None or c.state == "ENDED":
        return

    # 直接通过字典访问，框架的入队参数是 token 和 value
    if e['token'] != c.timer or e['value'] != c.timer_kind:
        return
        
    if c.state == "COLLECTING" and e['value'] == "DIAL":
        s.finish(c, "DIAL_TIMEOUT")
        s.action(actions, "FAIL_TONE")
        
    elif c.state == "RINGING" and e['value'] == "RING":
        s.finish(c, "NO_ANSWER")
        s.action(actions, "STOP_RING")
        s.action(actions, "FAIL_TONE")
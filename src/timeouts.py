"""学生任务：校验token、timer_kind和当前状态，处理DIAL_TIMEOUT/NO_ANSWER；旧定时器不得影响已接通或结束呼叫。"""
def handle_timeout(c, e, s, actions):
    if c.timer != e.get("token"):
        return

    if c.state == "COLLECTING":
        s.action(actions, "FAIL_TONE", subscriber=c.caller)
        s.finish(c, reason="DIAL_TIMEOUT")
        return
        
    elif c.state == "RINGING":
        s.action(actions, "STOP_RING", subscriber=c.callee)
        s.action(actions, "STOP_RINGBACK", subscriber=c.caller)
        s.action(actions, "FAIL_TONE", subscriber=c.caller)
        s.finish(c, reason="NO_ANSWER")
        return
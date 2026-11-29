"""学生任务：校验token、timer_kind和当前状态，处理DIAL_TIMEOUT/NO_ANSWER；旧定时器不得影响已接通或结束呼叫。"""

def handle_timeout(c, e, s, actions):
    """校验token、timer_kind和当前状态，处理DIAL_TIMEOUT/NO_ANSWER；旧定时器不得影响已接通或结束呼叫。"""
    # 旧 token：定时器已被 cancel，忽略
    if e['token'] != c.timer:
        return
    # 类型不匹配：当前定时器种类与事件 value 不一致，忽略
    if e['value'] != c.timer_kind:
        return
    # 已结束的呼叫不再处理任何超时
    if c.state == 'ENDED':
        return

    if c.state == 'COLLECTING' and e['value'] == 'DIAL':
        s.finish(c, 'DIAL_TIMEOUT')
        s.action(actions, 'FAIL_TONE')
    elif c.state == 'RINGING' and e['value'] == 'RING':
        s.finish(c, 'NO_ANSWER')
        s.action(actions, 'STOP_RING')
        s.action(actions, 'FAIL_TONE')
    # 其余状态与定时器种类不匹配，保持不变

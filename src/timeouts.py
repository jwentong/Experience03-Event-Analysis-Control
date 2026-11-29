"""学生任务：校验token、timer_kind和当前状态，处理DIAL_TIMEOUT/NO_ANSWER；旧定时器不得影响已接通或结束呼叫。"""


def handle_timeout(c, e, s, actions):
    """校验token、timer_kind和当前状态，处理DIAL_TIMEOUT/NO_ANSWER；旧定时器不得影响已接通或结束呼叫。"""
    if c.state == 'ENDED':
        return
    if e.get('call_id') != c.call_id:
        return
    # 代次不匹配说明这个定时器已经被取消或替换，直接忽略
    if e.get('token') != c.timer:
        return
    if e.get('value') != c.timer_kind:
        return

    if e['value'] == 'DIAL':
        if c.state != 'COLLECTING':
            return
        s.finish(c, 'DIAL_TIMEOUT')
        s.action(actions, 'FAIL_TONE')
    elif e['value'] == 'RING':
        if c.state != 'RINGING':
            return
        s.finish(c, 'NO_ANSWER')
        s.action(actions, 'STOP_RING')
        s.action(actions, 'FAIL_TONE')

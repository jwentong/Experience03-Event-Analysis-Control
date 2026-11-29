"""学生任务：按README状态表修改Call并调用框架服务；收号、忙线、振铃、应答激活真实话路、挂机释放。"""
from src.numbering import analyze_number

def handle_call_event(c, e, s, actions):
    """按README状态表修改Call并调用框架服务；收号、忙线、振铃、应答激活真实话路、挂机释放。"""
    kind = e['kind']

    # ENDED 状态与无关事件保持不变
    if c.state == 'ENDED':
        return

    # 活动呼叫挂机：通话中 NORMAL_CLEAR，通话前 CALLER_CANCEL
    if kind == 'ONHOOK':
        reason = 'NORMAL_CLEAR' if c.state == 'CONNECTED' else 'CALLER_CANCEL'
        s.finish(c, reason)
        s.action(actions, 'RELEASE')
        return

    if c.state == 'COLLECTING':
        if kind == 'OFFHOOK':
            # 空闲用户摘机：发拨号音并启动收号定时器
            s.action(actions, 'DIAL_TONE')
            s.arm(c, 'DIAL', 5000)
        elif kind == 'DIGIT':
            c.digits += e['value']
            result = analyze_number(c.digits, s.numbers, c.caller)
            if result == 'INCOMPLETE':
                s.action(actions, 'STOP_DIAL_TONE')
            elif result in ('INVALID', 'SELF_CALL'):
                s.finish(c, result)
                s.action(actions, 'FAIL_TONE')
            elif result == 'LOCAL':
                if s.reserve(c, c.digits):
                    s.cancel(c)
                    c.state = 'RINGING'
                    s.arm(c, 'RING', 10000)
                    s.action(actions, 'RING')
                    s.action(actions, 'RINGBACK')
                else:
                    s.finish(c, 'USER_BUSY')
                    s.action(actions, 'BUSY_TONE')
        return

    if c.state == 'RINGING':
        if kind == 'OFFHOOK':
            # 被叫应答：取消振铃定时器，激活真实双向话路
            s.cancel(c)
            if s.activate(c):
                c.state = 'CONNECTED'
                s.action(actions, 'STOP_RING')
                s.action(actions, 'CONNECT')
            else:
                s.finish(c, 'NETWORK_BUSY')
                s.action(actions, 'FAIL_TONE')
        return

    # CONNECTED 状态下其余事件（OFFHOOK/DIGIT）忽略
    return

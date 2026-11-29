"""学生任务：按README状态表修改Call并调用框架服务；收号、忙线、振铃、应答激活真实话路、挂机释放。"""
from src.numbering import analyze_number


def handle_call_event(c, e, s, actions):
    """按README状态表修改Call并调用框架服务；收号、忙线、振铃、应答激活真实话路、挂机释放。"""
    if c.state == 'ENDED':
        return
    kind = e['kind']

    if kind == 'OFFHOOK':
        # 被叫在振铃期间摘机：取消振铃定时器，激活真实话路
        if c.state == 'RINGING' and e.get('user') == c.callee:
            s.cancel(c)
            if s.activate(c):
                c.state = 'CONNECTED'
                s.action(actions, 'STOP_RING')
                s.action(actions, 'CONNECT')
            else:
                s.finish(c, 'NETWORK_BUSY')
                s.action(actions, 'FAIL_TONE')
            return
        # 主叫刚摘机：新建的呼叫开始收号
        if c.state == 'COLLECTING' and not c.digits and c.timer == 0:
            s.action(actions, 'DIAL_TONE')
            s.arm(c, 'DIAL', 5000)
        return

    if kind == 'ONHOOK':
        # 通话中挂机为正常拆线，接通前挂机为主叫取消
        if c.state == 'CONNECTED':
            s.finish(c, 'NORMAL_CLEAR')
            s.action(actions, 'RELEASE')
        elif c.state in ('COLLECTING', 'RINGING'):
            s.finish(c, 'CALLER_CANCEL')
            s.action(actions, 'RELEASE')
        return

    if kind == 'DIGIT':
        # 只有主叫在收号状态下才能送号
        if c.state != 'COLLECTING' or e.get('user') != c.caller:
            return
        c.digits += e['value']
        s.action(actions, 'STOP_DIAL_TONE')
        verdict = analyze_number(c.digits, s.numbers, c.caller)
        if verdict == 'INCOMPLETE':
            return
        if verdict in ('INVALID', 'SELF_CALL'):
            s.finish(c, verdict)
            s.action(actions, 'FAIL_TONE')
            return
        # 号码完整：先尝试预留被叫，失败即被叫忙
        if not s.reserve(c, c.digits):
            s.finish(c, 'USER_BUSY')
            s.action(actions, 'BUSY_TONE')
            return
        s.cancel(c)
        c.state = 'RINGING'
        s.arm(c, 'RING', 10000)
        s.action(actions, 'RING')
        s.action(actions, 'RINGBACK')

"""学生任务：按用户编号排序返回{user,kind}列表；0→1为OFFHOOK，1→0为ONHOOK，相同不产生事件。集合不一致或值非0/1抛ValueError。"""


def detect_hook_events(previous, current):
    """按用户编号排序返回{user,kind}列表；0→1为OFFHOOK，1→0为ONHOOK，相同不产生事件。集合不一致或值非0/1抛ValueError。"""
    if set(previous) != set(current):
        raise ValueError('前后采样的用户集合必须一致')
    events = []
    for user in sorted(current):
        before, after = previous[user], current[user]
        if before not in (0, 1) or after not in (0, 1):
            raise ValueError(f'用户{user}的采样值必须是0或1')
        if before == after:
            continue
        events.append({'user': user, 'kind': 'OFFHOOK' if after == 1 else 'ONHOOK'})
    return events

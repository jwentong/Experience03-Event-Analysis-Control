def detect_hook_events(previous, current):
    """
    previous: dict[str, int] 上一时刻采样 {用户:0/1}
    current: dict[str, int] 当前时刻采样 {用户:0/1}
    0挂机，1摘机；仅状态改变产生事件；用户集合不一致抛ValueError；非法采样值抛ValueError
    返回按用户升序排列事件列表 [{"user":"xxx","kind":"OFFHOOK"/"ONHOOK"}]
    """
    if set(previous.keys()) != set(current.keys()):
        raise ValueError("用户集合不一致")

    for user in current:
        if current[user] not in (0, 1) or previous[user] not in (0, 1):
            raise ValueError("非法采样值")

    event_list = []
    for user in sorted(current.keys()):
        old_val = previous[user]
        new_val = current[user]
        if old_val == new_val:
            continue
        if new_val == 1:
            event_list.append({"user": user, "kind": "OFFHOOK"})
        else:
            event_list.append({"user": user, "kind": "ONHOOK"})
    return event_list

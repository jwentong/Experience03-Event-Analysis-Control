def detect_hook_events(previous, current):
    """按用户号码排序返回{user, kind}列表; 0->1为OFFHOOK, 1->0为ONHOOK; 相同不产生事件。集合不一致或值非0/1抛ValueError。"""
    if set(previous.keys()) != set(current.keys()):
        raise ValueError("previous 和 current 的用户集合不一致")
        
    events = []
    for user in sorted(previous.keys()):
        prev_val = previous[user]
        curr_val = current[user]
        
        if prev_val not in (0, 1) or curr_val not in (0, 1):
            raise ValueError(f"用户 {user} 的采样值非 0 或 1")
            
        if prev_val == 0 and curr_val == 1:
            events.append({"user": user, "kind": "OFFHOOK"})
        elif prev_val == 1 and curr_val == 0:
            events.append({"user": user, "kind": "ONHOOK"})
            
    return events
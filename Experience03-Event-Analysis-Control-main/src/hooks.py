"""学生任务：按用户编号排序返回{user,kind}列表；0→1为OFFHOOK，1→0为ONHOOK，相同不产生事件。集合不一致或值非0/1抛ValueError。"""

def detect_hook_events(previous,current):
    if set(previous.keys()) != set(current.keys()):
        raise ValueError("用户集合不一致")

    users = list(previous.keys())
   
    for u in users:
        pv = previous[u]
        cv = current[u]
        if pv not in (0, 1) or cv not in (0, 1):
            raise ValueError("状态值必须是0或1")

    event_list = []
   
    for u in users:
        p = previous[u]
        c = current[u]
        if p == 0 and c == 1:
            event_list.append({"user": u, "kind": "OFFHOOK"})
        elif p == 1 and c == 0:
            event_list.append({"user": u, "kind": "ONHOOK"})
      
    event_list.sort(key=lambda x: x["user"])
    return event_list

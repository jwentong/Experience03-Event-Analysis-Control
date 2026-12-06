def handle_timeout(c, e, s, actions):
    cur_state = c.state
    if cur_state == "ENDED":
        return

    evt_token = e["token"]
    if evt_token != c.timer:
        return

    t_type = e["value"]
    if t_type == "DIAL":
        if cur_state == "COLLECTING":
            s.finish(c, reason="DIAL_TIMEOUT")
            s.action(actions, "FAIL_TONE")
            c.state = "ENDED"
    elif t_type == "RING":
        if cur_state == "RINGING":
            s.finish(c, reason="NO_ANSWER")
            s.action(actions, "STOP_RING")
            s.action(actions, "FAIL_TONE")
            c.state = "ENDED"
    return

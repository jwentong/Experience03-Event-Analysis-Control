from src.runtime import Exchange

def test_quick_cancel():
    s = Exchange()
    s.enqueue(0, 'OFFHOOK', '1001')
    s.enqueue(100, 'ONHOOK', '1001')
    s.run()
    
    assert s.calls['C1'].state == 'ENDED'
    assert s.calls['C1'].reason == 'CALLER_CANCEL'
    assert not s.owners
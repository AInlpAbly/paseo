exec(open('/tmp/paseo-live-updates-qa/followup/device.py').read())
import re

def notification(name):
    t=dump(name)
    m=re.search(r'^    NotificationRecord[^\n]*pkg=sh.paseo.debug[^\n]*id=9455[\s\S]*?(?=^    NotificationRecord|^  [^ ]|\Z)',t,re.M)
    return m.group(0) if m else ''
assert notification('doze-initial'), 'Start following a running task before this scenario'
adb('shell','input','keyevent','3');time.sleep(2)
assert 'PROMOTED_ONGOING' in notification('doze-before')
try:
    adb('shell','dumpsys','battery','unplug')
    (qa/'doze-command.txt').write_bytes(adb('shell','cmd','deviceidle','force-idle','deep'))
    time.sleep(40)
    n=notification('doze-during')
    (qa/'doze-state.txt').write_bytes(adb('shell','dumpsys','deviceidle'))
    if 'PROMOTED_ONGOING' in n:
        updated=int(re.search(r'mUpdateTimeMs=(\d+)',n).group(1))
        now=int(adb('shell','date','+%s').decode().strip())*1000
        assert now-updated < 30_000, 'Doze must not leave stale promoted state'
finally:
    adb('shell','cmd','deviceidle','unforce');adb('shell','dumpsys','battery','reset');adb('shell','input','keyevent','224')
for _ in range(10):
    time.sleep(3)
    n=notification('doze-recovered')
    if 'PROMOTED_ONGOING' in n:break
else:raise AssertionError('No recovery after forced idle ended')
shot('doze-recovered');control('finish','b');time.sleep(3)
assert not notification('final-natural-completion')
(qa/'doze-result.json').write_text(json.dumps({'name':'Forced Doze sample and recovery','status':'passed','message':'40-second forced deep idle; no stale promoted notification; following current after unforce; natural completion then removes it. This does not establish OEM battery behavior.'},indent=2))
print('forced Doze and final natural completion passed')

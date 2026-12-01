exec(open('/tmp/paseo-live-updates-qa/final-smoke/device.py').read())
import os,signal,re

def notification(name):
    t=dump(name)
    match=re.search(r'^    NotificationRecord[^\n]*pkg=sh.paseo.debug[^\n]*id=9455[\s\S]*?(?=^    NotificationRecord|^  [^ ]|\Z)',t,re.M)
    return match.group(0) if match else ''

s=json.loads((qa/'state.json').read_text())
if not notification('fixed-initial'):
    open_task('b');time.sleep(4);tap(760,230);tap(1000,1170);tap(340,1237)
adb('shell','input','keyevent','3');time.sleep(2)
assert 'PROMOTED_ONGOING' in notification('fixed-before-offline')
os.kill(s['pid'],signal.SIGSTOP)
try:
    time.sleep(42)
    stale=notification('fixed-offline-stale');shot('fixed-offline-stale')
    assert stale and 'Status may be out of date' in stale and 'PROMOTED_ONGOING' not in stale
finally:
    os.kill(s['pid'],signal.SIGCONT)
for i in range(9):
    time.sleep(3)
    recovered=notification('fixed-offline-recovered')
    if 'PROMOTED_ONGOING' in recovered:
        break
else:
    raise AssertionError('Did not recover promotion while app stayed on Home')
shot('fixed-offline-recovered')
activity=adb('shell','dumpsys','activity','activities').decode()
(qa/'fixed-recovered-activity.txt').write_text(activity)
assert 'nexuslauncher' in next(x for x in activity.splitlines() if 'topResumedActivity=' in x)
(qa/'reconnect-result.json').write_text(json.dumps({'name':'Background offline recovery','status':'passed','message':'42-second daemon stall caused stale/unpromoted state; recovered promotion after daemon resumed without foregrounding the app.'},indent=2))
print('background recovery passed')

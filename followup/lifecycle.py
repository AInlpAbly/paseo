exec(open('/tmp/paseo-live-updates-qa/followup/device.py').read())
import re,os,signal
results=[]
def active(name):
    t=dump(name)
    return bool(re.search(r'^    NotificationRecord[^\n]*pkg=sh.paseo.debug[^\n]*id=9455',t,re.M))
def result(name):
    results.append({'name':name,'status':'passed'});(qa/'lifecycle-results.json').write_text(json.dumps(results,indent=2));print(name,flush=True)
def follow_b():
    open_task('b');time.sleep(3);tap(760,230);tap(1000,1170);tap(340,1237);time.sleep(1)
    assert active('lifecycle-follow-b')
def home():
    adb('shell','input','keyevent','3');time.sleep(2)
def popup_click(y):
    adb('shell','input','tap','230','65');time.sleep(2)
    adb('shell','input','swipe','450',str(y),'450',str(y),'120');time.sleep(2)
follow_b()
try:
    adb('shell','settings','put','global','always_finish_activities','1');home()
    (qa/'destroyed-activity.txt').write_bytes(adb('shell','dumpsys','activity','activities'))
    assert active('activity-destroyed-notification')
    popup_click(290);time.sleep(3);shot('recreated-activity')
    a=adb('shell','dumpsys','activity','activities').decode();(qa/'recreated-activity.txt').write_text(a)
    assert 'sh.paseo.debug' in next(x for x in a.splitlines() if 'topResumedActivity=' in x)
    result('Popover tap reopens the backgrounded activity')
finally:adb('shell','settings','put','global','always_finish_activities','0')
home();popup_click(445)
assert not active('popover-unfollow')
assert control('status','b')['agent']['status']=='running'
result('Popover Stop following removes the activity and leaves task running')
follow_b();home();adb('shell','pm','revoke','sh.paseo.debug','android.permission.POST_NOTIFICATIONS');time.sleep(2)
assert not active('permission-revoked')
assert control('status','b')['agent']['status']=='running'
adb('shell','pm','grant','sh.paseo.debug','android.permission.POST_NOTIFICATIONS')
result('Notification permission revocation removes following')
follow_b();home();adb('shell','am','force-stop','sh.paseo.debug');time.sleep(1)
assert not active('force-stopped')
open_task('b');time.sleep(4);shot('cold-deep-link')
a=adb('shell','dumpsys','activity','activities').decode();(qa/'cold-deep-link.txt').write_text(a)
assert 'sh.paseo.debug' in next(x for x in a.splitlines() if 'topResumedActivity=' in x)
assert not active('cold-no-restore')
result('Process stop removes following; cold deep link opens without restoring it')
follow_b();home();s=json.loads((qa/'state.json').read_text());os.kill(s['pid'],signal.SIGSTOP)
try:
    time.sleep(100);assert not active('offline-expired');shot('offline-expired')
finally:os.kill(s['pid'],signal.SIGCONT)
time.sleep(12);assert not active('expiry-no-restore')
result('Prolonged loss expires following and reconnect does not resurrect it')

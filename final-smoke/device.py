import subprocess,time,json
from pathlib import Path
qa=Path('/tmp/paseo-live-updates-qa/final-smoke')
base=['/tmp/paseo-android-toolchain/sdk/platform-tools/adb','-s','emulator-5582']
def adb(*args): return subprocess.check_output(base+list(args))
def tap(x,y): adb('shell','input','tap',str(x),str(y)); time.sleep(.7)
def shot(name): (qa/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
def dump(name):
 t=adb('shell','dumpsys','notification','--noredact').decode(); (qa/(name+'.txt')).write_text(t); return t
def open_task(key='a'):
 s=json.loads((qa/'state.json').read_text()); adb('shell','am','start','-n','sh.paseo.debug/.MainActivity','-a','android.intent.action.VIEW','-d',f"paseo://h/{s['serverId']}/agent/{s['agents'][key]}"); time.sleep(2)
def control(action,key='a'):
 import urllib.request
 s=json.loads((qa/'state.json').read_text()); r=json.load(urllib.request.urlopen(f"http://127.0.0.1:{s['controlPort']}/{action}?key={key}")); (qa/(action+'-'+key+'.json')).write_text(json.dumps(r,indent=2)); return r

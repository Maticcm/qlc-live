"""Start the native show once. QLC+ owns audio and every DMX frame."""
import sys,time,subprocess
from pathlib import Path
from websockets.sync.client import connect
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'QLC DJ'))
from local_qlc import APP,headers,initialize
def open_socket():
 return connect('ws://127.0.0.1:18490/qlcplusWS',additional_headers=headers(),proxy=None,ping_interval=None,open_timeout=2,close_timeout=1)
try:socket=open_socket()
except OSError:
 p=subprocess.Popen([str(APP/'qlcplus5.exe'),'--no3d','--web-port','18490','--web-auth','--web-auth-file',str(initialize()),str(here/'Save The World RGB.qxw')],cwd=APP)
 for _ in range(80):
  time.sleep(.25)
  try:socket=open_socket();break
  except OSError:pass
 else:raise SystemExit('Could not reach QLC+. Check the open workspace.')
def read(cmd):
 socket.send('QLC+API|'+cmd)
 while True:
  msg=socket.recv(timeout=4)
  if msg.startswith('QLC+API|'+cmd.split('|')[0]+'|'):return msg
with socket:
 for _ in range(20):
  if '|61|SAVE THE WORLD RGB / KINETIC' in read('getFunctionsList'):break
  time.sleep(.25)
 else:raise SystemExit('Port 18490 belongs to another workspace.')
 if read('getFunctionStatus|61').endswith('|Stopped'):
  socket.send('115|255')
  time.sleep(.3)
 if not read('getFunctionStatus|61').endswith('|Running'):raise SystemExit('Check the QLC+ Play button and audio output.')



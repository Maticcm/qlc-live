import sys
sys.path[:0]=['work/song','work/live']
from pc import *
from conn import client
with client() as c:
 def status(i):
  c.send('QLC+API|getFunctionStatus|'+str(i))
  while True:
   a=c.recv(timeout=2)
   if a.startswith('QLC+API|getFunctionStatus'):return a.split('|')[-1]
 try:
  for i in [61,161]:
   post(['show',i]);time.sleep(1.25)
   print(i,post()['show'],[status(j) for j in (i,i-1,i-21)])
   post(['stop']);time.sleep(.35);print(status(i))
 finally:post(['stop'])

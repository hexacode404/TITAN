import subprocess,os,chess
from pathlib import Path
from features import Engine
BASE=Path(__file__).resolve().parent
TITAN=os.environ.get('TITAN_PROBE',str(BASE/'titan'))
def lc0():
 e=Engine.__new__(Engine)
 e.p=subprocess.Popen(['taskset','-c','7',os.environ.get('TITAN_LC0',str(BASE/'lc0')),'--weights='+os.environ['TITAN_BT4'],'--backend=cuda-fp16','--threads=1','--minibatch-size=16'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open('lc0.log','a'),text=True,bufsize=1)
 e.send('uci');e.until('uciok');e.ready()
 return e
def clean(e):
 e.send('ucinewgame');e.ready()
def scan(e,pos,n):
 clean(e)
 m,h=e.search(pos,'nodes '+str(n))
 return m,[int(v[1]) for v in h[-4:]],sum(a[0]!=b[0] for a,b in zip(h[-5:],h[-4:])) if len(h)>=5 else 0
def defend(e,pos,m,n):
 p=pos+(' ' if ' moves ' in pos else ' moves ')+m
 reply,h,changes=scan(e,p,n)
 if not h or reply in ('(none)','0000'):return None
 return [reply,[-x for x in h],changes]

import subprocess,chess
from pathlib import Path
p=subprocess.Popen([str(Path(__file__).resolve().parents[2] / 'titan')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def send(x):print(x,file=p.stdin,flush=True)
def search(tag,hints,restrict='',at=7,depth=13):
 send('ucinewgame');send('position startpos')
 send(f'go x13id {tag} depth {depth}'+restrict)
 stats=None
 for line in p.stdout:
  if line.startswith(f'info depth {at} '):
   for h in hints:send('x13hint '+h+' e7e5')
   hints=[]
  if line.startswith('info string x13'):
   s=line.split();assert int(s[3])==tag
   stats=int(s[5]),int(s[9])
  if line.startswith('bestmove'):
   m=line.split()[1];chess.Board().parse_uci(m)
   if restrict:assert m=='e2e4'
   print(tag,m,stats,flush=True)
   return stats
 raise RuntimeError('early engine exit')
try:
 send('uci')
 for line in p.stdout:
  if 'id name' in line:assert 'TITAN X13' in line
  if line.strip()=='uciok':break
 send('setoption name Threads value 1')
 assert search(1,['1 a1a8'])==(0,0)
 assert search(2,['1 h2h3'])==(0,0)
 assert search(3,['3 a2a3'],' searchmoves e2e4')==(0,0)
 assert search(4,[])==(0,0)
 assert search(4,['4 a2a3']) is None
 assert search(5,['5 a2a3','5 e2e4'])[0]==1
 send('setoption name Threads value 2')
 a,n=search(6,['6 a2a3'])
 assert 1<=a<=2 and n>=0
 send('setoption name Threads value 1')
 assert any(search(k,[str(k)+' '+m],at=10,depth=13)[1]>0 for k,m in enumerate(['h2h4','g2g4','b1a3','f2f3','a2a4','a2a3'],7))
finally:
 send('quit');p.wait(timeout=10)

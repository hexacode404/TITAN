"""Clock-based research adapter for TITAN X13 on the eight-vCPU L40S image."""
import os,subprocess,json,sys,time,math,chess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from probes import Engine,lc0,clean,scan,defend,TITAN
from evaluate13 import vector,predict
base=Path(__file__).resolve().parent
now=time.monotonic

def board_of(pos):
 t=pos.split()
 b=chess.Board() if t[1]=='startpos' else chess.Board(' '.join(t[2:8]))
 if 'moves' in t:
  for m in t[t.index('moves')+1:]:b.push_uci(m)
 return b

class Brain:
 def __init__(self):
  os.environ.update(TITAN_ISOLATE='1',TITAN_REQUIRE_GPU='1')
  self.net=json.loads((base/'x13.json').read_text())
  self.no=0
  self.main=Engine(str(base/'launch'),6,252)
  self.main.send('setoption name Move Overhead value 40')
  self.main.send('setoption name TITAN Draw Aversion (cp) value 0')
  self.main.send('setoption name TITAN GPU Policy value true')
  self.shadow=Engine(TITAN,1,4)
  os.sched_setaffinity(self.shadow.p.pid,{6})
  self.gpu=lc0()
  self.pool=ThreadPoolExecutor(1);self.active=None
  scan(self.gpu,'position startpos',48)
 def reset(self):
  if self.active:self.active.result()
  self.active=None;clean(self.main)
 def close(self):
  self.pool.shutdown()
  for e in (self.shadow,self.gpu,self.main):e.close()
 def advise(self,pos,b,budget,started):
  # All helper searches are independent of the unrestricted CPU process.
  c=scan(self.shadow,pos,1800);g=scan(self.gpu,pos,48)
  log=dict(cpu=c[0],gpu=g[0])
  if c[0]==g[0] or not c[1] or not g[1]:return log
  pair=[c[0],g[0]]
  shallow=[defend(self.shadow,pos,u,3500) for u in pair]
  if not all(shallow):return log
  delta=predict(self.net,vector(b,c,g,shallow))
  log['prediction']=round(delta,3)
  # The learned delta is a reason to investigate, never a score bound.
  if delta<self.net['margin'] or delta<=0:return log
  remaining=lambda:budget-(now()-started)*1000
  if remaining()<120:return log
  share=min(0.35,0.12+abs(delta)/180)
  ms=max(35,min(7000,int(remaining()*share)))
  self.gpu.send(pos)
  alt,h=self.gpu.search(pos,'movetime '+str(ms))
  log.update(strategic=alt,mcts_ms=ms)
  if alt!=g[0] or not h or remaining()<100:return log
  n=min(2000000,max(12000,int(remaining()*min(100,45+abs(delta)))))
  strong=[defend(self.shadow,pos,u,n) for u in pair]
  if not all(strong):return log
  v=[r[1][-1] for r in strong]
  log.update(verification=v,nodes_each=n)
  if v[1]>=v[0] and min(v)>-500:
   log.update(challenger=g[0],reply=strong[1][0])
  return log
 def think(self,pos,args,mode='x13'):
  start=now();self.no+=1
  b=board_of(pos);side='w' if b.turn else 'b'
  if 'movetime' in args:budget=int(args[args.index('movetime')+1])
  else:
   left=int(args[args.index(side+'time')+1])
   inc=int(args[args.index(side+'inc')+1]) if side+'inc' in args else 0
   budget=min(left//10,int(left/36+.7*inc))
  rec=dict(mode=mode,accepted=0,protected=0,defenses=0)
  fut=None
  if self.active and self.active.done():self.active.result();self.active=None
  if not self.active and budget>=350 and len(b.piece_map())>5 and not b.is_game_over():
   fut=self.active=self.pool.submit(self.advise,pos,b,budget,start)
  self.main.send(pos)
  self.main.send(f'go x13id {self.no} '+' '.join(args))
  for line in self.main.p.stdout:
   if line.startswith('bestmove'):
    m=line.split()[1]
    if not b.is_game_over():b.parse_uci(m)
    rec.update(move=m,elapsed=round((now()-start)*1000))
    return rec
   if line.startswith('info string x13 '):
    s=line.split();assert int(s[3])==self.no
    rec.update(accepted=int(s[5]),protected=int(s[7]),defenses=int(s[9]))
   elif fut and fut.done() and ' pv ' in line and ' score cp ' in line and 'bound' not in line:
    data=fut.result();fut=None;rec.update(data)
    u=data.get('challenger')
    pv=line.split(' pv ')[1].split()[0]
    if mode=='x13' and u and u!=pv and abs(int(line.split(' score cp ')[1].split()[0]))<500:
     rec.update(before=pv,sent=True)
     self.main.send(f"x13hint {self.no} {u} {data['reply']}")
  raise RuntimeError('native search exited')
if __name__=='__main__':
 brain=None;pos='position startpos'
 try:
  for line in sys.stdin:
   cmd=line.strip()
   if cmd=='uci':
    print('id name TITAN X13\nid author TITAN contributors and Stockfish developers\nuciok',flush=True)
    if not brain:brain=Brain()
   elif cmd=='isready':brain.main.ready();print('readyok',flush=True)
   elif cmd=='ucinewgame':brain.reset()
   elif cmd.startswith('position '):pos=cmd
   elif cmd.startswith('go '):
    a=cmd.split()[1:]
    if 'movetime' not in a and not ('wtime' in a and 'btime' in a):
     print('info string clock or movetime required\nbestmove 0000',flush=True);continue
    r=brain.think(pos,a);print('bestmove '+r['move'],flush=True)
    with open('x13-decisions.jsonl','a') as f:print(json.dumps(r),file=f)
   elif cmd=='quit':break
 finally:
  if brain:brain.close()

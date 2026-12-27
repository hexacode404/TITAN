import subprocess,math
class Engine:
 def __init__(self,path,threads=1,mb=16):
  self.p=subprocess.Popen([path],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
  self.send('uci');self.until('uciok')
  for k,v in [('Threads',threads),('Hash',mb),('Skill Level',20),('SyzygyPath','<empty>'),('Syzygy50MoveRule','true'),('SyzygyProbeLimit',5)]:
   self.send('setoption name '+k+' value '+str(v))
  if path.endswith('/titan'):
   self.send('setoption name TITAN GPU Policy value false');self.send('setoption name TITAN Draw Aversion (cp) value 0')
  self.ready()
 def send(self,s):print(s,file=self.p.stdin,flush=True)
 def until(self,x):
  for l in self.p.stdout:
   if l.strip()==x:return
  raise RuntimeError('engine closed')
 def ready(self):self.send('isready');self.until('readyok')
 def search(self,pos,limit):
  self.send(pos);self.send('go '+limit)
  hist=[]
  for l in self.p.stdout:
   if l.startswith('bestmove'):
    return l.split()[1],hist
   if ' pv ' in l and ' score ' in l and 'bound' not in l:
    a=l.split();i=a.index('score');j=a.index('pv')
    v=int(a[i+2]);v=v if a[i+1]=='cp' else (30000 if v>0 else -30000)
    hist.append((a[j+1],v,int(a[2]),int(a[a.index('nodes')+1])))
  raise RuntimeError('search failed')
 def close(self):self.send('quit');self.p.wait(timeout=8)
def features(fen,h):
 a=h[-5:];vals=[x[1] for x in a]
 return [1,min(3,abs(vals[-1])/100),min(3,(max(vals)-min(vals))/80),sum(x[0]!=y[0] for x,y in zip(a,a[1:]))/4,(a[-1][2]-6)/4,sum(c.isalpha() for c in fen.split()[0])/32,min(3,abs(vals[-1]-vals[0])/60),len(set(x[0] for x in a))/5]
def probability(w,x):
 return 1/(1+math.exp(-max(-30,min(30,sum(a*b for a,b in zip(w,x))))))
def risk(model,x):
 return probability(model['out'],[1]+[math.tanh(sum(a*b for a,b in zip(w,x))) for w in model['hidden']])

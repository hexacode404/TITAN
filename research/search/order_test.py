import subprocess,os,chess
p=subprocess.Popen(['./titan'],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def send(s):print(s,file=p.stdin,flush=True)
try:
 send('uci')
 for l in p.stdout:
  if l.strip()=='uciok':break
 send('setoption name Threads value 1')
 send('position startpos')
 send('go x13id 110 nodes 38000000')
 groups=[];sent=False;stats=''
 for l in p.stdout:
  if ' currmove ' in l:
   if not sent:send('x13hint 110 a2a3 e7e5');sent=True
   s=l.split()
   if s[-1]=='1':groups.append([])
   if groups:
    m=s[s.index('currmove')+1]
    assert m not in groups[-1],groups[-1]
    groups[-1].append(m)
    if len(groups[-1])==20 and groups[-1][1]=='a2a3':
     send('stop')
  if 'info string x13 ' in l:stats=l.strip()
  if l.startswith('bestmove'):break
 print(stats)
 seen=[g for g in groups if len(g)==20 and g[1]=='a2a3']
 assert any(set(g)=={m.uci() for m in chess.Board().legal_moves} for g in seen),groups
 print('Verified 20 unique root moves with a2a3 second',seen[0])
finally:send('quit');p.wait(timeout=10)

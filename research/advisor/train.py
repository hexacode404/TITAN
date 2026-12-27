"""Small position-and-move MLP. Fit only on training data and choose epoch on validation."""
import numpy as np,sys,json,math
from pathlib import Path
if '--cuda' in sys.argv:
 import cupy as xp
 print('GPU',xp.cuda.runtime.getDeviceProperties(0)['name'],flush=True)
else:xp=np
def host(x):return x if xp is np else xp.asnumpy(x)
data=np.load('pairs.npz')
ids=data['meta'][:,1];tr=ids=='train';va=ids=='validation'
x=data['x'];y=np.clip(data['y'],-120,120)
mean=x[tr].mean(0);std=x[tr].std(0).clip(.01)
x=((x-mean)/std).clip(-5,5)
X=xp.asarray(x[tr]);V=xp.asarray(x[va]);Y=xp.asarray(y[tr,None]/50)
rng=np.random.default_rng(1301)
sizes=(X.shape[1],48,16,1)
p=[]
for a,b in zip(sizes,sizes[1:]):
 p.extend([xp.asarray(rng.normal(0,(2/(a+b))**.5,(a,b)),dtype=xp.float32),xp.zeros(b,dtype=xp.float32)])
m=[xp.zeros_like(w) for w in p];v=[w.copy() for w in m]
def forward(u):
 h=xp.tanh(u@p[0]+p[1]);j=xp.tanh(h@p[2]+p[3]);return h,j,j@p[4]+p[5]
best=1e9;step=0;epochs=36
for ep in range(epochs):
 order=xp.asarray(rng.permutation(len(X)))
 lr=.00012+.0014*(1+math.cos(ep*math.pi/epochs))
 for i in range(0,len(X),512):
  idx=order[i:i+512];u=X[idx];h,j,t=forward(u)
  dt=(t-Y[idx])/len(idx);dj=(dt@p[4].T)*(1-j*j);dh=(dj@p[2].T)*(1-h*h)
  grads=[u.T@dh,dh.sum(0),h.T@dj,dj.sum(0),j.T@dt,dt.sum(0)]
  step+=1
  for k,d in enumerate(grads):
   m[k]=.9*m[k]+.1*d;v[k]=.999*v[k]+.001*d*d
   p[k]*=1-lr*.001
   p[k]-=lr*(m[k]/(1-.9**step))/(xp.sqrt(v[k]/(1-.999**step))+1e-8)
 pred=host(forward(V)[2]).ravel()*50
 loss=float(np.mean((y[va]-pred)**2))
 if loss<best:
  best=loss;epoch=ep+1;weights=[host(w).copy() for w in p];valpred=pred.copy()
 if ep-epoch>7:break
# Calibrate on validation. Penalize moves losing at least half a pawn.
grid=range(0,31,2)
def utility(k):
 choose=valpred>k
 return float(np.mean(choose*(y[va]-25*(y[va]<=-50))))
cut=max(grid,key=utility)
net=dict(mean=mean.tolist(),std=std.tolist(),epoch=epoch,rmse=best**.5,margin=cut,
 layers=[[weights[i].T.tolist(),weights[i+1].tolist()] for i in range(0,6,2)])
Path('x13.json').write_text(json.dumps(net))
print('fit',int(tr.sum()),'validate',int(va.sum()),'epoch',epoch,'margin',cut,'RMSE',best**.5,flush=True)

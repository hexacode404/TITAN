"""Inference features know the cheap probes only. All scores refer to the original mover."""
import math,chess
def clip(x,a=180):return max(-a,min(a,x))
def history(entry):
 _,h,changes=entry
 return [clip(h[-1]),clip(h[-1]-h[0],90),clip(max(h)-min(h),100),changes,len(h),clip(h[-1]-sum(h)/len(h),60)]
def piece_features(board,u):
 m=board.parse_uci(u)
 pt=board.piece_type_at(m.from_square)
 taken=board.piece_type_at(m.to_square) or int(board.is_en_passant(m))
 dest=m.to_square
 return [int(pt==i) for i in range(1,7)]+[taken,int(board.gives_check(m)),int(board.is_castling(m)),
 int(board.is_attacked_by(not board.turn,dest)),chess.square_distance(m.from_square,dest),chess.square_distance(dest,board.king(not board.turn)),int(bool(m.promotion))]
def vector(b,c,g,sh):
 a,d=sh
 base=c[1][-1]; lc=g[1][-1]
 p,q=a[1][-1],d[1][-1]
 parts=[len(b.piece_map()),b.legal_moves.count(),len(b.pieces(chess.PAWN,b.turn)),int(b.is_check()),
    clip(q-p,150),clip(base-lc),clip(p-base),clip(q-base),clip(q-lc),clip(p-lc),abs(clip(q-p,150)),int(a[0]==d[0])]
 for z in (c,g,a,d):parts+=history(z)
 for z,reply in zip((c,g),sh):
  parts+=piece_features(b,z[0]);child=b.copy(stack=False);child.push_uci(z[0])
  parts+=piece_features(child,reply[0])
 return parts
def predict(net,x):
 z=[max(-5,min(5,(v-m)/s)) for v,m,s in zip(x,net['mean'],net['std'])]
 assert len(z)==len(x)==len(net['mean'])
 for w,b in net['layers']:
  z=[offset+sum(a*v for a,v in zip(row,z)) for row,offset in zip(w,b)]
  if len(b)>1:z=[math.tanh(v) for v in z]
 return z[0]*50

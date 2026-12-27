#pragma once
#include "plan_weights.h"
#include "position.h"
#include <cstdlib>
#include <atomic>
namespace TitanPlan {
using namespace Stockfish;
inline const bool active = std::getenv("TITAN_PLAN_DISABLE")==nullptr;
inline std::atomic<unsigned> tested{0},extended{0};
inline std::string expected;
inline Move follow=Move::none();
// Only called on legal quiet, nonchecking moves away from the TT move.
inline bool worthwhile(const Position& p, Move m) {
 Color us=p.side_to_move();
 PieceType t=type_of(p.moved_piece(m));
 if((t!=KNIGHT && t!=BISHOP)||m.type_of()!=NORMAL)return false;
 Square s=m.to_sq();int r=int(relative_rank(us,s));
 if((r!=4 && r!=5)||popcount(p.pieces())<14)return false;
 Bitboard all=p.attackers_to(s);
 Bitboard a=all&p.pieces(~us), d=(all&p.pieces(us)) & ~square_bb(m.from_sq());
 if(a&p.pieces(PAWN))return false;
 int f=int(file_of(s)),na=popcount(a),nd=popcount(d);
 int x[6]={1,t==KNIGHT,r-4,f>=2&&f<=5,std::min(3,na),std::min(3,nd)};
 tested.fetch_add(1,std::memory_order_relaxed);
 for(int h=0;h<2;h++){const auto& head=W[h];
  int logit=0;for(int j=0;j<6;j++)logit+=x[j]*head[j];
  if(logit<Q[h])return false;
 }
 return true;
}
}

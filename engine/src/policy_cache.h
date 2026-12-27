#pragma once
#include "wire.h"
#include <sys/socket.h>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <chrono>
#include <string>
#include <vector>
#include <algorithm>
namespace TitanPolicy {
inline std::string root;
inline void position(const std::string& fen,const std::vector<std::string>& moves){
 root=fen+"|";for(auto& m:moves)root+=m+" ";
}
struct Hint {uint16_t moves[4]{},bonus[4]{};};
struct Entry {
 std::atomic<uint64_t> ready{0};
 Hint hint{};
 uint64_t requested=0,stamp=0;
 bool early=false;
};
struct alignas(64) Counts {unsigned hits=0,raised=0,changed=0,predicted=0;};
inline thread_local Counts* counter=nullptr;
inline uint64_t micros(){
 return std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
}
struct Cache {
 static constexpr unsigned N=16384;
 Entry slots[N];
 Counts stats[256];
 uint64_t generation=0,gpuStart=0,gpuLast=0;
 unsigned sent=0,received=0,late=0,dropped=0,probes=0,credit=0,early=0,backoff=0,skipped=0;
 unsigned budget=0; uint64_t latency=0,lastSend=0;
 int fd=-1;
 clock_t cpu=0;
 void start(bool on){
  auto s=std::getenv("TITAN_FD");fd=(s&&on)?std::atoi(s):-1;
  ++generation;
  for(auto& c:stats)c={};
  sent=received=late=dropped=probes=credit=early=backoff=skipped=budget=0;
  latency=0;cpu=std::clock();gpuStart=gpuLast;
  if(fd<0||root.empty()||root.size()>7900){fd=-1;return;}
  for(auto& e:slots){e.ready.store(0,std::memory_order_relaxed);e.requested=0;}
  std::string msg="R"+std::to_string(generation)+"|"+root;
  if(msg.size()==sizeof(Request))msg+=" ";
  if(send(fd,msg.data(),msg.size(),MSG_DONTWAIT|MSG_NOSIGNAL)<0)fd=-1;
 }
 void finish(int depth,uint64_t nodes){
  if(fd>=0){drain();send(fd,"S",1,MSG_DONTWAIT|MSG_NOSIGNAL);}
  auto path=std::getenv("TITAN_STATS");if(!path)return;
  auto f=std::fopen(path,"a");if(!f)return;
  Counts c;unsigned helpers=0;
  for(unsigned t=0;t<256;t++){
   auto& a=stats[t]; c.hits+=a.hits;c.raised+=a.raised;c.changed+=a.changed;c.predicted+=a.predicted;
   if(t&&a.hits)helpers++;
  }
  std::fprintf(f,"%d %llu %u %u %u %u %u %u %.6f %u %u %u %u %u %llu %llu\n",depth,(unsigned long long)nodes,sent,received,late,c.hits,c.changed,dropped,double(std::clock()-cpu)/CLOCKS_PER_SEC,early,c.predicted,c.raised,helpers,skipped,(unsigned long long)latency,(unsigned long long)(gpuLast-gpuStart));
  std::fclose(f);
 }
 void drain(){
  for(int j=0;j<64;j++){
   Answer a{};
   int n=recv(fd,&a,sizeof(a),MSG_DONTWAIT);
   if(n<=0)return;
   if(n!=int(sizeof(a))||a.generation!=generation){late++;continue;}
   if(credit)credit--;
   gpuLast=std::max(gpuLast,a.gpuProcessUs);
   auto& e=slots[a.id%N];
   if(!a.id||e.requested!=a.id||e.ready.load(std::memory_order_relaxed)){late++;continue;}
   received++;latency+=micros()-e.stamp;
   for(int i=0;i<4;i++){e.hint.moves[i]=a.move[i];e.hint.bonus[i]=a.bonus[i];}
   e.ready.store(a.id,std::memory_order_release);
  }
 }
 static uint64_t hash(const Request& r){
  uint64_t k=1469598103934665603ULL;
  for(int i=0;i<r.len;i++)k=(k^r.path[i])*1099511628211ULL;
  k^=k>>32;return k?k:1;
 }
 void ask(Request& r){
  auto& e=slots[r.id%N];
  if(e.requested)return;
  if(!r.priority && (!budget || credit>=24)){skipped++;return;}
  if(credit>=40){skipped++;return;}
  if(send(fd,&r,sizeof(r),MSG_DONTWAIT|MSG_NOSIGNAL)==int(sizeof(r))){
   e.requested=r.id;e.early=r.priority;e.stamp=lastSend=micros();sent++;credit++;early+=r.priority;if(!r.priority)--budget;
  }else {dropped++;backoff=16;}
 }
 template<class Roots>
 void predict(const Roots& roots){
  if(fd<0)return;
  drain();
  if(credit && micros()-lastSend>100000)credit=0;
  budget=160;
  for(unsigned i=0;i<2 && i<roots.size();++i){
   Request r{};r.generation=generation;r.priority=1;
   for(auto m:roots[i].pv){
    if(!m.is_ok()||r.len>=7)break;
    r.path[r.len++]=m.raw();r.id=hash(r);ask(r);
   }
  }
 }
 template<class Stack>
 Hint lookup(Stack* ss,bool producer){
  if(producer && ((++probes&7)==0))drain();
  Request r{};r.generation=generation;
  for(int i=ss->ply;i>0;--i){
   auto m=(ss-i)->currentMove;if(!m.is_ok())return {};
   r.path[r.len++]=m.raw();
  }
  r.id=hash(r);
  auto& e=slots[r.id%N];
  if(e.ready.load(std::memory_order_acquire)==r.id){
   counter->hits++;counter->predicted+=e.early;return e.hint;
  }
  if(producer){if(backoff)--backoff;else ask(r);}
  return {};
 }
};
inline Cache cache;
}

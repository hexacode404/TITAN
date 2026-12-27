#include "utils/commandline.h"
#include "neural/encoder.h"
#include "neural/factory.h"
#include "neural/loader.h"
#include "utils/optionsparser.h"
#include <sys/socket.h>
#include <poll.h>
#include <sstream>
#include <algorithm>
#include <iostream>
#include <unistd.h>
#include <chrono>
using namespace lczero;
struct Row {
 std::string id;
 PositionHistory h;
 int transform=0;
 void init(std::string msg){
  std::istringstream in(msg); std::string fen,m;
  std::getline(in,id,'|');std::getline(in,fen,'|');
  ChessBoard board;int ply,full;
  board.SetFromFen(fen,&ply,&full);
  h.Reset(board,ply,full*2-(board.flipped()?1:2));
  while(in>>m)h.Append(h.Last().GetBoard().ParseMove(m));
 }
};
#include "wire.h"
#include <cstring>
#include <cmath>
#include <ctime>
using namespace TitanPolicy;
std::string uci(unsigned move){
 int a=(move>>6)&63,b=move&63;
 if((move>>14)==3)b=(a&56)+(b>a?6:2);
 std::string s{char('a'+a%8),char('1'+a/8),char('a'+b%8),char('1'+b/8)};
 if((move>>14)==1)s+="nbrq"[(move>>12)&3];
 return s;
}
int main(int argc,const char** argv){
 try{
  InitializeMagicBitboards();CommandLine::Init(argc,argv);
  int fd=std::atoi(argv[1]);
  OptionsDict opts;opts.AddSubdictFromString("max_batch=16,min_batch=1");
  std::optional<WeightsFile> weights=LoadWeightsFromFile(argv[2]);
  auto net=NetworkFactory::Get()->Create("cuda-fp16",weights,opts);
  weights.reset();
  Row root; root.init("0|rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1|");
  uint64_t gen=0;bool warm=true;
  std::vector<Request> queue(1);
  for(;;){
   while(!warm){
    char buf[8192];int len=recv(fd,buf,sizeof(buf),queue.empty()?0:MSG_DONTWAIT);
    if(len<0&&!queue.empty())break;
    if(len<=0)return 0;
    if(len==1 && buf[0]=='S'){queue.clear();gen=0;continue;}
    if(len==sizeof(Request)){
     Request req;std::memcpy(&req,buf,sizeof(req));
     if(req.generation==gen && gen && req.len<=7 && req.len>0)queue.push_back(req);
    }else if(buf[0]=='R'){
     queue.clear();root=Row{};root.init(std::string(buf+1,len-1));gen=std::stoull(root.id);
    }
    if(queue.size()>=48)break;
   }
   std::stable_partition(queue.begin(),queue.end(),[](auto& q){return !q.priority;});
   int n=std::min(16,int(queue.size())); Row batch[16];Request requests[16];
   auto comp=net->NewComputation();
   for(int i=0;i<n;i++){
    auto& r=requests[i];r=queue.back();queue.pop_back();auto& row=batch[i];row.h=root.h;
    for(int j=0;j<r.len;j++)row.h.Append(row.h.Last().GetBoard().ParseMove(uci(r.path[j])));
    comp->AddInput(EncodePositionForNN(net->GetCapabilities().input_format,row.h,8,FillEmptyHistory::FEN_ONLY,&row.transform));
   }
   comp->ComputeBlocking();
   if(warm){send(fd,"READY",5,MSG_NOSIGNAL);warm=false;continue;}
   for(int i=0;i<n;i++){
    auto& row=batch[i];
    std::vector<std::pair<float,Move>> moves;
    for(auto m:row.h.Last().GetBoard().GenerateLegalMoves()){
     float val=comp->GetPVal(i,MoveToNNIndex(m,row.transform));
     if(std::isfinite(val))moves.emplace_back(val,m);
    }
    std::partial_sort(moves.begin(),moves.begin()+std::min<size_t>(4,moves.size()),moves.end(),[](auto& a,auto& b){return a.first>b.first;});
    Answer a{};a.generation=gen;a.id=requests[i].id;
    const float gap=moves.size()>1?moves[0].first-moves[1].first:0;
    for(unsigned j=0;j<4 && j<moves.size();++j){
     auto m=moves[j].second;
     if(row.h.IsBlackToMove())m.Flip();
     auto s=m.ToString(false);
     if(s.size()!=4)continue;
     a.move[j]=((s[0]-'a'+8*(s[1]-'1'))<<6)+(s[2]-'a'+8*(s[3]-'1'));
     float delta=moves[0].first-moves[j].first;
     if(gap>=0.15f && delta<=2.5f)
      a.bonus[j]=uint16_t(6000*std::min(1.f,gap/2.f)*std::exp(-delta));
    }
    a.gpuProcessUs=uint64_t(double(std::clock())*1000000/CLOCKS_PER_SEC);
    send(fd,&a,sizeof(a),MSG_DONTWAIT|MSG_NOSIGNAL);
   }
  }
 }catch(const std::exception& e){std::cerr<<"worker error "<<e.what()<<std::endl;return 1;}
}

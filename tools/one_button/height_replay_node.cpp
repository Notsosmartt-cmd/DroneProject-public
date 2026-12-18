// The node's own height code (VisualHeight, UprightWatch) replayed over recorded flights against the simulator's true height (wiki problem F21).
// Open loop: the drone's path is as flown. "too low": how far the drone would have sunk below its height; the last seconds are the landing.
// Rows from height_replay.flight(d), one text file a flight (numpy.savetxt, spaces). Build in WSL, from the repo:
//   S=node/src; g++ -O2 -std=c++17 -DNEW -I$S tools/one_button/height_replay_node.cpp $S/control/{altitude_hold,target_geometry,controller}.cpp -o /tmp/replay
//   /tmp/replay 1 FILES    (0: the rule off; TR=1: a line a second; without -DNEW: headers of before build first31)
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cmath>
#include <deque>
#include <fstream>
#include <vector>
#include <string>
#include "control/upright.hpp"
#include "control/altitude_hold.hpp"
#include "control/target_geometry.hpp"
int main(int c, char** v) {
  bool on = std::string(v[1]) == "1";
  for (int f = 2; f < c; ++f) {
    CameraModel cam; cam.width=960; cam.height=1280; cam.fx=cam.fy=979.8; cam.cx=480; cam.cy=640; cam.mount_pitch_deg=-11.62;
    RangeParams rp; rp.person_height_m=1.72; rp.feet_offset_m=0.3;
    VisualHeightParams hp; hp.person_height_m=1.72; hp.tau_s=1.0; VisualHeight sh(hp);
    UprightParams up; up.on=on; UprightWatch w(up);
    std::ifstream in(v[f]); double t,a,tr,p,cx,cy,bw,bh,n,e,yaw,wk;
    std::deque<double> ws; double off=0,lo=9,hi=-9,t0=-1,tlast=0; std::vector<double> err; int nu=0,N=0,al=0; bool tr_=getenv("TR"); double lt=-9; bool pu=true;
    while (in>>t>>a>>tr>>p>>cx>>cy>>bw>>bh>>n>>e>>yaw>>wk) {
      if (t0<0) t0=t;
      double x1=cx-bw/2,x2=cx+bw/2,y1=cy-bh/2,y2=cy+bh/2, ch=a-sh.bias_m();
      auto r=estimate_range(x1,y1,x2,y2,ch,p,cam,rp);
      if (y1>3&&y2<cam.height-3&&x1>3&&x2<cam.width-3) {
        double hp_=VisualHeight::camera_height_m(y1,y2,1.72,p,cam);
        if (hp_>0) {
          double tall=height_range_m(y1,y2,1.72,p,cam), wide=rp.person_width_m>0?width_range_m(bw,rp.person_width_m,hp_,p,cam,0.55*1.72):-1;
          if (on&&r.ground_m>0) {
            double at=(yaw+bearing_deg((cx-480)/480,cam,y2,p))*M_PI/180, byw=rp.person_width_m>0?width_range_m(bw,rp.person_width_m,ch,p,cam,0.55*1.72):-1;
            double g=r.ground_m, nr=byw>0?std::min(g,byw):g;
            w.update(t,a,hp_,sh.bias_m(),n+g*cos(at),e+g*sin(at),n+nr*cos(at),e+nr*sin(at),tall>0&&wide>0?wide/tall:0,bh/std::max(1.0,bw));
            if (w.just_lost()) { sh.not_below(w.bias_floor()); ++al; }
#ifdef NEW
            if (w.lower_m()>0) sh.not_below(sh.bias_m()+w.lower_m());
#endif
          }
          sh.update(t,a,hp_,tall>0&&wide>0&&std::fabs(wide-tall)<=0.2*tall,w.upright());
        }
      }
      if (w.upright() && r.source=="ground") { ws.push_back(width_from_range_m(bw,r.ground_m+0.3,ch,p,cam,0.55*1.72)); if(ws.size()>90)ws.pop_front();
        if(ws.size()>=20){std::vector<double>q(ws.begin(),ws.end());std::nth_element(q.begin(),q.begin()+q.size()/2,q.end());rp.person_width_m=q[q.size()/2];} }
      double dt=std::min(t-(tlast?tlast:t),0.5); tlast=t;
      if (sh.settled()) { double er=a-sh.bias_m()-tr; err.push_back(std::fabs(er)); off+=std::clamp(0.8*(er-off),-0.5,0.5)*dt; if(t-t0>10){lo=std::min(lo,-off);hi=std::max(hi,-off);} ++N; nu+=!w.upright();
        if (tr_ && (t-lt>=1.0 || w.upright()!=pu)) { lt=t; pu=w.upright(); double hp2=VisualHeight::camera_height_m(y1,y2,1.72,p,cam); double tall=height_range_m(y1,y2,1.72,p,cam), wide=rp.person_width_m>0?width_range_m(bw,rp.person_width_m,hp2,p,cam,0.55*1.72):-1;
          printf("%6.1f auto %5.2f true %5.2f pic %5.2f bias %5.2f err %5.2f share %4.2f shape %4.2f width %.2f %s lower %.3f\n",t,a,tr,hp2,sh.bias_m(),er,wide/tall,bh/bw,rp.person_width_m,w.upright()?"UP":"--",
#ifdef NEW
 w.lower_m()
#else
 0.0
#endif
 ); } }
    }
    if (err.empty()) continue; std::sort(err.begin(),err.end()); std::string s=v[f]; s=s.substr(s.rfind('/')+1);
    printf("%-22s med %.2f p95 %.2f  too low %.2f  too high %.2f  notup %3d%% alarms %d\n",s.c_str(),err[err.size()/2],err[err.size()*95/100],lo,hi,100*nu/std::max(1,N),al);
  }
}

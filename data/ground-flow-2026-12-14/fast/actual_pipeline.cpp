#include "vision/ground_flow.hpp"
#include <opencv2/opencv.hpp>
#include <fstream>
#include <sstream>
#include <iostream>
#include <string>
#include <vector>
struct Row{int i;double t,h,n,e,y,p,r,yl,pl,rl;};
int main(){std::ifstream f("frames.csv");std::string line;std::getline(f,line);std::vector<Row> rows;while(std::getline(f,line)){std::stringstream ss(line);std::string x;std::vector<double> a;while(std::getline(ss,x,','))a.push_back(std::stod(x));if(a.size()==11)rows.push_back({(int)a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10]});}
cv::VideoCapture v("/home/user/node_logs/gf_follow.avi");if(!v.isOpened())return 2;GroundFlowParams p;GfCamera c;c.f_px=489.95;c.cx=320;c.cy=240;c.pitch_deg=25;p.min_distance_px=6;p.back_check_px=.5;p.horizon_margin_px=30;p.box_margin_px=10;GroundFlow a(p,c),b(p,c),d(p,c);cv::Mat im,g;int ix=0;std::ofstream out("actual_pipeline.csv");out<<"idx,time,north,east,base_ok,base_n,base_e,base_span,delay_ok,delay_n,delay_e,delay_span,drop_ok,drop_n,drop_e,drop_span\n";size_t j=0;while(v.read(im)&&j<rows.size()){if(ix==rows[j].i){Row r=rows[j++];if(r.t<100){ix++;continue;}if(r.t>120)break;cv::resize(im,im,cv::Size(640,480));cv::cvtColor(im,g,cv::COLOR_BGR2GRAY);auto A=a.update(g,r.t,{r.y,r.p,r.r},r.h,{});auto B=b.update(g,r.t,{r.yl,r.pl,r.rl},r.h,{});GroundFlowOut D;bool drop=(ix%5==0)||(r.t>=110&&r.t<111);if(!drop)D=d.update(g,r.t,{r.y,r.p,r.r},r.h,{});out<<ix<<","<<r.t<<","<<r.n<<","<<r.e<<","<<A.ok<<","<<A.vn<<","<<A.ve<<","<<A.span_s<<","<<B.ok<<","<<B.vn<<","<<B.ve<<","<<B.span_s<<","<<(drop?-1:(int)D.ok)<<","<<D.vn<<","<<D.ve<<","<<D.span_s<<"\n";}ix++;}std::cerr<<"processed "<<j<<" matched frames\n";}



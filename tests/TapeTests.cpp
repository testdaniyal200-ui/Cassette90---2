#include "TapeEngine.h"
#include <cmath>
#include <iostream>
#include <limits>
#include <vector>
#include <cstdlib>
using cassette::TapeEngine;using cassette::Params;
void check(bool v,const char* name){if(!v){std::cerr<<"FAIL: "<<name<<'\n';std::exit(1);}std::cout<<"PASS: "<<name<<'\n';}
constexpr double pi=3.141592653589793;
std::vector<float> tone(double sr,double freq,int n){std::vector<float> x(n);for(int i=0;i<n;++i)x[i]=.4f*float(std::sin(2*pi*freq*i/sr));return x;}
double rms(const std::vector<float>& x,int start){double sum=0;for(int i=start;i<int(x.size());++i)sum+=x[i]*x[i];return std::sqrt(sum/(x.size()-start));}
void run(TapeEngine& e,std::vector<float>& x,Params p,int block=127){for(int i=0;i<int(x.size());i+=block){float* a[]={x.data()+i};e.process(a,1,std::min(block,int(x.size())-i),p);}}
int main(){for(double sr:{44100.,48000.,96000.,192000.}){
    TapeEngine e;e.prepare(sr,1,{0,0,0});int n=int(sr*2),lat=e.latencySamples();auto x=tone(sr,440,n),orig=x;run(e,x,{0,0,0});float err=0;for(int i=lat;i<n;++i)err=std::max(err,std::abs(x[i]-orig[i-lat]));check(err<1e-7f,"dry path is sample-exact after reported latency");
    e.reset({0,0,1});x=orig;run(e,x,{0,0,1});err=0;for(int i=lat;i<n;++i)err=std::max(err,std::abs(x[i]-orig[i-lat]));check(err<1e-6,"zero wear and warmth wet is transparent");
    e.reset({1,1,1});x.assign(n,0);run(e,x,{1,1,1});check(rms(x,0)==0,"silence stays silent at maximum settings");
    auto hi=tone(sr,10000,n);e.reset({0,0,1});auto dry=hi;run(e,dry,{0,0,1});e.reset({1,0,1});auto wet=hi;run(e,wet,{1,0,1});check(rms(wet,int(sr))<rms(dry,int(sr))*.7,"wear reduces high-frequency energy");
    auto low=tone(sr,440,n);e.reset({1,0,1});wet=low;run(e,wet,{1,0,1});double minPeriod=1e9,maxPeriod=0;int last=-1;for(int i=int(sr*.3);i<n;++i)if(wet[i-1]<0&&wet[i]>=0){if(last>0){minPeriod=std::min(minPeriod,double(i-last));maxPeriod=std::max(maxPeriod,double(i-last));}last=i;}check(maxPeriod-minPeriod>=2,"wear changes pitch period");
    e.reset({0,1,1});wet=low;run(e,wet,{0,1,1});double h3=0,h3c=0;for(int i=int(sr);i<n;++i){h3+=wet[i]*std::sin(2*pi*1320*i/sr);h3c+=wet[i]*std::cos(2*pi*1320*i/sr);}check(std::hypot(h3,h3c)/(n-int(sr))*2>.004,"warmth generates third harmonic");
    e.prepare(sr,2,{0,0,0});auto l=low,r=low;for(auto& v:r)v=-v;for(int i=0;i<n;i+=31){float* a[]={l.data()+i,r.data()+i};e.process(a,2,std::min(31,n-i),{float(i%997)/997.f,1.f,float(i%503)/503.f});}bool good=true;for(int i=0;i<n;++i)good&=std::isfinite(l[i])&&std::isfinite(r[i])&&std::abs(l[i])<2&&std::abs(r[i])<2;check(good,"stereo modulation and fast automation remain finite and bounded");
    e.prepare(sr,1,{.8f,.3f,.6f});auto a=low,b=low;run(e,a,{.8f,.3f,.6f},64);e.reset({.8f,.3f,.6f});run(e,b,{.8f,.3f,.6f},511);check(a==b,"block partition does not change deterministic DSP");
    e.prepare(sr,2,{1,1,1});auto nl=low,nr=low;for(int i=0;i<n;++i){nl[i]=(i%3==0)?std::numeric_limits<float>::quiet_NaN():(i%3==1?std::numeric_limits<float>::infinity():low[i]);nr[i]=-nl[i];}for(int i=0;i<n;i+=64){float* a[]={nl.data()+i,nr.data()+i};e.process(a,2,std::min(64,n-i),{1,1,1});}bool finite=true;for(int i=0;i<n;++i)finite&=std::isfinite(nl[i])&&std::isfinite(nr[i]);check(finite,"non-finite input stays finite");
    e.prepare(sr,1,{.8f,.3f,.6f});auto c=low,d=low;run(e,c,{.8f,.3f,.6f},1);e.reset({.8f,.3f,.6f});run(e,d,{.8f,.3f,.6f},1024);check(c==d,"single-sample blocks are deterministic");
}return 0;}

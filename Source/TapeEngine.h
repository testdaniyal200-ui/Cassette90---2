#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>
namespace cassette {
struct Params { float wear=.25f, warmth=.35f, mix=.70f; };
class TapeEngine {
    struct Channel { std::vector<float> delay; float low=0, hissLow=0; uint32_t rng=1; };
    std::array<Channel,2> ch;
    double sr=48000, phase=0, flutter=0, drift=0;
    int latency=576, pos=0, length=0, count=2;
    float smWear=.25f, smWarm=.35f, smMix=.70f, smoothing=.001f;
    float env=0, drop=1, dropTarget=1, envRelease=.999f, dropSpeed=.002f, dropRecovery=.001f;
    int dropRemain=0; uint32_t sharedRng=90;
    static constexpr double tau=6.283185307179586;
    static float clamp01(float x) noexcept {return std::isfinite(x)?std::clamp(x,0.f,1.f):0.f;}
    static float random(uint32_t& s) noexcept {s^=s<<13;s^=s>>17;s^=s<<5;return float(s>>8)*(1.f/16777216.f);}
    static float sat(float x,float w) noexcept {const float d=1.f+3.0f*w;const float z=std::clamp(x*d,-12.f,12.f);const float y=std::tanh(z)/d;return x+(y-x)*w;}
    float read(const Channel& c,double delay) const noexcept {
        double p=double(pos)-delay; if(p<0)p+=length; if(p<0)p=0; if(p>=length)p=length-1; int i=static_cast<int>(p);float f=static_cast<float>(p-i);int j=(i+1==length)?0:i+1;return c.delay[i]+(c.delay[j]-c.delay[i])*f;
    }
public:
    void prepare(double sampleRate,int channels,Params p={}) {
        if(!std::isfinite(sampleRate))sampleRate=48000.;
        sr=std::clamp(sampleRate,8000.,384000.);count=std::clamp(channels,1,2);
        latency=int(std::round(sr*.012));length=std::max(32,int(std::ceil(sr*.025))+4);
        for(auto& c:ch)c.delay.assign(size_t(length),0.f);
        smoothing=float(1-std::exp(-1/(sr*.025)));envRelease=float(std::exp(-1/(sr*.12)));dropSpeed=float(1-std::exp(-1/(sr*.006)));dropRecovery=float(1-std::exp(-1/(sr*.030)));reset(p);
    }
    void reset(Params p={}) noexcept {
        for(int i=0;i<2;++i){auto& c=ch[size_t(i)];std::fill(c.delay.begin(),c.delay.end(),0.f);c.low=c.hissLow=0;c.rng=0x94d049bbu+uint32_t(i)*317u;}
        pos=0;phase=flutter=drift=0;env=0;drop=dropTarget=1;dropRemain=0;sharedRng=90;smWear=clamp01(p.wear);smWarm=clamp01(p.warmth);smMix=clamp01(p.mix);
    }
    int latencySamples() const noexcept {return latency;}
    float activity() const noexcept {return env;}
    void process(float* const* data,int channels,int samples,Params p,bool bypass=false) noexcept {
        if(length==0||!data)return;
        channels=std::min({channels,count,2});
        if(channels<1)return;
        p={clamp01(p.wear),clamp01(p.warmth),clamp01(p.mix)};
        for(int n=0;n<samples;++n){
            smWear+=smoothing*(p.wear-smWear);smWarm+=smoothing*(p.warmth-smWarm);smMix+=smoothing*((bypass?0.f:p.mix)-smMix);
            float w=smWear, w2=w*w; float peak=0;
            for(int c=0;c<channels;++c){float x=data[c][n];if(!std::isfinite(x))x=0;peak=std::max(peak,std::abs(x));ch[size_t(c)].delay[size_t(pos)]=x;}
            env=std::max(peak,env*envRelease); if(env<1e-12f)env=0;
            phase+=tau*.63/sr;flutter+=tau*7.1/sr;drift+=tau*.117/sr;if(phase>=tau)phase-=tau;if(flutter>=tau)flutter-=tau;if(drift>=tau)drift-=tau;
            double mod=sr*w*(.0028*std::sin(phase)+.00031*std::sin(flutter)+.0014*std::sin(drift));
            if(dropRemain>0){if(--dropRemain==0)dropTarget=1;}else if(w>.02f && random(sharedRng)<w2*2.f/float(sr)){dropTarget=1.f-(.18f+.65f*random(sharedRng))*w;dropRemain=int(sr*(.012+.075*random(sharedRng)));}
            drop+=(dropTarget<drop?dropSpeed:dropRecovery)*(dropTarget-drop);
            const float cutoff=std::min(float(sr*.45),18000.f*std::pow(.18f,w)*std::pow(.78f,smWarm));
            const float alpha=float(1-std::exp(-tau*cutoff/sr));const float hissGate=std::min(1.f,env*16.f);
            for(int k=0;k<channels;++k){auto& c=ch[size_t(k)];const float dry=read(c,latency);float wet=read(c,latency+mod);wet=sat(wet,smWarm);c.low+=alpha*(wet-c.low);if(std::abs(c.low)<1e-15f)c.low=0;wet+=(c.low-wet)*std::min(1.f,w+smWarm*.45f);
                float white=random(c.rng)*2-1;c.hissLow+=.12f*(white-c.hissLow);float hiss=(white-c.hissLow)*.0045f*w2*hissGate;wet=wet*drop+hiss;
                data[k][n]=dry+(wet-dry)*smMix;
            }
            if(++pos>=length)pos=0;
        }
    }
};
}

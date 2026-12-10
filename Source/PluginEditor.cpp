#include "PluginEditor.h"
#include <BinaryData.h>
using namespace juce;
namespace {Image load(const void* p,int n){return ImageCache::getFromMemory(p,n);}void image(Graphics& g,const Image& im,float x,float y,float w,float h){g.drawImage(im,Rectangle<float>(x,y,w,h));}}
CassetteEditor::CassetteEditor(CassetteProcessor& p):AudioProcessorEditor(p),processor(p){
    panel=load(BinaryData::panel_fixed_png,BinaryData::panel_fixed_pngSize);reel=load(BinaryData::reel_png,BinaryData::reel_pngSize);glass=load(BinaryData::glass_png,BinaryData::glass_pngSize);body=load(BinaryData::knob_body_png,BinaryData::knob_body_pngSize);pointer=load(BinaryData::knob_pointer_png,BinaryData::knob_pointer_pngSize);thumb=load(BinaryData::slider_thumb_png,BinaryData::slider_thumb_pngSize);
    setup(wear,"Wear",false,.25);setup(warmth,"Warmth",true,.35);setup(mix,"Mix",true,.70);
    wa=std::make_unique<Attachment>(p.state,"wear",wear);ha=std::make_unique<Attachment>(p.state,"warmth",warmth);ma=std::make_unique<Attachment>(p.state,"mix",mix);
    setResizable(true,true);setResizeLimits(720,480,1536,1024);if(auto* c=getConstrainer())c->setFixedAspectRatio(1.5);setSize(960,640);startTimerHz(30);
}
CassetteEditor::~CassetteEditor(){stopTimer();wa.reset();ha.reset();ma.reset();wear.setLookAndFeel(nullptr);warmth.setLookAndFeel(nullptr);mix.setLookAndFeel(nullptr);}
void CassetteEditor::setup(Slider& s,const char* name,bool rotary,double def){
    s.setName(name);s.setTitle(name);s.setDescription(String(name)+" parameter");s.setTooltip(String(name)+" — drag to adjust, double-click to reset");s.setLookAndFeel(&look);s.setSliderStyle(rotary?Slider::RotaryVerticalDrag:Slider::LinearHorizontal);s.setTextBoxStyle(Slider::NoTextBox,false,0,0);s.setRange(0,1,.001);s.setDoubleClickReturnValue(true,def);s.setScrollWheelEnabled(true);s.setWantsKeyboardFocus(true);s.setMouseCursor(MouseCursor::PointingHandCursor);
    if(rotary)s.setRotaryParameters(MathConstants<float>::pi*1.25f,MathConstants<float>::pi*2.75f,true);
    s.onValueChange=[this]{repaint();};addAndMakeVisible(s);
}
void CassetteEditor::rotated(Graphics& g,const Image& im,float cx,float cy,float size,float rad){const float scale=size/float(im.getWidth());g.drawImageTransformed(im,AffineTransform::scale(scale).translated(cx-size*.5f,cy-size*.5f).rotated(rad,cx,cy));}
void CassetteEditor::paint(Graphics& g){
    g.fillAll(Colour(0xff17120e));g.addTransform(AffineTransform::scale(float(getWidth())/1536.f,float(getHeight())/1024.f));g.setImageResamplingQuality(Graphics::highResamplingQuality);
    image(g,panel,0,0,1536,1024);
    rotated(g,reel,559,448,210,angle+.2617994f);rotated(g,reel,979,448,210,angle+.6108652f);image(g,glass,446,333,650,230);
    for(auto pair:{std::pair<float,Slider*>{246.f,&warmth},{1291.f,&mix}}){const float a=MathConstants<float>::pi*(-.75f+1.5f*float(pair.second->getValue()));image(g,body,pair.first-115,323,230,230);rotated(g,pointer,pair.first,438,230,a);}
    image(g,thumb,527+586*float(wear.getValue())-55,621,110,100);
    // Keyboard focus is a transient indication, not part of the static artwork.
    g.setColour(Colour(0xffedc886).withAlpha(.85f));if(warmth.hasKeyboardFocus(false))g.drawEllipse(120,312,252,252,2);if(mix.hasKeyboardFocus(false))g.drawEllipse(1165,312,252,252,2);if(wear.hasKeyboardFocus(false))g.drawRoundedRectangle(503,636,630,58,22,2);
}
void CassetteEditor::resized(){auto bounds=[&](float x,float y,float w,float h){return Rectangle<float>(x*getWidth()/1536.f,y*getHeight()/1024.f,w*getWidth()/1536.f,h*getHeight()/1024.f).toNearestInt();};warmth.setBounds(bounds(116,308,260,260));mix.setBounds(bounds(1161,308,260,260));wear.setBounds(bounds(527,621,586,90));}
void CassetteEditor::timerCallback(){const float a=processor.activity.load(std::memory_order_relaxed);if(processor.transport.load(std::memory_order_relaxed)||a>.0002f){angle=std::fmod(angle+.10f+.12f*jlimit(0.f,1.f,a*3),MathConstants<float>::twoPi);}repaint();}

#pragma once
#include "PluginProcessor.h"
class CassetteEditor final : public juce::AudioProcessorEditor, private juce::Timer {
public:
    explicit CassetteEditor(CassetteProcessor&);
    ~CassetteEditor() override;
    void paint(juce::Graphics&) override;
    void resized() override;
private:
    struct InvisibleLook final : juce::LookAndFeel_V4 {
        void drawRotarySlider(juce::Graphics&,int,int,int,int,float,float,float,juce::Slider&) override {}
        void drawLinearSlider(juce::Graphics&,int,int,int,int,float,float,float,juce::Slider::SliderStyle,juce::Slider&) override {}
        int getSliderThumbRadius(juce::Slider&) override {return 0;}
        juce::Slider::SliderLayout getSliderLayout(juce::Slider& s) override {juce::Slider::SliderLayout l;l.sliderBounds=s.getLocalBounds();return l;}
    } look;
    CassetteProcessor& processor;
    juce::Slider wear,warmth,mix;
    using Attachment=juce::AudioProcessorValueTreeState::SliderAttachment;
    std::unique_ptr<Attachment> wa,ha,ma;
    juce::Image panel,reel,glass,body,pointer,thumb;
    juce::TooltipWindow tooltip{this,600};
    float angle=0;
    void timerCallback() override;
    void setup(juce::Slider&,const char*,bool,double);
    static void rotated(juce::Graphics&,const juce::Image&,float,float,float,float);
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CassetteEditor)
};

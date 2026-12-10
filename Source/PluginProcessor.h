#pragma once
#include <JuceHeader.h>
#include "TapeEngine.h"
class CassetteProcessor final : public juce::AudioProcessor {
public:
    CassetteProcessor();
    void prepareToPlay(double,int) override;
    void releaseResources() override {}
    void reset() override { engine.reset(parameters()); activity.store(0); }
    bool isBusesLayoutSupported(const BusesLayout&) const override;
    void processBlock(juce::AudioBuffer<float>&,juce::MidiBuffer&) override;
    void processBlockBypassed(juce::AudioBuffer<float>&,juce::MidiBuffer&) override;
    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override {return true;}
    const juce::String getName() const override {return JucePlugin_Name;}
    bool acceptsMidi() const override {return false;}
    bool producesMidi() const override {return false;}
    bool isMidiEffect() const override {return false;}
    double getTailLengthSeconds() const override {return .8;}
    int getNumPrograms() override {return 1;}
    int getCurrentProgram() override {return 0;}
    void setCurrentProgram(int) override {}
    const juce::String getProgramName(int) override {return "Mixtape";}
    void changeProgramName(int,const juce::String&) override {}
    void getStateInformation(juce::MemoryBlock&) override;
    void setStateInformation(const void*,int) override;
    juce::AudioProcessorValueTreeState state;
    std::atomic<float> activity{0};
    std::atomic<bool> transport{false};
private:
    cassette::TapeEngine engine;
    std::atomic<float>* wear=nullptr,*warmth=nullptr,*mix=nullptr;
    static juce::AudioProcessorValueTreeState::ParameterLayout layout();
    cassette::Params parameters() const noexcept;
    void process(juce::AudioBuffer<float>&,bool) noexcept;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CassetteProcessor)
};

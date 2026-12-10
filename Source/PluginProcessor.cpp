#include "PluginProcessor.h"
#include "PluginEditor.h"
using namespace juce;
AudioProcessorValueTreeState::ParameterLayout CassetteProcessor::layout(){
    AudioProcessorValueTreeState::ParameterLayout l;
    auto add=[&](const char* id,const char* name,float def,bool mix){
        auto attrs=AudioParameterFloatAttributes().withStringFromValueFunction([mix](float v,int){return mix?String(v*100,0)+"%":String(v*10,1);}).withValueFromStringFunction([mix](const String& s){return jlimit(0.f,1.f,s.getFloatValue()/(mix?100.f:10.f));});
        l.add(std::make_unique<AudioParameterFloat>(ParameterID{id,1},name,NormalisableRange<float>(0.f,1.f,.001f),def,attrs));
    };add("wear","Wear",.25f,false);add("warmth","Warmth",.35f,false);add("mix","Mix",.70f,true);return l;
}
CassetteProcessor::CassetteProcessor():AudioProcessor(BusesProperties().withInput("Input",AudioChannelSet::stereo(),true).withOutput("Output",AudioChannelSet::stereo(),true)),state(*this,nullptr,"CASSETTE90_STATE",layout()){
    wear=state.getRawParameterValue("wear");warmth=state.getRawParameterValue("warmth");mix=state.getRawParameterValue("mix");
}
cassette::Params CassetteProcessor::parameters()const noexcept{return {wear->load(std::memory_order_relaxed),warmth->load(std::memory_order_relaxed),mix->load(std::memory_order_relaxed)};}
void CassetteProcessor::prepareToPlay(double sr,int){engine.prepare(sr,getTotalNumInputChannels(),parameters());setLatencySamples(engine.latencySamples());activity.store(0);transport.store(false);}
bool CassetteProcessor::isBusesLayoutSupported(const BusesLayout& l)const{auto out=l.getMainOutputChannelSet();return (out==AudioChannelSet::mono()||out==AudioChannelSet::stereo())&&out==l.getMainInputChannelSet();}
void CassetteProcessor::process(AudioBuffer<float>& b,bool bypass)noexcept{
    ScopedNoDenormals noDenormals;for(int i=getTotalNumInputChannels();i<b.getNumChannels();++i)b.clear(i,0,b.getNumSamples());
    bool running=false;if(auto* ph=getPlayHead())if(auto p=ph->getPosition())running=p->getIsPlaying();transport.store(running,std::memory_order_relaxed);
    engine.process(b.getArrayOfWritePointers(),b.getNumChannels(),b.getNumSamples(),parameters(),bypass);activity.store(engine.activity(),std::memory_order_relaxed);
}
void CassetteProcessor::processBlock(AudioBuffer<float>& b,MidiBuffer&){process(b,false);}
void CassetteProcessor::processBlockBypassed(AudioBuffer<float>& b,MidiBuffer&){process(b,true);}
AudioProcessorEditor* CassetteProcessor::createEditor(){return new CassetteEditor(*this);}
void CassetteProcessor::getStateInformation(MemoryBlock& dest){if(auto xml=state.copyState().createXml())copyXmlToBinary(*xml,dest);}
void CassetteProcessor::setStateInformation(const void* data,int bytes){if(auto xml=getXmlFromBinary(data,bytes))if(xml->hasTagName(state.state.getType()))state.replaceState(ValueTree::fromXml(*xml));}
AudioProcessor* JUCE_CALLTYPE createPluginFilter(){return new CassetteProcessor();}

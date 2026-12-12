// Symphony mixes: one click sets Channel 1's texture (pulse rate and width) and the
// Harmony style of Channels 2-4. Ranges, curves and power are kept, except
// Travelling Wave, which also chains power so a sensation moves across channels.
const HARMONY_LABELS={unison:'Unison',warm_interval:'Warm Interval',bright_counterpoint:'Bright Counterpoint',deep_undertow:'Deep Undertow',half_time:'Half-time',contrary_motion:'Contrary Motion',tidal_swell:'Tidal Swell',echo:'Echo'};
const HARMONY_HINTS={unison:'Same as Channel 1',warm_interval:'Rate ×1.12, a little narrower',bright_counterpoint:'Rate ×1.25, narrower and crisper',deep_undertow:'Rate ×0.6, wider, 300 ms behind',half_time:'Rate ×0.5, a slower rhythm',contrary_motion:'Rate falls as Channel 1 rises',tidal_swell:'Rate ×0.75, wider, 800 ms behind',echo:'Same as Channel 1, 600 ms behind'};

// tex(primary, primaryInvert, secondary, secondaryInvert, mix %, smoothing s)
const tex=(p,pi,s,si,mix,smooth)=>({p,pi,s,si,mix,smooth});
const SYMPHONY_MIXES={
  balanced_classic:{label:'Balanced Classic',hint:'Steady Ramp texture with some stroke detail; other channels a warm interval above.',
    frequency:tex('vector',false,'speed',true,60,3),width:tex('vector',true,'speed',false,35,3),harmony:'warm_interval'},
  contrary_motion:{label:'Contrary Motion',hint:'Other channels move their pulse rate the opposite way to Channel 1.',
    frequency:tex('vector',false,'speed',true,60,3),width:tex('vector',true,'speed',false,35,3),harmony:'contrary_motion'},
  call_response:{label:'Call & Response',hint:'Livelier Channel 1; the others answer it 600 ms later.',
    frequency:tex('vector',false,'speed',true,70,2),width:tex('vector',true,'speed',false,40,2),harmony:'echo'},
  anchored_groove:{label:'Anchored Groove',hint:'Slow, stable Ramp texture with a deep, wide undertow.',
    frequency:tex('vector',false,'speed',true,20,4),width:tex('vector',true,'speed',false,20,4),harmony:'deep_undertow'},
  velvet_drift:{label:'Velvet Drift',hint:'Very smooth, slowly drifting texture; the others swell behind it.',
    frequency:tex('vector',false,'speed',true,30,6),width:tex('vector',true,'speed',false,20,6),harmony:'tidal_swell'},
  kinetic_pulse:{label:'Kinetic Pulse',hint:'Texture follows each stroke closely; the others sit brighter above.',
    frequency:tex('speed',false,'vector',false,40,1.5),width:tex('speed',true,'vector',true,40,1.5),harmony:'bright_counterpoint'},
  travelling_wave:{label:'Travelling Wave',hint:'Each channel repeats the one before it 300 ms later, so the sensation moves across the electrodes. Also changes power and flattens the curves of Channels 2-4.',
    frequency:tex('vector',false,'speed',true,60,3),width:tex('vector',true,'speed',false,35,3),harmony:'unison',waveLagMs:300}
};

function applyMix(draft,key){
  const mix=SYMPHONY_MIXES[key];
  if(!mix)throw new Error('Unknown Symphony mix: '+key);
  const out=JSON.parse(JSON.stringify(draft));
  const volume=out.volume||{};
  if(!(volume.enabled&&Number(volume.delay_s)>0))out.volume={...volume,enabled:true,delay_s:2};
  const cap=Math.min(10,2*Number(out.volume.delay_s));
  const c1=out.channels[0];
  for(const stem of ['frequency','width']){
    const t=mix[stem];
    Object.assign(c1,{[stem+'_primary']:t.p,[stem+'_primary_invert']:t.pi,[stem+'_secondary']:t.s,[stem+'_secondary_invert']:t.si,
      [stem+'_mix']:t.mix,[stem+'_lag_ms']:0,[stem+'_smoothing_s']:Math.min(cap,t.smooth)});
  }
  for(let i=1;i<out.channels.length;i++){
    const c=out.channels[i];
    Object.assign(c,{harmony:mix.harmony,frequency_follow_ab:true,width_follow_ab:true});
    if(mix.waveLagMs){
      Object.assign(c,{power_primary:'ch'+i,power_primary_invert:false,power_mix:0,power_lag_ms:mix.waveLagMs,
        power_min:0,power_max:100,power_rest_enabled:false,power_damping_ms:0,power_smoothing_s:0,
        curve:{points:[[0,100],[100,100]],interpolation:c.curve?.interpolation||'smooth'}});
    }
  }
  if(mix.waveLagMs){
    const c=out.channels[0];
    if(!['volume','fixed','speed','vector','position'].includes(c.power_primary))c.power_primary='volume';
  }
  return out;
}
if(typeof module!=='undefined')module.exports={SYMPHONY_MIXES,HARMONY_LABELS,HARMONY_HINTS,applyMix};

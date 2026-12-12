const assert=require('assert');
const {SYMPHONY_MIXES,applyMix}=require('../symphony.js');
const fs=require('fs');const path=require('path');
const starter=JSON.parse(fs.readFileSync(path.join(__dirname,'..','starter-settings.json'),'utf8').replace(/^﻿/,''));

// Texture mixes keep power, ranges and curves; set Channel 1 texture and Harmony on 2-4.
for(const key of Object.keys(SYMPHONY_MIXES).filter(k=>k!=='travelling_wave')){
  const out=applyMix(starter,key);
  for(let i=0;i<4;i++){
    for(const k of Object.keys(starter.channels[i]).filter(k=>k.startsWith('power_')||k.endsWith('_min')||k.endsWith('_max')||k==='curve'))
      assert.deepStrictEqual(out.channels[i][k],starter.channels[i][k],key+' changed '+k+' on channel '+(i+1));
    if(i>0){assert.strictEqual(out.channels[i].harmony,SYMPHONY_MIXES[key].harmony);assert.ok(out.channels[i].frequency_follow_ab&&out.channels[i].width_follow_ab);}
  }
  assert.strictEqual(out.channels[0].frequency_primary,SYMPHONY_MIXES[key].frequency.p);
}
// The draft is not modified in place.
const before=JSON.stringify(starter);applyMix(starter,'velvet_drift');assert.strictEqual(JSON.stringify(starter),before);

// Smoothing is capped at twice the look-ahead delay; look-ahead is switched on if off.
let short=JSON.parse(before);short.volume={...short.volume,enabled:true,delay_s:1};
assert.strictEqual(applyMix(short,'velvet_drift').channels[0].frequency_smoothing_s,2);
let off=JSON.parse(before);off.volume={...off.volume,enabled:false};
const on=applyMix(off,'velvet_drift');assert.ok(on.volume.enabled);assert.strictEqual(on.volume.delay_s,2);assert.strictEqual(on.channels[0].frequency_smoothing_s,4);

// Travelling Wave chains power: Channel N follows Channel N-1, 300 ms later, on a flat curve.
const wave=applyMix(starter,'travelling_wave');
for(let i=1;i<4;i++){
  const c=wave.channels[i];
  assert.strictEqual(c.power_primary,'ch'+i);assert.strictEqual(c.power_lag_ms,300);assert.strictEqual(c.power_mix,0);
  assert.deepStrictEqual(c.curve.points,[[0,100],[100,100]]);
}
assert.deepStrictEqual(wave.channels[0].curve,starter.channels[0].curve);
assert.throws(()=>applyMix(starter,'nope'));
console.log('symphony ok');

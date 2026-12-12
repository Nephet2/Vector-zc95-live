const assert=require('assert');
const {startReadiness}=require('../startflow.js');
function frame(){return{version:'0.9.7',mode:'MFP LIVE',neutral:false,config:[1,2,3,4].map(i=>({enabled:i<4})),channels:[1,2,3,4].map(i=>({channel:i,state:i<4?'PREVIEW':'DISABLED'}))};}
const hw=(o={})=>({connected:true,connecting:false,requested:false,armed:false,dials:[0,0,0,0],...o});
const bt={mode:'bluetooth',scaleChecked:true};
const keys=r=>r.items.map(i=>i.key);

let r=startReadiness(frame(),hw(),bt);
assert.strictEqual(r.ready,true);assert.strictEqual(r.blocker,null);assert.strictEqual(r.dialWarning,null);
assert.deepStrictEqual(keys(r),['neutral','input','channel','settings','connected','scale']);

let f=frame();f.neutral=true;f.channels.forEach(c=>c.state='NEUTRAL');
r=startReadiness(f,hw(),bt);
assert.strictEqual(r.ready,false);assert.strictEqual(r.blocker,'release Hard Neutral');
assert.strictEqual(r.items[0].ok,false);assert.match(r.items[1].detail,/after Hard Neutral/);

f=frame();f.channels[1].state='STALE / NO INPUT';
assert.strictEqual(startReadiness(f,hw(),bt).blocker,'waiting for MFP movement');
f=frame();f.channels[0].state='BUFFERING';
assert.strictEqual(startReadiness(f,hw(),bt).blocker,'waiting for MFP movement');

f=frame();f.config.forEach(c=>c.enabled=false);f.channels.forEach(c=>c.state='DISABLED');
assert.strictEqual(startReadiness(f,hw(),bt).blocker,'enable a channel');

assert.strictEqual(startReadiness(frame(),hw({connected:false}),bt).blocker,'connect the ZC95');
assert.strictEqual(startReadiness(frame(),null,bt).blocker,'connect the ZC95');
assert.strictEqual(startReadiness(frame(),hw(),{mode:'bluetooth',scaleChecked:false}).blocker,'confirm Scale mode');

r=startReadiness(frame(),hw(),{mode:'wifi',scaleChecked:false});
assert.strictEqual(r.ready,true);assert(!keys(r).includes('scale'));

f=frame();f.mode='DEMO';r=startReadiness(f,hw(),bt);assert.strictEqual(r.ready,true);assert.match(r.items[1].label,/Demo/);

r=startReadiness(frame(),hw({dials:[0,35,null,0]}),bt);
assert.match(r.dialWarning,/Ch 2 at 35%/);assert.strictEqual(r.ready,true);
assert.strictEqual(startReadiness(frame(),hw({dials:[null,null,null,null]}),bt).dialWarning,null);
assert.strictEqual(startReadiness(frame(),hw({dials:[50,0,0,0],armed:true}),bt).dialWarning,null);

r=startReadiness(null,hw(),bt);assert.strictEqual(r.ready,false);assert.strictEqual(r.blocker,'waiting for the launcher');

// The first failing line is the blocker, in display order.
f=frame();f.neutral=true;assert.strictEqual(startReadiness(f,hw({connected:false}),{mode:'bluetooth',scaleChecked:false}).blocker,'release Hard Neutral');
// Unsaved or invalid settings block Start with a reason.
r=startReadiness(frame(),hw(),{...bt,settings:{ok:false,detail:'Fix Channel 1 Lag ms (highlighted).',blocker:'fix a highlighted setting'}});
assert.strictEqual(r.ready,false);assert.strictEqual(r.blocker,'fix a highlighted setting');assert.match(r.items.find(i=>i.key==='settings').detail,/Lag ms/);
r=startReadiness(frame(),hw(),{...bt,settings:{ok:false,detail:''}});assert.strictEqual(r.blocker,'saving settings');
assert.strictEqual(startReadiness(frame(),hw(),{...bt,settings:{ok:true}}).ready,true);
console.log('startflow ok');

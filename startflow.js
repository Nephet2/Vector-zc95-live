'use strict';
// Start readiness: what still stands between the user and Start output.
// Display only. ZC95Output.arm()/check() remain the final safety authority.
const START_LIVE_STATES=['PREVIEW','GATED OFF','BACKGROUND'];

function startReadiness(frame,hw,opts={}){
  const mode=opts.mode==='wifi'?'wifi':'bluetooth';
  const items=[];
  const neutral=!!frame?.neutral;
  items.push({key:'neutral',ok:frame?!neutral:null,label:neutral?'Hard Neutral is ON':'Hard Neutral is off',
    detail:neutral?'Output is locked at zero until you release it.':''});
  const enabled=frame?frame.config.map((c,i)=>c.enabled?i:-1).filter(i=>i>=0):[];
  let input={ok:null,label:'MFP sending movement',detail:'Waiting for the launcher.'};
  if(frame&&neutral)input.detail='Checked after Hard Neutral is released.';
  else if(frame&&!enabled.length)input.detail='Checked once a channel is enabled.';
  else if(frame){
    const waiting=enabled.filter(i=>!START_LIVE_STATES.includes(frame.channels[i]?.state));
    input.ok=!waiting.length;
    if(frame.mode==='DEMO')input.label='Demo running (no MFP needed)';
    input.detail=input.ok?'':'Play a script in MultiFunPlayer. Waiting on '+waiting.map(i=>'Ch '+(i+1)).join(', ')+'.';
  }
  items.push({key:'input',...input});
  items.push({key:'channel',ok:frame?enabled.length>0:null,label:'At least one channel enabled',
    detail:frame&&!enabled.length?'Tick Enabled on a channel below.':''});
  const settings=opts.settings||{ok:true,detail:''};
  items.push({key:'settings',ok:settings.ok,label:'Settings saved',detail:settings.ok?'':settings.detail||'Saving…'});
  const connected=!!hw?.connected;
  items.push({key:'connected',ok:connected,label:'ZC95 connected',
    detail:connected?'':hw?.connecting?'Connecting…':mode==='wifi'?'Enter the device IP and press Connect ZC95.':'Put the ZC95 in BLE remote mode and press Connect ZC95.'});
  if(mode==='bluetooth')items.push({key:'scale',ok:!!opts.scaleChecked,label:'ZC95 power dial mode set to Scale',
    detail:opts.scaleChecked?'':'Set it on the device, then tick the box.'});
  const blockers={neutral:'release Hard Neutral',input:'waiting for MFP movement',channel:'enable a channel',settings:(opts.settings&&opts.settings.blocker)||'saving settings',connected:'connect the ZC95',scale:'confirm Scale mode'};
  const first=items.find(i=>i.ok===false);
  const ready=!!frame&&items.every(i=>i.ok===true);
  const blocker=!frame?'waiting for the launcher':ready?null:first?blockers[first.key]:'waiting for MFP movement';
  let dialWarning=null;
  if(hw&&!hw.armed&&Array.isArray(hw.dials)){
    const high=hw.dials.map((v,i)=>[v,i]).filter(([v])=>typeof v==='number'&&v>0);
    if(high.length)dialWarning='Turn the ZC95 dials to zero before starting ('+high.map(([v,i])=>'Ch '+(i+1)+' at '+Math.round(v)+'%').join(', ')+').';
  }
  return{items,ready,blocker,dialWarning};
}
if(typeof module!=='undefined')module.exports={startReadiness,START_LIVE_STATES};

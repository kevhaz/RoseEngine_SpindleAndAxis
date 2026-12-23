// The monitor's web page: polls /status once a second. Kept small and self-contained (no internet needed).
#pragma once
static const char PAGE_HTML[] = R"HTML(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ELFOS Monitor</title>
<style>
 body{margin:0;font-family:Georgia,serif;background:#20443d;color:#f3d78a;min-height:100vh;
      background-image:radial-gradient(circle at 30% 20%,#3a7266 0,#20443d 70%)}
 .wrap{max-width:440px;margin:0 auto;padding:22px 18px}
 h1{font-variant:small-caps;letter-spacing:2px;font-size:22px;margin:0 0 14px;text-align:center;
    text-shadow:1px 1px 0 #0b1a16}
 .plate{background:linear-gradient(#f6dc92,#c99a3c 55%,#8a6216);border:2px solid #4a3208;border-radius:14px;
        padding:16px;color:#2a1a06;box-shadow:0 3px 8px #0008;margin-bottom:14px}
 .mode{font-variant:small-caps;font-size:26px;font-weight:bold;text-align:center}
 .state{margin:10px auto 0;width:max-content;padding:6px 18px;border-radius:20px;font-weight:bold;
        border:2px solid #4a3208;color:#fff6e0;background:#6a4a12}
 .Running{background:#2f6a22}.Finished{background:#1d4f8a}.Stopped{background:#9a1f10;animation:pulse 1s infinite}
 @keyframes pulse{50%{opacity:.55}}
 .bar{height:26px;border-radius:13px;background:#0e1f19;border:2px solid #4a3208;overflow:hidden;margin-top:8px}
 .fill{height:100%;width:0;background:linear-gradient(90deg,#8a5a10,#e0b048,#fff0b8);transition:width .6s}
 .pct{font-size:44px;font-weight:bold;text-align:center;color:#2a1a06}
 .small{font-size:13px;color:#cfe3d8;text-align:center;line-height:1.6}
 .warn{background:#9a1f10;color:#fff6e0;border-radius:10px;padding:10px;margin-bottom:14px;display:none}
</style></head><body><div class="wrap">
<h1>ELFOS Cut Monitor</h1>
<div class="warn" id="warn"></div>
<div class="plate"><div class="mode" id="mode">-</div><div class="state" id="state">Idle</div></div>
<div class="plate"><div class="pct" id="pct">--</div><div class="bar"><div class="fill" id="fill"></div></div></div>
<div class="small" id="info">Connecting...</div>
<p style="text-align:center;margin-top:22px"><a href="/builder" style="color:#f3d78a;font-variant:small-caps;font-size:17px;letter-spacing:1px">Program Builder ▸</a> &nbsp;·&nbsp; <a href="/display" style="color:#f3d78a;font-variant:small-caps;font-size:17px;letter-spacing:1px">Workshop display ▸</a></p>
<p style="text-align:center;margin-top:6px;font-size:13px"><a href="#" id="testNtfy" style="color:#cfe3d8">Send a test notification</a> &nbsp;·&nbsp; <a href="/update" style="color:#cfe3d8">Update the monitor</a></p>
<p id="ntfyMsg" style="text-align:center;font-size:13px;color:#f3d78a;min-height:1em"></p>
<script>
document.getElementById('testNtfy').onclick=e=>{e.preventDefault();const m=document.getElementById('ntfyMsg');m.textContent='Sending...';
 fetch('/api/testnotify',{method:'POST'}).then(r=>r.text()).then(t=>m.textContent=t).catch(()=>m.textContent='The monitor did not answer.');};
</script>
</div><script>
const $=id=>document.getElementById(id);
async function poll(){
 try{
  const s=await (await fetch('/status',{cache:'no-store'})).json();
  $('mode').textContent=s.mode; const st=$('state'); st.textContent=s.state; st.className='state '+s.state;
  const p=s.progress<0?0:s.progress; $('pct').textContent=s.progress<0?'--':p+'%'; $('fill').style.width=p+'%';
  let w='';
  if(s.wrongWire) w='Hearing the touchscreen\'s side of the cable, not the Teensy\'s: move the wire to the other signal pin.';
  else if(s.commands==0) w='No data from the controller yet. Check the wiring and that ELFOS is running.';
  else if(s.state=='Stopped') w='STOPPED: '+s.alarm;
  $('warn').textContent=w; $('warn').style.display=w?'block':'none';
  let t=s.state=='Running'?'Progress last moved '+s.sinceProgress+' s ago':'';
  $('info').textContent=(t?t+' · ':'')+'Last data '+s.sinceCommand+' s ago · Wi-Fi '+s.rssi+' dBm';
  if(s.state=='Finished'||s.state=='Stopped') document.title=(s.state=='Finished'?'✔ ':'⚠ ')+'ELFOS Monitor';
  else document.title='ELFOS Monitor';
 }catch(e){ $('info').textContent='Monitor not reachable'; }
}
poll(); setInterval(poll,1000);
</script></body></html>)HTML";

// update_page.h - the "Update monitor" page: upload a new firmware file (.bin) over Wi-Fi.
// Shown at /update after the browser asks for the update password (OTA_PASSWORD in secrets.h).
#pragma once

static const char UPDATE_HTML[] = R"HTML(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Update the monitor</title>
<style>
 body{margin:0;background:#20443d;color:#f3d78a;font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
 .wrap{max-width:520px;margin:0 auto;padding:16px}
 h1{font-family:Georgia,serif;font-variant:small-caps;letter-spacing:1px;text-align:center;font-size:24px;margin:8px 0 14px}
 .plate{background:#f7f0dc;color:#2a1a06;border:2px solid #8a6216;border-radius:12px;padding:14px;margin-bottom:14px}
 .btn{background:linear-gradient(#f6dc92,#d9ad4f 55%,#a57a24);color:#2a1a06;border:1.5px solid #4a3208;border-radius:9px;
      padding:9px 16px;font:600 16px system-ui;cursor:pointer;width:100%;margin-top:12px}
 .btn[disabled]{opacity:.45}
 input[type=file]{width:100%;font-size:15px}
 .bar{height:22px;border-radius:11px;background:#0e1f19;border:2px solid #4a3208;overflow:hidden;margin-top:12px}
 .fill{height:100%;width:0;background:linear-gradient(90deg,#8a5a10,#e0b048,#fff0b8)}
 .msg{margin-top:10px;font-weight:600;min-height:1.4em}
 .err{color:#9a1f10}.ok{color:#1d6a3a}
 .small{font-size:13px;color:#5b4a2a}
 a{color:#f3d78a}
</style></head><body><div class="wrap">
<h1>Update the monitor</h1>
<div class="plate">
 <div class="small">Running now: <b>%BUILD%</b></div>
 <p>In the Arduino IDE choose <b>Sketch &rarr; Export Compiled Binary</b>, then pick the
 <b>ESP32_Monitor.ino.bin</b> file it makes (in the sketch's <b>build</b> folder). Not the files ending in
 <i>bootloader</i>, <i>partitions</i> or <i>merged</i>.</p>
 <input type="file" id="f" accept=".bin">
 <button class="btn" id="go" disabled>Install</button>
 <div class="bar"><div class="fill" id="fill"></div></div>
 <div class="msg" id="msg"></div>
 <p class="small">Only the monitor restarts; the rose engine carries on. If anything goes wrong part-way, the monitor
 keeps running the version it has now.</p>
</div>
<p style="text-align:center"><a href="/">&larr; Back to the monitor</a></p>
</div>
<script>
const f=document.getElementById('f'),go=document.getElementById('go'),fill=document.getElementById('fill'),
      msg=document.getElementById('msg');
function say(t,c){msg.textContent=t;msg.className='msg '+(c||'');}
f.onchange=()=>{const x=f.files[0];go.disabled=!x;say('');
  if(x&&!/\.bin$/i.test(x.name)){go.disabled=true;say('That is not a .bin file.','err');}
  else if(x&&/bootloader|partitions|merged/i.test(x.name)){go.disabled=true;say('Pick ESP32_Monitor.ino.bin, not '+x.name+'.','err');}};
go.onclick=()=>{
  const x=f.files[0];if(!x)return;go.disabled=true;f.disabled=true;say('Sending '+x.name+'...');
  const fd=new FormData();fd.append('firmware',x,x.name);
  const r=new XMLHttpRequest();r.open('POST','/update');
  r.upload.onprogress=e=>{if(e.lengthComputable)fill.style.width=(100*e.loaded/e.total)+'%';};
  r.onload=()=>{
    if(r.status==200){fill.style.width='100%';say('Installed. The monitor is restarting; this page reloads in 15 seconds.','ok');
      setTimeout(()=>location.href='/',15000);}
    else{say('Not installed: '+(r.responseText||('error '+r.status))+'. The monitor is still running its old version.','err');
      go.disabled=false;f.disabled=false;}};
  r.onerror=()=>{say('The connection dropped. If the monitor page still shows the old version, try again.','err');
      go.disabled=false;f.disabled=false;};
  r.send(fd);};
</script></body></html>)HTML";

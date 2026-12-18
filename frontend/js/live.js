import {api, el, btn, tools, line, title, note, pill} from './ui.js'

const prompts = {
  center:'Look straight ahead', left:'← Turn left', right:'Turn right →', return:'Face forward',
  checked:'Checked', closer:'Move closer', unknown:'No class match',
  duplicate:'Duplicate match', unverified:'Liveness uncertain'
}

function overlay(canvas, faces, width, height) {
  canvas.width=width
  canvas.height=height
  const ctx=canvas.getContext('2d')
  const size=Math.max(14,Math.round(width/52))
  ctx.font='600 '+size+'px Segoe UI, sans-serif'
  ctx.lineWidth=3
  for(const face of faces){
    const [left,top,w,h]=face.box
    const x=(1-left-w)*width,y=top*height
    const color=face.status==='checked'?'#74efbd':face.roll?'#ffe094':'#ffb49b'
    ctx.strokeStyle=color
    ctx.strokeRect(x,y,w*width,h*height)
    const text=prompts[face.status]
    const length=ctx.measureText(text).width+16
    const tx=Math.max(0,Math.min(x,width-length)),ty=Math.max(0,y-size-14)
    ctx.fillStyle=color
    ctx.fillRect(tx,ty,length,size+12)
    ctx.fillStyle='#102c24'
    ctx.fillText(text,tx+8,ty+size+1)
  }
}

export async function liveCamera(q, rows, onChecked) {
  const video=el('video'), canvas=el('canvas'), capture=el('canvas')
  video.autoplay=true
  video.playsInline=true
  video.muted=true
  const progress=pill('Starting…'), status=note('Checking enrolled portraits…')
  status.setAttribute('role','status')
  const people=el('div','live-people'), list=el('div','live-list'), enrollment=note('')
  const finish=btn('Review register',()=>dialog.close(),'primary')
  const dialog=el('dialog','live-dialog',
    line(title('Live attendance'),progress),
    note(q.year+' · '+q.branch.toUpperCase()+' · '+q.subject+' · '+q.date),
    el('div','live-layout',
      el('div','',el('div','preview',video,canvas),status,people),
      el('div','checked-list',el('h3','','Checked this session'),enrollment,list)),
    line(el('small','','Review matches, then choose Save attendance in the register.'),finish))
  dialog.setAttribute('aria-label','Live attendance')
  document.body.append(dialog)
  dialog.showModal()
  const checked=new Map()
  const renderList=()=>list.replaceChildren(...(checked.size?[...checked.values()].map(s=>
    el('div','live-person',el('b','',s.name),el('small','',s.roll))):[note('Waiting for the first live match.')]))
  renderList()
  let token, timer, sequence=0, stream, stopped=false
  function stop(){
    stopped=true
    clearTimeout(timer)
    stream?.getTracks().forEach(t=>t.stop())
    video.srcObject=null
    if(token){
      const scan=token
      token=null
      api('/attendance/live/stop',{scan}).catch(()=>{})
    }
  }
  const hide=()=>{if(document.hidden && dialog.open) dialog.close()}
  dialog.onclose=()=>{
    stop()
    document.removeEventListener('visibilitychange',hide)
    window.removeEventListener('pagehide',stop)
    dialog.remove()
  }
  window.addEventListener('pagehide',stop)
  document.addEventListener('visibilitychange',hide)
  function fail(message){
    stop()
    canvas.getContext('2d').clearRect(0,0,canvas.width,canvas.height)
    status.textContent=message
    status.className='error'
    progress.textContent='Stopped'
    people.replaceChildren()
  }
  async function sample(){
    if(stopped || !dialog.open) return
    try {
      if(!video.videoWidth || !stream.active) throw Error('Camera disconnected. Reopen live attendance.')
      const scale=Math.min(1,1280/Math.max(video.videoWidth,video.videoHeight))
      capture.width=Math.round(video.videoWidth*scale)
      capture.height=Math.round(video.videoHeight*scale)
      capture.getContext('2d').drawImage(video,0,0,capture.width,capture.height)
      const image=capture.toDataURL('image/jpeg',.88)
      const result=await api('/attendance/live/frame',{scan:token,sequence:++sequence,image})
      if(stopped || !dialog.open) return
      overlay(canvas,result.faces,capture.width,capture.height)
      for(const s of result.matched){
        if(!checked.has(s.roll)){
          checked.set(s.roll,s)
          onChecked(s)
        }
      }
      if(result.matched.length) renderList()
      progress.textContent=checked.size+' / '+rows.length+' checked'
      status.textContent=result.faces.length?
        result.faces.length+' in view · Follow the arrow on your own face, then look forward.':
        'No faces in view. Look at the camera in even light.'
      if(result.faces.some(f=>f.status==='unverified')) status.textContent+=' Possible photo or screen. Try better lighting or verify manually.'
      people.replaceChildren(...result.faces.map(f=>pill((f.name?f.name+' · ':'')+prompts[f.status],
        f.status==='checked'?'':f.roll?'neutral':'bad')))
      timer=setTimeout(sample,240)
    } catch(e) { if(!stopped) fail(e.message) }
  }
  try{
    const start=await api('/attendance/live/start',q)
    token=start.scan
    enrollment.textContent=start.enrolled?start.enrolled+' enrolled in this class.':
      'Preview only. An administrator must add student portraits before anyone can be matched.'
    if(stopped || !dialog.open){stop();return}
    status.textContent='Allow camera access. Each person should face the camera and follow their own prompt.'
    stream=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:1280},height:{ideal:720},facingMode:'user'},audio:false})
    if(stopped || !dialog.open){stop();return}
    video.srcObject=stream
    await video.play()
    await sample()
  } catch(e){
    if(!stopped) fail(e.name==='Error'?e.message:'Camera unavailable. Check permissions or use manual attendance.')
  }
}

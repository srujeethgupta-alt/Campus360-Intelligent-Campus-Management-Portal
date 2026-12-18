export const $ = selector => document.querySelector(selector)
export const $$ = selector => [...document.querySelectorAll(selector)]
export const {role, uid} = document.body.dataset
export const fields = form => Object.fromEntries(new FormData(form))
export const money = value => value == null ? '—' : '₹' + Number(value).toLocaleString('en-IN')
export const dateLabel = day => new Date(day+'T00:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})
export const view = $('#view')
export let dirty = false
export function changed(value=true) { dirty = value }
export function discard() { return !dirty || confirm('Discard unsaved class changes?') }

export async function api(url, data, method=data===undefined?'GET':'POST') {
  const response = await fetch(url, {method, headers:{'Content-Type':'application/json','X-Portal':'1'}, body:JSON.stringify(data)})
  if (response.status===401 && role) location.replace('/')
  const result = await response.json()
  if (!response.ok) throw Error(result.message || 'Request failed. Please try again.')
  return result
}

let timeout
export function notify(message, fail=false) {
  const n=$('#notice')
  n.hidden=false
  n.classList.toggle('fail',fail)
  n.textContent=message
  clearTimeout(timeout)
  timeout=setTimeout(()=>n.hidden=true,fail?7000:3500)
}

export async function run(action, control, error) {
  if (control?.disabled) return
  if (control) control.disabled=true
  if (error) error.textContent=''
  try { await action() }
  catch (e) {
    if (error) error.textContent=e.message
    else notify(e.message,true)
  } finally { if (control) control.disabled=false }
}

export function el(tag, cls='', ...children) {
  const node=document.createElement(tag)
  if (cls) node.className=cls
  node.append(...children.map(c=>c??'—'))
  return node
}
export function btn(text, action, cls='') {
  const b=el('button',cls,text)
  b.type='button'
  b.onclick=()=>run(action,b)
  return b
}
export const tools=(...nodes)=>el('div','tools',...nodes)
export const line=(...nodes)=>el('div','line',...nodes)
export const title=text=>el('h2','',text)
export const note=text=>el('p','',text)
export const panel=(...items)=>el('section','panel',...items)
export const empty=text=>el('p','empty',text)
export const pill=(text,cls='')=>el('span','pill '+cls,text)
export const metrics=items=>el('div','metrics',...items.map(([k,v])=>el('div','metric',el('small','',k),el('strong','',v))))
export function table(head,rows,message='No records yet.') {
  if(!rows.length) return empty(message)
  const tr=(cells,tag)=>el('tr','',...cells.map((c,i)=>{
    const cell=el(tag,'',c)
    if(tag==='td') cell.dataset.label=head[i]
    else cell.scope='col'
    return cell
  }))
  return el('div','scroll',el('table','',el('thead','',tr(head,'th')),el('tbody','',...rows.map(r=>tr(r,'td')))))
}
export function csv(name, headers, rows) {
  const quote=value=>{
    let s=String(value??'')
    if(/^[\s]*[=+@-]/.test(s)) s="'"+s
    return '"'+s.replaceAll('"','""')+'"'
  }
  const text=[headers,...rows].map(r=>r.map(quote).join(',')).join('\r\n')
  const a=el('a')
  a.href=URL.createObjectURL(new Blob(['\ufeff'+text],{type:'text/csv;charset=utf-8'}))
  a.download=name+'.csv'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}

export function fileImage(file) {
  return new Promise((resolve,reject)=>{
    if (!file || file.size>6*1024*1024) return reject(Error('Select a photo up to 6 MB.'))
    const reader=new FileReader()
    reader.onload=()=>resolve(reader.result)
    reader.onerror=()=>reject(Error('Could not read that image.'))
    reader.readAsDataURL(file)
  })
}

let cameraVersion=0
export async function camera(callback) {
  const dialog=$('#camera'), video=$('#camera video'), snap=$('#snap'), status=$('#camera-note')
  const version=++cameraVersion
  const stop=()=>{
    ++cameraVersion
    video.srcObject?.getTracks().forEach(t=>t.stop())
    video.srcObject=null
  }
  dialog.onclose=()=>{stop();window.removeEventListener('pagehide',stop)}
  window.addEventListener('pagehide',stop,{once:true})
  dialog.showModal()
  status.textContent='Allow camera access to continue.'
  snap.disabled=true
  try {
    const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user'},audio:false})
    if (!dialog.open || version!==cameraVersion) {stream.getTracks().forEach(t=>t.stop());return}
    video.srcObject=stream
    await video.play()
    status.textContent='Look at the camera in even light.'
    snap.textContent='Use photo'
    snap.disabled=false
    snap.onclick=()=>run(async()=>{
      const canvas=el('canvas')
      canvas.width=video.videoWidth
      canvas.height=video.videoHeight
      canvas.getContext('2d').drawImage(video,0,0)
      status.textContent='Processing…'
      if (version!==cameraVersion || !dialog.open) return
      await callback(canvas.toDataURL('image/jpeg',.91))
      dialog.close()
    },snap,status)
  } catch {
    stop()
    status.textContent='Camera unavailable. Check browser permissions or upload a photo instead.'
  }
}

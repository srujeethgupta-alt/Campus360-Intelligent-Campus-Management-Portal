import {$,uid,role,api,run,notify,el,btn,tools,line,title,note,panel,table,metrics,csv,money,view,
  fileImage,changed,dateLabel,pill,empty} from './ui.js'
import {liveCamera} from './live.js'

const scores=['internal1','internal2','external']
const scoreLabels=['Internal 1 / 20','Internal 2 / 20','External / 100']
const percentage=(p,t)=>t?(100*p/t).toFixed(1)+'%':'—'
const rate=text=>pill(text,text==='—'?'neutral':parseFloat(text)<75?'bad':'')
const yearBranch=q=>q.year+' · '+q.branch.toUpperCase()

export async function loadClass(tab,q,active){
  if(tab==='reports') return report(q,active)
  const state=await api('/register?'+new URLSearchParams(q))
  if(!active()) return
  const {rows}=state, attendance=tab==='attendance'
  if(!rows.length) {
    view.replaceChildren(panel(empty('No students in '+yearBranch(q)+'. Choose another year or branch.')))
    return
  }
  const form=el('form','panel'), stats=el('small'), actions=tools()
  const label=yearBranch(q)+' · '+q.subject+(attendance?' · '+dateLabel(q.date):'')
  const controls=new Map(), original=structuredClone(rows)
  const columns=attendance?['Status']:scoreLabels
  const headers=['Roll no.','Name',...columns]
  const values=()=>rows.map(s=>[s.roll_no,s.name,...(attendance?[s.status]:scores.map(k=>s[k]))])
  const exportButton=btn('Export CSV',()=>csv(tab+'-'+q.branch+'-'+q.subject,headers,values()))
  $('#actions').replaceChildren(exportButton)
  function update() {
    changed(JSON.stringify(rows)!==JSON.stringify(original))
    const present=rows.filter(s=>s.status==='Present').length
    const absent=rows.filter(s=>s.status==='Absent').length
    stats.textContent=attendance?present+' present · '+absent+' absent · '+(rows.length-present-absent)+' unmarked':
      rows.filter(s=>scores.every(k=>s[k]!=null)).length+' of '+rows.length+' complete'
  }
  function mark(s,status) {
    s.status=status
    const select=controls.get(s.roll_no)
    select.value=status||''
    select.className=status==='Absent'?'bad':''
  }
  const body=rows.map(s=>{
    if(attendance){
      const field=el('select')
      field.setAttribute('aria-label','Attendance for '+s.name)
      for(const v of ['','Present','Absent']) field.add(new Option(v||'Unmarked',v))
      controls.set(s.roll_no,field)
      mark(s,s.status)
      field.onchange=()=>{mark(s,field.value||null);update()}
      return [s.roll_no,s.name,field]
    }
    return [s.roll_no,s.name,...scores.map((key,i)=>{
      const input=el('input')
      Object.assign(input,{type:'number',min:0,max:i===2?100:20,step:1,value:s[key]??''})
      input.setAttribute('aria-label',s.name+' '+scoreLabels[i])
      input.oninput=()=>{s[key]=input.value===''?null:input.valueAsNumber;update()}
      return input
    })]
  })
  const save=el('button','primary',attendance?'Save attendance':'Save marks')
  const feedback=el('p','error')
  feedback.setAttribute('role','alert')
  const stateNote=note(attendance?'Review entries before saving. Unmarked students stay unchanged.':'Leave pending scores blank. A zero counts as a recorded mark.')
  let busy=false, scanNote
  if(attendance){
    scanNote=note('')
    async function scan(image) {
      if(busy) throw Error('Wait for the current operation to finish.')
      busy=true
      save.disabled=true
      try {
        const result=await api('/faculty/attendance/face',{...q,image,save:false,
          already_matched:rows.filter(s=>s.status==='Present').map(s=>s.roll_no)})
        if(!active()) return
        const names=result.matched.map(s=>s.name+' ('+s.roll+')')
        scanNote.textContent=names.length?'Photo reference only · '+names.join(', ')+
          '. No liveness check. Use live attendance or confirm manually.':
          result.faces_detected?'No new matches. Check the roster or mark manually.':'No faces detected. Try better lighting.'
      } finally {busy=false;save.disabled=false}
    }
    const input=el('input')
    input.type='file'
    input.accept='image/jpeg,image/png,image/webp'
    input.onchange=()=>{
      const file=input.files[0]
      input.value=''
      if(file) run(async()=>scan(await fileImage(file)),null,feedback)
    }
    const bulk=(status,onlyBlank=false)=>{rows.forEach(s=>{if(!onlyBlank||!s.status) mark(s,status)});update()}
    actions.append(btn('All present',()=>bulk('Present')),btn('All absent',()=>bulk('Absent')),
      btn('Unmarked → absent',()=>bulk('Absent',true)))
    function live(){
      if(busy || !active()) return
      const accepted=[], review=[]
      scanNote.textContent=''
      return liveCamera(q,rows,s=>{
        if(!active()) return
        const row=rows.find(r=>r.roll_no===s.roll)
        if(!row) return
        if(row.status==='Absent') review.push(row.name)
        else if(!row.status){mark(row,'Present');accepted.push(row.name);update()}
        scanNote.textContent=(accepted.length?'Live matches added for review · '+accepted.join(', ')+'. ':'')+
          (review.length?'Already marked absent · check manually for '+review.join(', '):'')
      })
    }
    form.append(line(title('Class register'),tools(btn('Live attendance',live,'primary'),el('label','file','Check photo',input))),stateNote,scanNote)
  } else form.append(line(title('Gradebook')),stateNote)
  form.append(line(el('b','',label),actions),table(headers,body),feedback,line(stats,tools(btn('Reset changes',()=>{
    if(scanNote) scanNote.textContent=''
    rows.forEach((s,i)=>{
      Object.assign(s,original[i])
      if(attendance) mark(s,s.status)
    })
    if(!attendance) form.querySelectorAll('td input').forEach((input,i)=>input.value=rows[Math.floor(i/3)][scores[i%3]]??'')
    feedback.textContent=''
    update()
  }),save)))
  form.onsubmit=e=>{
    e.preventDefault()
    run(async()=>{
      const records=rows.filter((s,i)=>JSON.stringify(s)!==JSON.stringify(original[i]))
      if(!records.length) throw Error('No changes to save.')
      if(attendance && records.some(s=>!s.status)) throw Error('Choose Present or Absent for previously saved entries.')
      if(attendance && rows.some(s=>!s.status) && !confirm('Save this partial register? Unmarked students will have no entry.')) return
      if(!attendance && rows.some((s,i)=>scores.some(k=>s[k]==null && original[i][k]!=null)) && !confirm('Clear the previously recorded marks left blank?')) return
      const sent=structuredClone(rows)
      busy=true
      try{
        const result=await api(attendance?'/attendance/manual':'/marks/section',{...q,version:state.version,records})
        if(!active()) return
        state.version=result.version
        original.splice(0,original.length,...sent)
        if(scanNote) scanNote.textContent=''
        update()
        notify('Saved '+result.count+' student record'+(result.count===1?'':'s')+'.')
      }finally{busy=false}
    },save,feedback)
  }
  update()
  view.replaceChildren(form)
}

async function report(q,active){
  const rows=await api('/attendance/section/'+encodeURIComponent(q.year)+'/'+q.branch)
  if(!active()) return
  if(!rows.length){view.replaceChildren(panel(empty('No students in '+yearBranch(q)+'.')));return}
  const subjects=[...new Set(rows.flatMap(s=>Object.keys(s.subjects)))]
  const headers=['Roll no.','Name',...subjects]
  const values=rows.map(s=>[s.roll,s.name,...subjects.map(k=>s.subjects[k]||'—')])
  const risk=values.filter(r=>r.slice(2).some(v=>parseFloat(v)<75))
  const toggle=el('input')
  toggle.type='checkbox'
  const block=panel()
  function render(){
    const visible=toggle.checked?risk:values
    block.replaceChildren(line(title(yearBranch(q)),tools(el('label','check',toggle,' Below 75% in any subject'),
      btn('Export CSV',()=>csv('attendance-'+q.branch,headers,visible)))),
      note('Select a student to view their profile, attendance history and marks.'),
      table(headers,visible.map(([roll,name,...rates])=>[roll,btn(name,()=>details(roll),'link'),...rates.map(rate)]),'No students below target.'))
  }
  toggle.onchange=render
  render()
  view.replaceChildren(metrics([['Students',rows.length],['Below target',risk.length],['Attendance target','75%']]),block)
}

function profile(student){
  const s=student
  const facts=[['Department',s.department],['Email',s.email],['Phone',s.phone]]
  if(s.roll_no) facts.push(['Branch',s.branch.toUpperCase()],['Year',s.year],['CGPA',s.cgpa],['Fee balance',money(s.fee_balance)])
  const avatar=el('div','avatar',s.name.split(/\s+/).map(k=>k[0]).join('').slice(0,2))
  if(s.has_photo){
    const img=el('img','avatar')
    img.alt=''
    img.src='/student/photo/'+encodeURIComponent(s.roll_no)
    img.onload=()=>avatar.replaceChildren(img)
  }
  const result=panel(tools(avatar,el('div','',title(s.name),note(s.roll_no||s.faculty_id))),
    el('div','grid',...facts.map(([label,value])=>el('div','',el('small','',label),el('b','',value===''?'—':value)))))
  result.classList.add('profile')
  return result
}

function attendancePanel(rows){
  const total=rows.reduce((a,s)=>a+s.total,0), present=rows.reduce((a,s)=>a+s.present,0)
  return panel(line(title('Attendance by subject'),rate(percentage(present,total))),
    note('The target is 75%. The last column shows consecutive classes needed to reach it.'),
    table(['Subject','Present','Classes','Attendance','Classes needed'],rows.map(s=>{
      const bar=el('progress')
      bar.max=s.total||1
      bar.value=s.present
      bar.setAttribute('aria-label',s.subject+' attendance')
      return [s.subject,s.present,s.total,tools(bar,rate(s.percentage)),s.total?(s.needed||'On target'):'—']
    })))
}
function historyPanel(rows){
  const select=el('select'), area=el('div')
  select.setAttribute('aria-label','Filter history by subject')
  select.add(new Option('All subjects',''))
  for(const subject of new Set(rows.map(s=>s.subject))) select.add(new Option(subject,subject))
  const headers=['Date','Subject','Status']
  const visible=()=>rows.filter(s=>!select.value||s.subject===select.value)
  select.onchange=()=>area.replaceChildren(table(headers,visible().map(s=>[dateLabel(s.date),s.subject,pill(s.status,s.status==='Absent'?'bad':'')])))
  select.onchange()
  return panel(line(title('Class history'),tools(select,btn('Export CSV',()=>csv('history',headers,visible().map(s=>[s.date,s.subject,s.status]))))),area)
}
function marksPanel(rows){
  const headers=['Subject',...scoreLabels,'Total / 140','Percentage']
  const values=rows.map(s=>{
    const complete=scores.every(k=>s[k]!=null)
    const total=complete?scores.reduce((a,k)=>a+s[k],0):null
    return [s.subject,...scores.map(k=>s[k]??'Pending'),total??'Pending',complete?percentage(total,140):'—']
  })
  return panel(line(title('Subject marks'),btn('Export CSV',()=>csv('marks',headers,values))),
    table(headers,values,'No marks have been posted yet.'))
}

async function details(roll) {
  const [s,summary,history,marks]=await Promise.all(['/student/data/','/attendance/student/','/attendance/history/','/marks/'].map(p=>api(p+encodeURIComponent(roll))))
  $('#record').replaceChildren(profile(s),attendancePanel(summary),historyPanel(history),marksPanel(marks))
  $('#details').showModal()
}
export async function studentView(tab,active){
  const id=encodeURIComponent(uid)
  const get=path=>api(path+id)
  let panels
  if(tab==='profile') panels=[profile(await get('/'+role+'/data/'))]
  if(tab==='marks') panels=[marksPanel(await get('/marks/'))]
  if(tab==='attendance'){
    const [summary,history]=await Promise.all([get('/attendance/student/'),get('/attendance/history/')])
    panels=[attendancePanel(summary),historyPanel(history)]
  }
  if(tab==='overview'){
    const [s,summary,marks]=await Promise.all([get('/student/data/'),get('/attendance/student/'),get('/marks/')])
    const total=summary.reduce((a,r)=>a+r.total,0), present=summary.reduce((a,r)=>a+r.present,0)
    panels=[metrics([['Overall attendance',percentage(present,total)],['CGPA',s.cgpa],['Fee balance',money(s.fee_balance)],['Subjects with marks',marks.length]]),
      attendancePanel(summary),marksPanel(marks)]
  }
  if(active()){
    view.replaceChildren(...panels)
    $('#actions').replaceChildren(btn('Print',()=>window.print()))
  }
}

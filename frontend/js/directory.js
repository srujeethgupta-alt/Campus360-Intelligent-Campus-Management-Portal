import {$, api, fields, run, notify, el, btn, tools, line, title, panel, table, metrics, csv, money, view, camera, fileImage} from './ui.js'

let photo, editing, kind, refresh, upload
function preview(src) {
  $('#portrait').hidden=$('#remove-photo').hidden=!src
  if(src) $('#portrait').src=src
  else $('#portrait').removeAttribute('src')
}
function selectPhoto(value) {
  photo=value
  upload=null
  preview(value)
}
export function setupEditor(){
  const form=$('#account'), dialog=$('#editor'), error=form.querySelector('.error')
  $('#photo-file').onchange=e=>{
    const file=e.target.files[0]
    if(!file) return
    const pending=upload=fileImage(file)
    run(async()=>{
      const src=await pending
      if(upload===pending) selectPhoto(src)
    },null,error)
  }
  $('#capture').onclick=()=>camera(selectPhoto)
  $('#remove-photo').onclick=()=>{selectPhoto('');$('#photo-file').value=''}
  form.onsubmit=e=>{
    e.preventDefault()
    run(async()=>{
      const d=fields(form), student=kind==='students'
      d[student?'roll_no':'faculty_id']=d.uid.trim()
      delete d.uid
      if(student){
        for(const k of ['cgpa','fee_balance']) d[k]=d[k]===''?null:Number(d[k])
        if(upload) photo=await upload
        if(photo!==undefined) d.photo=photo
      }
      await api('/admin/'+kind+(editing?'/'+encodeURIComponent(editing):''),d,editing?'PUT':'POST')
      dialog.close()
      notify(editing?'Account updated.':'Account created.')
      await refresh()
    },e.submitter,error)
  }
}

function edit(collection, row={}) {
  const student=collection==='students', form=$('#account')
  kind=collection
  editing=student?row.roll_no:row.faculty_id
  form.reset()
  form.querySelector('.error').textContent=''
  $('#student-fields').hidden=$('#student-fields').disabled=!student
  $('#edit-title').textContent=(editing?'Edit ':'Add ')+(student?'student':'faculty member')
  $('#key-label').textContent=student?'Roll number':'Faculty ID'
  form.elements.uid.readOnly=!!editing
  form.elements.uid.value=editing||''
  form.elements.password.required=!editing
  form.elements.password.placeholder=editing?'Leave blank to keep':'At least 8 characters'
  for(const k of ['name','department','email','phone','branch','year','cgpa','fee_balance']){
    if(row[k]!=null) form.elements[k].value=row[k]
  }
  photo=undefined
  upload=null
  preview(student && row.has_photo?'/student/photo/'+encodeURIComponent(editing):'')
  $('#editor').showModal()
}

export async function directory(collection,active) {
  const student=collection==='students', key=student?'roll_no':'faculty_id', search=$('#search')
  const path='/admin/'+collection
  const headers=student?['Roll no.','Name','Class','CGPA','Fee balance','Email','Phone']:['Faculty ID','Name','Department','Email','Phone']
  search.reset()
  const people=await api(path)
  if(!active()) return
  let exportRows
  refresh=()=>directory(collection,active)
  $('#actions').replaceChildren(btn('Export CSV',()=>csv(collection,headers,exportRows)),
    btn(student?'+ Add student':'+ Add faculty',()=>edit(collection),'primary'))
  async function remove(row) {
    const warning=student?' This also permanently removes their marks, attendance and photo.':''
    if(!confirm('Delete '+row.name+' ('+row[key]+')?'+warning)) return
    await api(path+'/'+encodeURIComponent(row[key]),{},'DELETE')
    notify('Account removed.')
    if(active()) await refresh()
  }
  function draw(){
    if(!active()) return
    const q=fields(search)
    const rows=people.filter(s=>(!student||(!q.year||q.year===s.year)&&(!q.branch||q.branch===s.branch)) &&
      [s.name,s[key],s.department,s.email].join(' ').toLowerCase().includes(q.term.toLowerCase().trim()))
    exportRows=rows.map(s=>[s[key],s.name,...(student?[s.branch.toUpperCase()+' · '+s.year,s.cgpa,s.fee_balance]:[s.department]),s.email,s.phone])
    const rendered=rows.map((s,i)=>{
      const cells=exportRows[i].map(v=>v===''?'—':v)
      if(student) cells[4]=money(s.fee_balance)
      return [...cells,tools(btn('Edit',async()=>{
        const doc=await api(path+'/'+encodeURIComponent(s[key]))
        if(active()) edit(collection,doc)
      }),btn('Delete',()=>remove(s),'danger'))]
    })
    view.replaceChildren(metrics([['Showing',rows.length+' / '+people.length],
      [student?'Branches':'Departments',new Set(rows.map(s=>student?s.branch:s.department).filter(Boolean)).size],
      ...(student?[['Outstanding fees',money(rows.reduce((a,s)=>a+(s.fee_balance||0),0))]]:[])]),
      panel(line(title(student?'Student directory':'Faculty directory')),
      table([...headers,'Actions'],rendered,people.length?'No accounts match these filters.':'Add an account to get started.')))
  }
  search.oninput=draw
  search.onreset=()=>setTimeout(draw)
  search.onsubmit=e=>e.preventDefault()
  draw()
}

export async function activity(active){
  const rows=await api('/admin/activity')
  if(active()) view.replaceChildren(panel(line(title('Recent changes'),el('small','','Latest 100 events')),
    table(['When','Account','Action','Details'],rows.map(r=>[new Date(r.time).toLocaleString('en-IN'),r.actor,r.action,r.detail]))))
}

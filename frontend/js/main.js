import {$,$$,role,fields,api,run,notify,changed,discard,dirty,view,panel,empty,btn} from './ui.js'
import {directory,activity,setupEditor} from './directory.js'
import {loadClass,studentView} from './records.js'
import {assistant} from './assistant.js'

function login() {
  const form=$('#login'), setup=form.dataset.setup==='1', demo=$('#demo')
  let selected=setup?'admin':'student'
  for(const b of $$('.roles button')) b.onclick=()=>{
    selected=b.dataset.role
    for(const other of $$('.roles button')) other.setAttribute('aria-pressed',other===b)
    const label={admin:'Username',faculty:'Faculty ID',student:'Roll number'}[selected]
    $('#id-label').textContent=label
    form.elements.id.placeholder='Enter your '+label.toLowerCase()
    form.elements.branch.disabled=$('#branch-label').hidden=selected!=='student'
    $('.error').textContent=''
    if(demo) demo.textContent='Explore as '+selected
  }
  $('#reveal').onclick=()=>{
    const input=form.elements.password
    input.type=input.type==='password'?'text':'password'
    $('#reveal').textContent=input.type==='password'?'Show':'Hide'
  }
  function submit(shortcut) {
    run(async()=>{
      const data=await api(setup?'/setup':'/login',{...fields(form),role:selected,demo:shortcut})
      location.replace('/'+data.role)
    },shortcut?demo:$('[type=submit]'),$('.error'))
  }
  form.onsubmit=e=>{e.preventDefault();submit(false)}
  if(demo) demo.onclick=()=>submit(true)
}

function dashboard() {
  $$('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close())
  $('#security').onclick=()=>{ $('#password-form').reset(); $('#security-dialog .error').textContent=''; $('#security-dialog').showModal() }
  $('#password-form').onsubmit=e=>{
    e.preventDefault()
    const form=e.currentTarget
    run(async()=>{
      await api('/password',fields(form))
      $('#security-dialog').close()
      notify('Password updated.')
    },e.submitter,form.querySelector('.error'))
  }
  $('#logout').onclick=()=>run(async()=>{
    if (!discard()) return
    await api('/logout',{})
    changed(false)
    location.replace('/')
  },$('#logout'))
  window.onbeforeunload=e=>{if(dirty){e.preventDefault();e.returnValue=true}}
  window.addEventListener('pageshow',e=>{if(e.persisted) location.reload()})
  const filters=$('#filters'), search=$('#search')
  if(search) setupEditor()
  let tab, generation=0, last={}
  async function show(button, force=false) {
    if (!force && !discard()) return
    changed(false)
    const current=++generation, active=()=>current===generation
    tab=button.dataset.tab
    const list=['students','faculty'].includes(tab)
    const isClass=role!=='student' && ['attendance','marks','reports'].includes(tab)
    $$('nav button').forEach(b=>{
      b.classList.toggle('active',b===button)
      if (b===button) b.setAttribute('aria-current','page')
      else b.removeAttribute('aria-current')
    })
    $('#page-title').textContent=button.textContent
    $('#actions').replaceChildren()
    if(search) {
      search.hidden=!list
      for(const field of ['year','branch']) search.elements[field].parentElement.hidden=tab==='faculty'
    }
    if(filters) {
      filters.hidden=!isClass && tab!=='assistant'
      $('#date-field').hidden=filters.elements.date.disabled=tab!=='attendance'
      $('#subject-field').hidden=filters.elements.subject.disabled=['reports','assistant'].includes(tab)
      filters.querySelector('button').hidden=tab==='assistant'
      last=fields(filters)
    }
    view.replaceChildren(panel(empty('Loading…')))
    try {
      if(tab==='assistant') assistant(last,active)
      else if(list) await directory(tab,active)
      else if(tab==='activity') await activity(active)
      else if(isClass) await loadClass(tab,last,active)
      else await studentView(tab,active)
    } catch(e) {
      if(active()) view.replaceChildren(panel(empty(e.message),btn('Try again',()=>show(button))))
    }
  }
  if(filters) {
    filters.onsubmit=e=>{e.preventDefault(); show($('nav .active'))}
    filters.onchange=()=>{
      if(!discard()){
        for(const [key,value] of Object.entries(last)) filters.elements[key].value=value
        return
      }
      show($('nav .active'),true)
    }
  }
  $$('nav button').forEach(b=>b.onclick=()=>show(b))
  show($('nav button'))
}
if(role) dashboard()
else login()

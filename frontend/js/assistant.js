import {$, api, role, view, el, btn, note, panel, line, title, pill} from './ui.js'

const studentQuestions=[
  'How many classes can I miss?',
  'What if I attend 3 more ML classes?',
  'Show my attendance for the last 30 days',
  'What external mark do I need for 85% in ML?',
  'Compare my subject marks',
  'Make a 7-day study plan',
  'What is my CGPA?'
]
const staffQuestions=[
  'Who is below 75% attendance?',
  'Show class attendance this month',
  'What are the average marks?',
  'Who has pending marks in ML?',
  'Make a 5-day revision plan',
  'How many students are enrolled?'
]

export function assistant(filters,active){
  const student=role==='student'
  let context={}, pending=false
  $('#page-title').textContent='Academic assistant'
  const transcript=el('div','conversation')
  transcript.setAttribute('role','log')
  transcript.setAttribute('aria-label','Conversation')
  const question=el('input')
  Object.assign(question,{type:'text',required:true,maxLength:400,autocomplete:'off',
    placeholder:student?'Ask a question…':'Ask about this section…'})
  question.setAttribute('aria-label','Academic question')
  const send=el('button','primary','Ask →')
  const composer=el('form','composer',question,send)
  const clear=btn('Clear chat',()=>{context={};transcript.replaceChildren();welcome();question.focus()})
  $('#actions').replaceChildren(clear)
  function bubble(text,own=false,source=''){
    const message=el('div',own?'speech own':'speech',el('div','',text))
    if(source) message.append(el('small','',source))
    transcript.append(message)
    transcript.scrollTop=transcript.scrollHeight
    return message
  }
  function welcome(){
    bubble(student?'What would you like to check? I can calculate a target, compare your marks or build a revision plan from your results.':
      'Ask about attendance, missing scores or revision priorities for '+filters.year+' '+filters.branch.toUpperCase()+'. Choose a different class above to start a new chat.')
  }
  async function ask(text){
    if(!text || pending || !active()) return
    pending=true
    send.disabled=clear.disabled=true
    question.value=''
    bubble(text,true)
    const waiting=bubble('Checking your records…')
    try{
      const data=await api('/assistant',{...filters,question:text,context})
      if(!active()) return
      context=data.context
      waiting.remove()
      bubble(data.answer,false,data.source)
    }catch(e){
      waiting.remove()
      bubble(e.message)
      if(!question.value) question.value=text
    }finally{
      pending=false
      send.disabled=clear.disabled=false
      if(active() && innerWidth>720) question.focus({preventScroll:true})
    }
  }
  composer.onsubmit=e=>{e.preventDefault();ask(question.value.trim())}
  const prompts=el('div','suggestions',...(student?studentQuestions:staffQuestions).map(q=>btn(q,()=>ask(q))))
  const chat=panel(line(title(student?'My academics':'Class insights'),pill('Local AI')),transcript,composer,
    el('small','','Answers use saved portal records. This chat clears when you leave the tab.'))
  const ideas=panel(title('Try a question'),prompts,note('Ask about one subject by adding CD, ML, FCA or CN. Follow up with “What about CN?”'))
  view.replaceChildren(el('div','assistant-grid',chat,ideas))
  welcome()
}

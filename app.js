const $=id=>document.getElementById(id), esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const icon=name=>'<i data-lucide="'+name+'"></i>', icons=()=>lucide.createIcons({attrs:{'stroke-width':1.8}})
let pipeline=localStorage.pipeline||'context-first'
let d,merged=false,only=false,focus=0,changes=[],groups=[],model='',models=[],walk=false,request=0,loadId=0
const main=document.querySelector('main')
function error(e){$('notice').textContent=e.message;$('notice').hidden=false;setTimeout(()=>$('notice').hidden=true,6000)}
async function api(path,params={},body){
 const res=await fetch('/'+path+'?'+new URLSearchParams(params),body?{method:'POST',body}:{})
 const data=await res.json()
 if(!res.ok)throw Error(data.error)
 return data
}
const params=()=>({project:d.project,ids:d.ids.join(',')})
function options(list,index){return list.map((s,i)=>'<option '+(index===i?'selected':'')+' value="'+i+'">'+esc(s)+'</option>').join('')}
async function load(args={}){
 const id=++loadId
 try{
 const data=await api('data',args)
 if(id!==loadId)return
 d=data
 history.replaceState(null,'','/review?'+new URLSearchParams(params()))
 sessionStorage.review=location.pathname+location.search
 $('versions').innerHTML=icon('list-checks')+d.ids.length+' versions'
 $('project').innerHTML=options(d.projects,d.projects.indexOf(d.project))+'<option value="new">+ New project</option>'
 for(let [k,i] of [['base',d.ids[0]],['target',d.ids.at(-1)]])$(k).innerHTML=options(d.catalog.map(v=>v.name),i)
 $('find').value=''
 focus=d.rows.findIndex(r=>r.s.startsWith('4 Compliance')&&r.k==='edit')
 if(focus<0)focus=Math.max(0,d.rows.findIndex(r=>['edit','add','del'].includes(r.k)))
 rebuild()
 }catch(e){
 if(e.message.includes('distinct revisions')||e.message.includes('Create a project'))location.href='/?project='+encodeURIComponent(args.project||'')
 else error(e)
 }
}
function changed(r){return new Set(r.v.map(l=>l?.t)).size>1}
function rebuild(){
 walk=false;request++;$('send').disabled=false
 changes=[];groups=[]
 d.rows.forEach((r,i)=>{
 if(changed(r)){
 changes.push(i)
 if(groups.at(-1)?.at(-1)===i-1&&d.rows[i-1].s===r.s)groups.at(-1).push(i)
 else groups.push([i])
 }})
 $('merged').classList.toggle('active',merged);$('split').classList.toggle('active',!merged)
 $('filter').classList.toggle('active',only)
 document.querySelector('.pair').hidden=merged||d.ids.length>2
 renderPaper();outline();jump(focus);summary();icons()
}
function source(j,p=1){return '/source?'+new URLSearchParams({project:d.project,i:d.ids[j]})+'#page='+p}
function outline(){
 const sections=new Map()
 d.rows.forEach((r,i)=>{

 if(!sections.has(r.s))sections.set(r.s,{i,count:0})
 if(changed(r))sections.get(r.s).count++
 })
 $('sections').innerHTML=[...sections].map(([s,{i,count}])=>{
 const num=s.match(/^\d+(?:\.\d+)* /)?.[0]||''
 return '<button data-section="'+i+'" title="'+esc(s)+'"><span>'+esc(num||'•')+'</span><div>'+esc(s.slice(num.length))+'</div>'+(count?'<small>'+count+'</small>':'')+'</button>'
 }).join('')
 filterSections()
 const count=k=>changes.filter(i=>d.rows[i].k===k || k==='other'&&d.rows[i].k==='same').length
 $('stats').innerHTML='<b>'+changes.length+' changed rows</b><div class="bar">'+['add','edit','del','other'].map(k=>'<div class="'+k+'" style="flex:'+count(k)+'"></div>').join('')+'</div><div class="legend">'+(merged||d.docs.length>2?d.docs.length+' versions compared':['Added','Modified','Removed'].map((s,i)=>'<span><b>'+count(['add','edit','del'][i])+'</b>'+s+'</span>').join(''))+'</div>'
}
function filterSections(){
 for(const el of $('sections').children)el.hidden=!el.title.toLowerCase().includes($('find').value.toLowerCase())
}
function highlight(x,y){
 const a=x.split(' '),b=y.split(' ')
 if(a.length*b.length>30000)return esc(x)
 const m=Array.from({length:a.length+1},()=>new Uint16Array(b.length+1))
 for(let i=a.length-1;i>=0;i--)for(let j=b.length-1;j>=0;j--)
 m[i][j]=a[i]===b[j]?1+m[i+1][j+1]:Math.max(m[i+1][j],m[i][j+1])
 let i=0,j=0,out=[]
 while(i<a.length){
 if(a[i]===b[j]){out.push(esc(a[i++]));j++}
 else if(j<b.length&&m[i][j+1]>m[i+1][j])j++
 else out.push('<mark>'+esc(a[i++])+'</mark>')
 }
 return out.join(' ').replaceAll('</mark> <mark>',' ')
}
function renderPaper(){
 const title=(j,label)=>'<a target="_blank" rel="noopener" title="'+esc(d.docs[j].file)+'" href="'+source(j)+'">'+icon('file-text')+esc(d.docs[j].name)+'<small>'+label+'</small>'+icon('arrow-up-right')+'</a>'
 const multi=!merged&&d.docs.length>2
 document.querySelector('article').classList.toggle('multi',multi)
 document.querySelector('article').style.setProperty('--cols',d.docs.length)
 $('titles').innerHTML=multi?d.docs.map((_,j)=>title(j,j?'':'Original')).join(''):!d.docs.length?'':merged?d.docs.map((_,i)=>title(i,'')).join(''):title(d.a,'Original')+title(d.b,'Revised')
 $('paper').innerHTML=d.rows.map((r,i)=>{
 if(only&&!changed(r))return ''
 function cell(j,k,html,tag=''){
 const l=r.v[j]
 return l?'<div class="cell '+k+'"><a href="'+source(j,l.p)+'" target="_blank" rel="noopener" title="Open page '+l.p+'">'+l.n+'</a><em>'+(k==='del'?'−':k==='add'?'+':'')+'</em><div>'+html+'</div>'+tag+'</div>':'<div class="empty"></div>'
 }
 let content=''
 if(merged){
 const variants=new Map()
 r.v.forEach((l,j)=>{if(l)variants.set(l.t,[...variants.get(l.t)||[],j])})
 content=[...variants].map(([t,js])=>{
 const last=js.at(-1),gone=last!==d.docs.length-1
 return cell(last,!changed(r)?'':gone?'del':'add',gone?'<s>'+esc(t)+'</s>':esc(t),'<small>'+js.map(j=>esc(d.docs[j].name)).join(' · ')+'</small>')
 }).join('')
 }else{
 if(multi){
 content=r.v.map((x,j)=>{
 const y=j?r.v[0]:r.v.find((v,k)=>k&&v?.t!==x?.t)
 const different=j?x?.t!==y?.t:changed(r)
 return cell(j,different?(j?'add':'del'):'',x&&y&&different?highlight(x.t,y.t):esc(x?.t||''))
 }).join('')
 }else content=[d.a,d.b].map((j,n)=>{
 const x=r.v[j],y=r.v[n?d.a:d.b]
 return cell(j,changed(r)?n?'add':'del':'',x&&y&&changed(r)?highlight(x.t,y.t):esc(x?.t||''))
 }).join('')
 }
 return '<div class="row '+(merged?'unified ':'')+(changed(r)?'diff ':'')+(r.v.some(l=>l?.t===r.s)?'heading':'')+'" id="r'+i+'" data-row="'+i+'">'+content+'</div>'
 }).join('')||'<p class="blank">'+(d.docs.length?'No differences found.':'Import documents to compare.')+'</p>'
 setupColumns()
}
function jump(i,scroll=true){
 if(!$('r'+i))i=changes.find(v=>v>=i)??changes[0]??0
 focus=i
 document.querySelector('.row.selected')?.classList.remove('selected')
 const row=$('r'+i)
 row?.classList.add('selected')
 if(scroll&&row)$('paper').scrollTop=row.previousElementSibling?.offsetTop??0
 for(const btn of $('sections').children)btn.classList.toggle('active',btn.title===d.rows[i]?.s)
 const idx=changes.indexOf(i)
 $('pager').innerHTML='<span>'+esc(d.rows[i]?.s||'')+'</span><div class="grow"></div><small>'+(idx<0?changes.length+' changes':(idx+1)+' of '+changes.length+' changes')+'</small><button title="Previous change (K)" data-dir="-1">'+icon('chevron-up')+'</button><button title="Next change (J)" data-dir="1">'+icon('chevron-down')+'</button>'
 if(walk&&!$('results').querySelector('.answer'))step()
 icons()
}
function move(dir){
 const list=walk?groups.map(g=>g[0]):changes
 if(list.length)jump(dir>0?list.find(i=>i>focus)??list[0]:list.findLast(i=>i<focus)??list.at(-1))
}
function ref(i){
 const r=d.rows[i],l=r.v[d.b]||r.v[d.a]||r.v.find(Boolean),label=esc(d.docs[r.v.indexOf(l)].name)
 return '<button class="ref" data-jump="'+i+'"><b>'+label+' L'+l.n+'</b><span>'+esc(l.t)+'</span>'+icon('chevron-right')+'</button>'
}
function summary(){
 walk=false
 const counts=new Map()
 for(const i of changes){
 const s=d.rows[i].s
 if(!counts.has(s))counts.set(s,{i,s,n:0})
 counts.get(s).n++
 }
 const top=[...counts.values()].sort((a,b)=>b.n-a.n).slice(0,3)
 $('results').innerHTML='<h3>Change overview</h3><p>'+(changes.length?'<strong>'+changes.length+' lines</strong> changed across <strong>'+counts.size+' sections</strong>. The largest changes are in the following sections.':'No line changes. Select or import another revision.')+'</p>'+top.map(t=>'<button class="topic" data-jump="'+t.i+'"><span>'+esc(t.s)+'</span><b>'+t.n+'</b>'+icon('chevron-right')+'</button>').join('')+(changes.length?'<button class="primary wide" data-action="walk">'+icon('play')+'Start walkthrough</button><div class="rule"></div><h3>Ask Azure Foundry</h3><button class="prompt" data-action="summary">'+icon('align-left')+'Summarize changes</button><button class="prompt" data-action="line">'+icon('scan-line')+'Explain selected line</button>':'')
 icons()
}
function step(){
 const n=groups.findIndex(g=>g.includes(focus)),g=groups[n]
 if(!g)return summary()
 const r=d.rows[g[0]]
 $('results').innerHTML='<button data-action="home">'+icon('arrow-left')+'Overview</button><h3>Step '+(n+1)+' of '+groups.length+'</h3><progress value="'+(n+1)+'" max="'+groups.length+'"></progress><h3>'+esc(r.s)+'</h3><p>'+g.length+' changed line'+(g.length>1?'s':'')+'</p>'+g.map(ref).join('')+'<div class="step"><button data-dir="-1">Previous</button><button class="primary" '+(n===groups.length-1?'data-action="home">Finish':'data-dir="1">Next change')+'</button></div><button class="prompt" data-action="line">'+icon('sparkles')+'Explain selected line</button>'
}
async function ask(question){
 if(!d.rows.length)return
 const id=++request
 $('send').disabled=true
 $('results').innerHTML='<p>Reviewing evidence with '+esc(model)+'…</p>'
 try{
 const data=await api('ask',params(),JSON.stringify({question,model,merged,focus,pipeline}))
 if(id!==request)return
 $('results').innerHTML='<button data-action="back">'+icon('arrow-left')+(walk?'Walkthrough':'Overview')+'</button><h3>'+esc(question||'Change summary')+'</h3><p class="answer">'+esc(data.message).replace(/\[(\d+)\]/g,(m,n)=>data.refs.includes(+n)?'<button class="cite" data-jump="'+n+'">'+m+'</button>':m)+'</p><h3>Source lines</h3>'+data.refs.map(ref).join('')+'<details><summary>'+data.trace.length+' tool calls</summary>'+data.trace.map(t=>'<details><summary>'+esc(t.name)+'</summary><pre>'+esc(JSON.stringify(t,null,2))+'</pre></details>').join('')+'</details>'
 icons()
 }catch(e){if(id===request){summary();error(e)}}
 finally{if(id===request)$('send').disabled=false}
}
function dialog(title,html){
 $('modal').innerHTML='<div class="assist">'+title+'<div class="grow"></div><button id="cancel">'+icon('x')+'</button></div>'+html
 $('cancel').onclick=()=>$('modal').close()
 $('modal').showModal();icons()
}
function settings(){
 dialog('Azure AI Foundry','<p>Choose a deployment for summaries and questions. Each request sends your question and retrieved excerpts to Azure and may incur charges. Browsing and walkthroughs stay local.</p><select id="deployment">'+options(models,models.indexOf(model))+'</select><p>Tool strategy</p><select id="strategy">'+options(['dynamic','context-first'],pipeline==='dynamic'?0:1)+'</select><button class="primary wide" id="save">Apply</button>')
 $('save').onclick=()=>{model=models[$('deployment').value];localStorage.model=model;pipeline=localStorage.pipeline=['dynamic','context-first'][$('strategy').value];showModel();$('modal').close()}
}
function showModel(){$('mode').innerHTML=icon('cloud')+esc(model)+icon('chevron-down');icons()}
function upload(newProject=false){
 dialog('Import revisions','<form id="uploader"><p>Project name</p><input id="name" required maxlength="100" value="'+(newProject?'':esc(d?.project||''))+'"><p>Choose PDF, Markdown or text files. Use a new project name to create a workspace. Identical files appear once.</p><input type="file" id="files" multiple required accept=".pdf,.md,.txt"><button class="primary wide">Import files</button></form>')
 $('uploader').onsubmit=async e=>{
 e.preventDefault()
 const project=$('name').value.trim()
 try{
 for(const file of $('files').files)await api('upload',{project,name:file.name},file)
 $('modal').close();only=false;location.href='/?project='+encodeURIComponent(project)
 }catch(e){$('modal').close();error(e)}
 }
}
$('project').onchange=e=>{
 if(e.target.value==='new'){location.href='/?new=1'}
 else load({project:d.projects[e.target.value]})
}
$('base').onchange=$('target').onchange=()=>{
 let a=+$('base').value,b=+$('target').value
 if(a===b){a=d.ids[1];b=d.ids[0]}
 load({project:d.project,ids:[a,b].join(',')})
}
$('swap').onclick=()=>load({project:d.project,ids:[...d.ids].reverse().join(',')})
$('filter').onclick=()=>{only=!only;rebuild()}
$('split').onclick=()=>{merged=false;rebuild()}
$('merged').onclick=()=>{merged=true;rebuild()}
$('outline').onclick=()=>main.classList.toggle('noNav')
$('close').onclick=$('panel').onclick=()=>main.classList.toggle('noSide')
$('settings').onclick=$('mode').onclick=settings
$('import').onclick=()=>upload()
$('find').oninput=filterSections
$('ask').onsubmit=e=>{e.preventDefault();const q=$('question').value.trim();if(q){ask(q);$('question').value=''}}
$('question').placeholder='Ask about these changes…'
$('question').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();if(!$('send').disabled)$('ask').requestSubmit()}}
document.addEventListener('click',e=>{
 if(e.target.closest('a'))return
 const el=e.target.closest('button,.row')
 if(!el)return
 const {jump:j,section,row,dir,action}=el.dataset
 if(j!=null)jump(+j)
 if(section!=null){
 if(only&&!d.rows.some(r=>r.s===el.title&&changed(r))){only=false;rebuild()}
 jump(+section)
 }
 if(row!=null)jump(+row,false)
 if(dir)move(+dir)
 if(action==='walk'){walk=true;jump(groups[0][0])}
 if(action==='home')summary()
 if(action==='back'){if(walk){step();icons()}else summary()}
 if(action==='summary')ask('')
 if(action==='line')ask('Explain selected line')
})
document.onkeydown=e=>{
 if(e.target.closest('input,textarea,select,dialog')||e.ctrlKey||e.metaKey)return
 if(['j','k'].includes(e.key))move(e.key==='j'?1:-1)
}
let timer
function hide(){clearTimeout(timer);$('tip').hidden=true}
$('paper').onmouseleave=$('paper').onscroll=hide
$('paper').onmousemove=e=>{
 hide()
 const el=e.target.closest('.diff')
 if(!el||e.target.closest('a'))return
 timer=setTimeout(()=>{
 const tip=$('tip'),r=d.rows[el.dataset.row]
 tip.innerHTML=r.v.map((v,j)=>'<div><b>'+esc(d.docs[j].name)+(v?' · p. '+v.p+' · L'+v.n:'')+'</b>'+esc(v?.t||'Absent')+'</div>').join('')
 tip.hidden=false
 tip.style.left=Math.max(8,Math.min(innerWidth-tip.offsetWidth-12,e.clientX+16))+'px'
 tip.style.top=Math.max(8,Math.min(innerHeight-tip.offsetHeight-12,e.clientY+16))+'px'
 },550)
}
icons()
api('models').then(list=>{models=list;model=list.includes(localStorage.model)?localStorage.model:(list.includes('gpt-4o')?'gpt-4o':list[0]);showModel()}).catch(error)
$('versions').onclick=()=>{
 dialog('Select versions','<p>Choose two or more revisions. The earliest selected version is the baseline.</p>'+d.catalog.map((v,i)=>'<label class="choice"><input type="checkbox" value="'+i+'" '+(d.ids.includes(i)?'checked':'')+'><span>'+esc(v.name)+' · '+esc(v.file)+'</span></label>').join('')+'<button id="apply" class="primary wide">Compare</button>')
 const get=()=>Array.from(document.querySelectorAll('.choice input:checked'),el=>el.value)
 $('modal').onchange=()=>{if($('apply'))$('apply').disabled=get().length<2}
 $('apply').onclick=()=>{$('modal').close();load({project:d.project,ids:get().join(',')})}
}
$('paper').addEventListener('scroll',()=>{$('titles').scrollLeft=$('paper').scrollLeft})
// A separator adjusts its left pane, except at the assistant's leading edge.
function separator(label,measure,apply,reset,direction=1){
 const grip=document.createElement('span')
 grip.className='grip'
 grip.tabIndex=0
 grip.role='separator'
 grip.setAttribute('aria-orientation','vertical')
 grip.setAttribute('aria-label',label)
 grip.title=label+' Â· Drag or use arrow keys Â· Double-click or Enter to reset'
 grip.update=()=>{
  const [now,min,max]=measure().map(Math.round)
  for(const [key,value] of Object.entries({now,min,max,text:now+' pixels'}))
   grip.setAttribute('aria-value'+key,value)
 }
 let drag
 grip.onpointerdown=e=>{
  if(e.button!==0||drag)return
  e.preventDefault()
  grip.focus({preventScroll:true})
  grip.setPointerCapture(e.pointerId)
  drag={x:e.clientX,width:measure()[0],id:e.pointerId}
 }
 grip.onpointermove=e=>{
  if(drag?.id===e.pointerId)apply(drag.width+direction*(e.clientX-drag.x))
 }
 grip.onlostpointercapture=()=>{drag=null}
 grip.ondblclick=reset
 grip.onkeydown=e=>{
  const [now,min,max]=measure(),step=(e.shiftKey?40:10)*direction
  if(e.key==='Enter')reset()
  else if(e.key==='ArrowLeft')apply(now-step)
  else if(e.key==='ArrowRight')apply(now+step)
  else if(e.key==='Home')apply(min)
  else if(e.key==='End')apply(max)
  else return
  e.preventDefault()
 }
 return grip
}
const clamp=(x,min,max)=>Math.max(min,Math.min(max,x))
const article=document.querySelector('article')
const panes=[['nav','Outline',210,420,1],['aside','Assistant',275,560,-1]]
function fitPanels(){
 for(const [tag,,min,max] of panes){
  const pane=main.querySelector(tag)
  const overlay=innerWidth<=(tag==='nav'?1100:860)
  const limit=Math.max(min,Math.min(max,innerWidth*(overlay?0.94:0.34)))
  pane.style.maxWidth=limit+'px'
  pane.querySelector('.grip').update()
 }
}
for(const [tag,label,min,,sign] of panes){
 const pane=main.querySelector(tag),key='strata.width.'+tag
 const measure=()=>[pane.offsetWidth||min,min,parseFloat(pane.style.maxWidth)]
 function set(width){
  pane.style.width=width?clamp(width,min,measure()[2])+'px':''
  if(width)localStorage.setItem(key,parseFloat(pane.style.width))
  else localStorage.removeItem(key)
  fitPanels()
 }
 const stored=Number(localStorage.getItem(key))
 if(stored>=min)pane.style.width=stored+'px'
 pane.append(separator(label+' width',measure,set,()=>set(0),sign))
}
fitPanels()
window.addEventListener('resize',fitPanels)
new ResizeObserver(fitPanels).observe(main.querySelector('nav'))
new ResizeObserver(fitPanels).observe(main.querySelector('aside'))

let columns=[]
function setupColumns(){
 const links=[...$('titles').querySelectorAll('a')]
 const n=links.length
 columns=[]
 article.classList.toggle('adjustable',!merged&&n>=2)
 if(merged||n<2){
  $('titles').style.paddingRight=''
  return
 }
 const key='strata.columns.'+n
 columns=links.map((link,i)=>({link,offset:Number(localStorage.getItem(key+'.'+i))||0}))
 for(let i=0;i<n-1;i++){
  const col=columns[i],next=columns[i+1]
  const measure=()=>[col.width,col.min,col.width+next.width-next.min]
  function move(value){
   const [now,min,max]=measure(),delta=clamp(value,min,max)-now
   if(!delta)return
   // Rebase every saved width to the same visible scale before adjusting the pair.
   columns.forEach((c,j)=>{
    c.offset=c.width-c.base+(j===i?delta:j===i+1?-delta:0)
    localStorage.setItem(key+'.'+j,c.offset)
   })
   layoutColumns()
  }
  function reset(){
   columns.forEach((c,j)=>{c.offset=0;localStorage.removeItem(key+'.'+j)})
   layoutColumns()
  }
  col.grip=separator('Column '+(i+1)+' width',measure,move,reset)
  col.link.after(col.grip)
 }
 layoutColumns()
}
function layoutColumns(){
 if(!columns.length)return
 const n=columns.length,base=Math.max(n>2?310:160,$('paper').clientWidth/n)
 const min=Math.min(220,base*.75)
 // Scale saved differences together so every column stays readable after a resize.
 const mean=columns.reduce((sum,c)=>sum+c.offset,0)/n
 const scale=Math.min(1,...columns.map(c=>c.offset<mean?(base-min)/(mean-c.offset):1))
 for(const c of columns){
  c.min=min;c.base=base;c.width=base+(c.offset-mean)*scale
  c.link.style.flex='0 0 '+c.width+'px'
 }
 article.style.setProperty('--tracks',columns.map(c=>c.width+'px').join(' '))
 $('titles').style.paddingRight=($('paper').offsetWidth-$('paper').clientWidth)+'px'
 $('titles').scrollLeft=$('paper').scrollLeft
 columns.forEach(c=>c.grip?.update())
}
new ResizeObserver(layoutColumns).observe($('paper'))

load(Object.fromEntries(new URLSearchParams(location.search)))
if(innerWidth<=1100) main.classList.add('noNav')
if(innerWidth<=860) main.classList.add('noSide')

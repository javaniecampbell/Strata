const $=id=>document.getElementById(id), esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const icon=name=>'<i data-lucide="'+name+'"></i>',icons=()=>lucide.createIcons({attrs:{'stroke-width':1.8}})
let projects=[],current,adding
async function api(path,body){
 const res=await fetch(path,body?{method:'POST',body}:{}),value=await res.json()
 if(!res.ok)throw Error(value.error)
 return value
}
async function init(name){
 projects=await api('/projects')
 select(projects.findIndex(p=>p.name===name))
}
function list(){
 $('list').innerHTML=projects.map((p,i)=>p.name.toLowerCase().includes($('search').value.toLowerCase())?'<button data-project="'+i+'" class="'+(p===current?'active':'')+'">'+icon(p===current?'folder-open':'folder')+'<span><b>'+esc(p.name)+'</b><small>'+p.docs.length+' versions</small></span></button>':'').join('')||'<p>No projects found</p>'
 icons()
}
function select(index){
 current=projects[index]||projects[0]
 list()
 const el=$('detail')
 if(!current){el.innerHTML='<h2>Start your first comparison</h2><p>Import document revisions or explore the sample project.</p><button id="first" class="primary">Create project</button>';$('first').onclick=()=>openForm(false);return}
 const n=current.docs.length
 el.innerHTML='<div class="top"><h2>'+esc(current.name)+'</h2><div class="grow"></div><button id="add">'+icon('plus')+'Add files</button></div><p>Versions appear in revision order. The first selection is the baseline.</p><label class="file"><input type="checkbox" id="all"><b>Select all versions</b></label>'+current.docs.map((d,i)=>'<label class="file"><input type="checkbox" class="version" value="'+i+'" '+(i>=n-2?'checked':'')+'>'+icon('file-text')+'<span><b>'+esc(d.name)+'</b><small>'+esc(d.file)+'</small></span></label>').join('')+'<div class="bottom"><small id="count"></small><div class="grow"></div><button id="compare" class="primary">Compare versions '+icon('arrow-right')+'</button></div>'
 $('add').onclick=()=>openForm(true)
 const checks=[...el.querySelectorAll('.version')],selected=()=>checks.filter(c=>c.checked).map(c=>c.value)
 const update=()=>{
 const k=selected().length
 $('count').textContent=k<2?'Select at least two unique versions':k+' of '+n+' selected'
 $('compare').disabled=k<2;$('all').checked=k===n&&n>0;$('all').indeterminate=k>0&&k<n
 }
 el.onchange=e=>{if(e.target===$('all'))checks.forEach(c=>c.checked=e.target.checked);update()}
 $('compare').onclick=()=>{location.href='/review?'+new URLSearchParams({project:current.name,ids:selected().join(',')})}
 update();icons()
}
function openForm(existing){
 adding=existing
 $('create').reset();$('warning').textContent=$('queue').textContent=''
 $('heading').textContent=existing?'Add revisions':'New project'
 $('name').value=existing?current.name:'';$('name').readOnly=existing
 $('save').textContent=existing?'Add files':'Create project'
 $('modal').showModal()
}
$('new').onclick=()=>openForm(false)
$('cancel').onclick=()=>$('modal').close()
$('search').oninput=list
$('list').onclick=e=>{const btn=e.target.closest('button');if(btn)select(+btn.dataset.project)}
$('files').onchange=()=>$('queue').textContent=[...$('files').files].map(f=>f.name).join('\n')
async function upload(project,files){
 for(const file of files)await api('/upload?'+new URLSearchParams({project,name:file.name}),file)
 $('search').value=''
 await init(project)
}
$('create').onsubmit=async e=>{
 e.preventDefault()
 const name=$('name').value.trim()
 if(!adding&&projects.some(p=>p.name.toLowerCase()===name.toLowerCase())){$('warning').textContent='Choose another project name.';return}
 $('save').disabled=true
 try{await upload(name,$('files').files);$('modal').close()}
 catch(err){$('warning').textContent=err.message;await init(name)}
 finally{$('save').disabled=false}
}
$('demo').onclick=async()=>{
 const name='Release handbook',i=projects.findIndex(p=>p.name===name)
 if(i>=0)return select(i)
 const files=[1,2,3,4].map(v=>new File([[
 '# Release handbook','Version '+v+'.0','# Scope','These guidelines cover every service owned by the platform team.',
 '# Review and approval','Every release needs '+(v<3?'one reviewer.':'two independent reviewers.'),
 'The '+(v<4?'engineering lead':'release manager')+' approves production deployments.',
 'Include the change request and a link to the signed build in the release notes.',
 '# Deployment window','Schedule changes on '+(v===4?'Tuesday or Thursday':'Tuesday')+' between 09:00 and 12:00 UTC.',
 ...(v>2?['Notify support before starting the deployment.']:[]),
 '# Monitoring','Monitor error rates for '+(v===4?'60':'30')+' minutes after rollout.',
 'Record any customer impact in the incident log.','# Rollback','Roll back if the error rate exceeds '+(v>1?'2':'5')+' percent.',
 '# Retention','Keep release records for '+(v>2?'180':'90')+' days.'
 ].join('\n')],'Release handbook v'+v+'.0.md'))
 $('demo').disabled=true
 try{await upload(name,files)}finally{$('demo').disabled=false}
}
const query=new URLSearchParams(location.search)
init(query.get('project')).then(()=>{if(query.has('new'))openForm(false)}).catch(e=>$('detail').textContent=e.message)

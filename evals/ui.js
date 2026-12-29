const $=id=>document.getElementById(id)
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let data,run,timer,sequence=0
const pages={rank:1,results:1}
const sizes={rank:5,results:10}
let result='all'

async function api(route,body){
 const res=await fetch('/'+route,body?{method:'POST',body:JSON.stringify(body)}:{})
 const value=await res.json()
 if(!res.ok)throw Error(value.error)
 return value
}
window.onunhandledrejection=e=>alert(e.reason.message)
async function refresh(id){
 clearTimeout(timer)
 const ticket=++sequence
 const value=await api('dashboard?'+new URLSearchParams({run:id||'',page:pages.results,size:sizes.results,result}))
 if(ticket!==sequence)return
 data=value
 run=data.run
 pages.results=data.page||1
 $('history').innerHTML=data.history.map(r=>'<option value="'+esc(r.id)+'">'+esc(r.suite_name||'synthetic')+' · '+new Date(r.started*1000).toLocaleString()+'</option>').join('')
 $('export').setAttribute('aria-disabled',!data.approved)
 $('export').lastChild.textContent='Export approved ('+data.approved+')'
 if(!run){$('status').textContent='Start a run to compare deployments.';return}
 $('history').value=run.id
 render()
 if(!run.done)timer=setTimeout(()=>refresh(run.id),2000)
}
const metric=(label,val)=>'<div><small>'+label+'</small><strong>'+esc(val)+'</strong></div>'
const badge=ok=>'<span class="badge '+(ok?'':'fail')+'">'+(ok?'Pass':'Fail')+'</span>'
function pager(key,total){
 const page=pages[key],size=sizes[key],end=Math.max(1,Math.ceil(total/size))
 return `<div class="paging" id="${key}Pages"><label>Rows <select data-size="${key}">${[5,10,25,50].map(n=>'<option '+(n===size?'selected':'')+'>'+n+'</option>').join('')}</select></label>
 <span>${total?(page-1)*size+1:0}–${Math.min(total,page*size)} of ${total}</span><div class="grow"></div>
 <button data-page="${key}" data-to="1" aria-label="First page" ${page<=1?'disabled':''}>«</button>
 <button data-page="${key}" data-to="${page-1}" ${page<=1?'disabled':''}>Previous</button>
 <span>Page ${page} of ${end}</span>
 <button data-page="${key}" data-to="${page+1}" ${page>=end?'disabled':''}>Next</button>
 <button data-page="${key}" data-to="${end}" aria-label="Last page" ${page>=end?'disabled':''}>»</button></div>`
}
function render(){
 const ranking=data.ranking,top=ranking[0],offset=(pages.rank-1)*sizes.rank
 $('status').textContent=(run.done?'Completed':'In progress')+' · '+data.completed+' / '+run.total+' evaluations · Suite '+run.suite+' · Agent '+run.agent+(run.reused?' · '+run.reused+' reused':'')
 $('board').innerHTML=`<div class="metrics">${metric('Leading deployment',top?.model||'…')}${metric('Pipeline',top?.pipeline||'…')}${metric('Pass rate',top?Math.round(top.rate*100)+'%':'…')}${metric('Mean latency',top?top.time.toFixed(2)+' s':'…')}</div>
 <div class="panel"><div class="line"><h2>Leaderboard</h2><div class="grow"></div><small>Ranked by pass rate, then mean latency</small></div>
 <div class="scroll"><table id="leaders"><tr><th>Deployment</th><th>Pipeline</th><th>Passed</th><th>Mean latency</th><th>Tokens</th><th>Tool calls</th><th>Errors</th><th></th></tr>
 ${ranking.slice(offset,offset+sizes.rank).map((g,i)=>`<tr><td><strong>${esc(g.model)}</strong></td><td>${esc(g.pipeline)}</td><td><div class="score"><div><span style="width:${100*g.rate}%"></span></div>${g.pass} / ${g.n}</div></td><td>${g.time.toFixed(2)} s</td><td>${g.tokens.toLocaleString()}${g.errors?'*':''}</td><td>${g.calls}${g.errors?'*':''}</td><td>${g.errors}</td><td><button data-use="${i+offset}">Use in review →</button></td></tr>`).join('')}
 </table></div>${pager('rank',ranking.length)}</div>
 <p>Pass requires expected terms, no forbidden terms, exact evidence citations and tool use. * Usage totals omit errored responses.</p>
 <div class="panel"><div class="line"><h2>Case results</h2><div class="grow"></div><select id="result" aria-label="Filter results"><option value="all">All results</option><option value="fail">Failed</option><option value="pass">Passed</option></select></div>
 <div class="scroll"><table id="cases"><tr><th>Case</th><th>Split</th><th>Deployment</th><th>Pipeline</th><th>Result</th><th>Latency</th><th>Training</th><th></th></tr>
 ${data.items.map(x=>`<tr><td>${esc(x.id)}</td><td>${esc(x.split)}</td><td>${esc(x.model)}</td><td>${esc(x.pipeline)}</td><td>${badge(x.passed)}</td><td>${x.seconds} s</td><td>${x.approved?'Approved':x.split==='test'?'Held out':'—'}</td><td><button data-view="${x.index}">Inspect</button></td></tr>`).join('')||'<tr><td colspan="8">No matching results</td></tr>'}
 </table></div>${pager('results',data.count)}</div>`
 $('result').value=result
}
function modal(title,html){
 $('modal').innerHTML='<div class="assist">'+esc(title)+'<div class="grow"></div><button id="cancel">Close</button></div>'+html
 $('cancel').onclick=()=>$('modal').close()
 $('modal').showModal()
}
async function inspect(i){
 const runId=run.id
 const x=await api('dashboard?'+new URLSearchParams({run:runId,item:i}))
 modal(x.case.id,`<h3>${esc(x.model)} · ${esc(x.pipeline)}</h3><p>${esc(x.case.question)}</p><pre>${esc(x.error||x.message)}</pre>${badge(x.passed)}
 <pre>${esc(JSON.stringify(x.checks||{},null,2))}</pre><details><summary>Source and expected answer</summary><pre>${esc(JSON.stringify(x.case,null,2))}</pre></details>
 <details><summary>${x.trace.length} tool calls · ${x.tokens} tokens</summary><pre>${esc(JSON.stringify(x.trace,null,2))}</pre></details>
 ${run.done&&x.passed&&x.case.split==='dev'?'<button class="primary wide" id="approve">'+(x.approved?'Revoke approval':'Approve for training')+'</button>':''}`)
 if($('approve'))$('approve').onclick=async()=>{
 await api('approve',{run_id:runId,index:i,approved:!x.approved})
 $('modal').close();refresh(runId)
 }
}
$('board').onclick=e=>{
 const {view,use,page,to}=e.target.dataset
 if(page){pages[page]=+to;page==='rank'?render():refresh(run.id)}
 if(view!=null)inspect(+view)
 if(use!=null){const g=data.ranking[+use];localStorage.model=g.model;localStorage.pipeline=g.pipeline;location.href=sessionStorage.review||'/'}
}
$('board').onchange=e=>{
 const key=e.target.dataset.size
 if(key){sizes[key]=+e.target.value;pages[key]=1;key==='rank'?render():refresh(run.id)}
 if(e.target.id==='result'){result=e.target.value;pages.results=1;refresh(run.id)}
}
function resetRun(id){
 pages.rank=pages.results=1
 result='all'
 refresh(id)
}
$('history').onchange=e=>resetRun(e.target.value)
const suiteLabel=s=>s==='private'?'Private excerpts':s==='synthetic'?'Synthetic':s
$('new').onclick=async()=>{
 const suites=await api('cases')
 const checks=(list,key)=>'<div class="grid">'+list.map((s,i)=>'<label><input type="checkbox" name="'+key+'" value="'+i+'" '+(i===0?'checked':'')+'>'+esc(s)+'</label>').join('')+'</div>'
 modal('New evaluation','<form id="run"><h3>Case suite</h3><select id="suite">'+suites.map(s=>'<option value="'+esc(s)+'">'+esc(suiteLabel(s))+'</option>').join('')+'</select><h3>Foundry deployments</h3>'+checks(data.models,'models')+'<h3>Pipelines</h3>'+checks(data.pipelines,'pipelines')+'<p>Dynamic lets the model choose its tools. Context-first supplies nearby rows before the first model call.</p><details><summary>Review cases</summary><pre id="examples"></pre></details><p>Runs send these cases to Azure and incur usage charges. Each evaluation allows up to six model requests.</p><button disabled class="primary wide" id="launch">Loading cases…</button></form>')
 const values=k=>new FormData($('run')).getAll(k).map(i=>data[k][i])
 let cases=[]
 const update=()=>{const n=values('models').length*values('pipelines').length*cases.length;$('launch').disabled=!n||n>200;$('launch').textContent='Run '+n+' evaluations'+(n>200?' · maximum 200':'')}
 const loadCases=async()=>{
 const name=$('suite').value
 cases=[];update()
 const items=await api('cases?suite='+encodeURIComponent(name))
 if($('suite')?.value!==name)return
 cases=items;$('examples').textContent=JSON.stringify(cases,null,2);update()
 }
 $('run').onchange=e=>e.target.id==='suite'?loadCases():update()
 loadCases()
 $('run').onsubmit=async e=>{
 e.preventDefault();$('launch').disabled=true
 try{
 const id=await api('run',{suite:$('suite').value,models:values('models'),pipelines:values('pipelines')})
 $('modal').close();resetRun(id)
 }finally{if($('launch'))update()}
 }
}
if(sessionStorage.review)document.querySelector('header a').href=sessionStorage.review
lucide.createIcons()
refresh()

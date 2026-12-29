const $=id=>document.getElementById(id),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let data,run,ranking,timer
async function api(route,body){
 const res=await fetch('/'+route,body?{method:'POST',body:JSON.stringify(body)}:{})
 const result=await res.json()
 if(!res.ok)throw Error(result.error)
 return result
}
window.onunhandledrejection=e=>alert(e.reason.message)
async function refresh(id){
 clearTimeout(timer)
 data=await api('reports')
 $('history').innerHTML=data.runs.map(r=>'<option value="'+r.id+'">'+(r.suite_name||'synthetic')+' · '+new Date(r.started*1000).toLocaleString()+'</option>').join('')
 run=data.runs.find(r=>r.id===id)||data.runs[0]
 const count=new Set(data.runs.flatMap(r=>r.items.filter(x=>x.approved).map(x=>x.case.id))).size
 $('export').setAttribute('aria-disabled',!count)
 $('export').lastChild.textContent='Export approved ('+count+')'
 if(!run){$('status').textContent='Start a run to compare deployments.';return}
 $('history').value=run.id
 render()
 if(!run.done)timer=setTimeout(()=>refresh(id),2000)
}
const metric=(label,val)=>'<div><small>'+label+'</small><strong>'+esc(val)+'</strong></div>'
const badge=ok=>'<span class="badge '+(ok?'':'fail')+'">'+(ok?'Pass':'Fail')+'</span>'
function render(){
 const groups={}
 run.items.forEach(x=>(groups[x.model+' / '+x.pipeline]??=[]).push(x))
 ranking=Object.values(groups).map(xs=>{
 const avg=k=>xs.reduce((s,x)=>s+x[k],0)/xs.length
 return {model:xs[0].model,pipeline:xs[0].pipeline,n:xs.length,pass:xs.filter(x=>x.passed).length,rate:avg('passed'),time:avg('seconds'),tokens:xs.reduce((s,x)=>s+x.tokens,0),calls:xs.reduce((s,x)=>s+x.trace.length,0),errors:xs.filter(x=>x.error).length}
 }).sort((a,b)=>b.rate-a.rate||a.time-b.time)
 const top=ranking[0]
 $('status').textContent=(run.done?'Completed':'In progress')+' · '+run.items.length+' / '+run.total+' evaluations · Suite '+run.suite+' · Agent '+run.agent+(run.reused?' / '+run.reused+' reused':'')
 $('board').innerHTML='<div class="metrics">'+metric('Leading deployment',top?.model||'…')+metric('Pipeline',top?.pipeline||'…')+metric('Pass rate',top?Math.round(top.rate*100)+'%':'…')+metric('Mean latency',top?top.time.toFixed(2)+' s':'…')+'</div>'+
 '<div class="panel"><div class="line"><h2>Leaderboard</h2><div class="grow"></div><small>Ranked by pass rate, then mean latency</small></div><table><tr><th>Deployment</th><th>Pipeline</th><th>Passed</th><th>Mean latency</th><th>Tokens</th><th>Tool calls</th><th>Errors</th><th></th></tr>'+
 ranking.map((g,i)=>'<tr><td><strong>'+esc(g.model)+'</strong></td><td>'+esc(g.pipeline)+'</td><td><div class="score"><div><span style="width:'+100*g.rate+'%"></span></div>'+g.pass+' / '+g.n+'</div></td><td>'+g.time.toFixed(2)+' s</td><td>'+g.tokens.toLocaleString()+(g.errors?'*':'')+'</td><td>'+g.calls+(g.errors?'*':'')+'</td><td>'+g.errors+'</td><td><button data-use="'+i+'">Use in review →</button></td></tr>').join('')+'</table></div>'+
 '<p>Pass requires expected terms, no forbidden terms, exact evidence citations and tool use. * Usage totals omit errored responses. Small suites are directional.</p>'+
 '<div class="panel"><div class="line"><h2>Case results</h2><div class="grow"></div><small>Only passing development examples can enter the training export.</small></div><table><tr><th>Case</th><th>Split</th><th>Deployment</th><th>Pipeline</th><th>Result</th><th>Latency</th><th>Training</th><th></th></tr>'+
 run.items.map((x,i)=>'<tr><td>'+esc(x.case.id)+'</td><td>'+esc(x.case.split)+'</td><td>'+esc(x.model)+'</td><td>'+esc(x.pipeline)+'</td><td>'+badge(x.passed)+'</td><td>'+x.seconds+' s</td><td>'+(x.approved?'Approved':x.case.split==='test'?'Held out':'—')+'</td><td><button data-view="'+i+'">Inspect</button></td></tr>').join('')+'</table></div>'
}
function modal(title,html){
 $('modal').innerHTML='<div class="assist">'+esc(title)+'<div class="grow"></div><button id="cancel">Close</button></div>'+html
 $('cancel').onclick=()=>$('modal').close()
 $('modal').showModal()
}
function inspect(i){
 const x=run.items[i]
 modal(x.case.id,'<h3>'+esc(x.model)+' · '+esc(x.pipeline)+'</h3><p>'+esc(x.case.question)+'</p><pre>'+esc(x.error||x.message)+'</pre>'+badge(x.passed)+'<pre>'+esc(JSON.stringify(x.checks||{},null,2))+'</pre><details><summary>Source and expected answer</summary><pre>'+esc(JSON.stringify(x.case,null,2))+'</pre></details><details><summary>'+x.trace.length+' tool calls · '+x.tokens+' tokens</summary><pre>'+esc(JSON.stringify(x.trace,null,2))+'</pre></details>'+(run.done&&x.passed&&x.case.split==='dev'?'<button class="primary wide" id="approve">'+(x.approved?'Revoke approval':'Approve for training')+'</button>':''))
 if($('approve'))$('approve').onclick=async()=>{
 await api('approve',{run_id:run.id,index:i,approved:!x.approved})
 $('modal').close();refresh(run.id)
 }
}
$('board').onclick=e=>{
 const {view,use}=e.target.dataset
 if(view!=null)inspect(+view)
 if(use!=null){const g=ranking[+use];localStorage.model=g.model;localStorage.pipeline=g.pipeline;location.href=sessionStorage.review||'/'}
}
$('history').onchange=e=>refresh(e.target.value)
$('new').onclick=()=>{
 const checks=(list,key)=>'<div class="grid">'+list.map((s,i)=>'<label><input type="checkbox" name="'+key+'" value="'+i+'" '+(i===0?'checked':'')+'>'+esc(s)+'</label>').join('')+'</div>'
 modal('New evaluation','<form id="run"><h3>Case suite</h3><select id="suite"><option value="synthetic">Synthetic</option>'+(data.private.length?'<option value="private">Private excerpts</option>':'')+'</select><h3>Foundry deployments</h3>'+checks(data.models,'models')+'<h3>Pipelines</h3>'+checks(data.pipelines,'pipelines')+'<p>Dynamic lets the model choose its tools. Context-first also supplies nearby rows before the first model call.</p><details><summary>Review cases</summary><pre id="examples"></pre></details><p>Runs send these cases to Azure and incur usage charges. Each evaluation allows up to six model requests.</p><button class="primary wide" id="launch"></button></form>')
 const values=k=>new FormData($('run')).getAll(k).map(i=>data[k][i])
 const update=()=>{const cases=$('suite').value==='private'?data.private:data.cases;$('examples').textContent=JSON.stringify(cases,null,2);const n=values('models').length*values('pipelines').length*cases.length;$('launch').disabled=!n||n>200;$('launch').textContent='Run '+n+' evaluations'}
 $('run').onchange=update;update()
 $('run').onsubmit=async e=>{
 e.preventDefault();$('launch').disabled=true
 try{
 const id=await api('run',{suite:$('suite').value,models:values('models'),pipelines:values('pipelines')})
 $('modal').close();setTimeout(()=>refresh(id),350)
 }finally{update()}
 }
}
if(sessionStorage.review)document.querySelector('header a').href=sessionStorage.review
lucide.createIcons()
refresh()

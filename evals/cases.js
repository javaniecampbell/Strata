// Separate local case editor. No inference or edits to historical results.
$('library').onclick=async()=>{
 const suites=await api('cases')
 const custom=suites.filter(s=>!['private','synthetic'].includes(s))
 const drawer=$('drawer')
 drawer.innerHTML='<div class="assist">Case library<div class="grow"></div><button id="exit">Close</button></div>'+
 '<div class="body"><p>Append to a local suite. Saving cases does not start a run.</p>'+
 '<label>Destination suite<input id="destination" list="names" placeholder="release-review" maxlength="64" value="'+esc(custom[0]||'')+'"></label>'+
 '<datalist id="names">'+custom.map(s=>'<option value="'+esc(s)+'">').join('')+'</datalist>'+
 '<small id="existing">Enter a new name or choose a saved suite.</small><details id="saved" hidden><summary>View saved cases</summary><pre></pre></details>'+
 '<div class="tabs"><button data-tab="one" class="active">Single case</button><button data-tab="sheet">Paste rows</button><button data-tab="file">Upload</button></div>'+
 '<form id="single"><div class="two"><label>Case ID<input name="id" placeholder="approval-count"></label><label>Split<select name="split"><option value="test">Test · held out</option><option value="dev">Development</option></select></label></div>'+
 '<label>Question<textarea name="question" placeholder="What changed in the approval rule?" maxlength="1800"></textarea></label>'+
 '<div class="two"><label>Before<textarea name="before" placeholder="One reviewer"></textarea></label><label>After<textarea name="after" placeholder="Two reviewers"></textarea></label></div>'+
 '<small>One source line per line. Leave one side empty for an addition or removal.</small>'+
 '<label>Expected terms<input name="expected" placeholder="two | reviewers"></label><label>Forbidden terms (optional)<input name="forbidden" placeholder="three"></label>'+
 '<div class="two"><label>Evidence row IDs<input name="rows" value="0"></label><label>Focus row<input name="focus" type="number" min="0" value="0"></label></div>'+
 '<small>Aligned rows start at 0. Separate IDs with commas and terms with |.</small></form>'+
 '<div id="bulk" hidden><p>Use the template order. Separate lines, terms or IDs inside a cell with |. Include a header when changing column order.</p><a href="/evals/template.csv" download>Download CSV template</a>'+
 '<label id="paste">Spreadsheet rows<textarea id="rows" rows="8" placeholder="Paste tab-separated cells here"></textarea></label>'+
 '<label id="pick" hidden>Choose CSV, TSV or JSONL<input type="file" id="upload" accept=".csv,.tsv,.jsonl"></label>'+
 '<small>UTF-8 · Up to 200 cases per suite</small></div>'+
 '<div id="feedback" role="status"></div><div id="preview"></div></div>'+
 '<div class="actions"><button id="check">Preview</button><button class="primary" disabled id="append">Append cases</button></div>'
 let tab='one',draft=null,revision=0
 const invalidate=()=>{
 revision++;draft=null;$('append').disabled=true
 $('feedback').textContent=$('preview').textContent=''
 }
 async function existing(){
 const name=$('destination').value.trim()
 $('saved').hidden=true
 $('existing').textContent='New suite · lowercase letters, digits, hyphens and underscores'
 if(custom.includes(name)){
 const items=await api('cases?suite='+encodeURIComponent(name))
 if($('destination').value.trim()!==name)return
 $('existing').textContent=items.length+' saved cases · '+(200-items.length)+' remaining'
 $('saved').hidden=false;$('saved').querySelector('pre').textContent=JSON.stringify(items,null,2)
 }
 }
 existing()
 drawer.oninput=e=>{invalidate();if(e.target.id==='destination')existing()}
 $('single').onsubmit=e=>{e.preventDefault();$('check').click()}
 drawer.querySelectorAll('[data-tab]').forEach(button=>button.onclick=()=>{
 invalidate();tab=button.dataset.tab
 drawer.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('active',b===button))
 $('single').hidden=tab!=='one';$('bulk').hidden=tab==='one';$('paste').hidden=tab!=='sheet';$('pick').hidden=tab!=='file'
 })
 $('exit').onclick=()=>drawer.close()
 async function payload(){
 const name=$('destination').value.trim()
 if(!name)throw Error('Enter a destination suite.')
 if(tab==='sheet')return {name,format:'tsv',content:$('rows').value}
 if(tab==='file'){
 const file=$('upload').files[0]
 if(!file||file.size>2000000)throw Error('Choose a file up to 2 MB.')
 return {name,format:file.name.split('.').pop().toLowerCase(),content:new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer())}
 }
 const content=Object.fromEntries(new FormData($('single')))
 for(const key of ['before','after'])content[key]=content[key].split(/\r?\n/)
 return {name,format:'form',content}
 }
 function message(text,ok=false){$('feedback').className=ok?'success':'problem';$('feedback').textContent=text;$('feedback').scrollIntoView({block:'nearest'})}
 $('check').onclick=async()=>{
 invalidate();const token=revision
 try{
 const input=await payload(),result=await api('cases',input)
 if(token!==revision)return
 draft=input
 $('preview').innerHTML=result.cases.map(c=>'<details><summary>'+esc(c.id)+' · '+c.split+'</summary><pre>'+esc(JSON.stringify(c,null,2))+'</pre></details>').join('')
 $('append').disabled=false
 message(result.cases.length+' valid · '+result.total+(result.total===1?' case':' cases')+' after append',true)
 }catch(e){if(token===revision)message(e.message)}
 }
 $('append').onclick=async()=>{
 if(!draft)return
 const input=draft
 $('append').disabled=true
 try{
 const result=await api('cases',{...input,save:true})
 if(!custom.includes(input.name)){
 custom.push(input.name);$('names').append(new Option(input.name,input.name))
 }
 if(draft===input){
 invalidate();$('single').reset();$('rows').value=$('upload').value=''
 await existing();message('Saved '+result.cases.length+' to '+input.name+'. Choose New run to evaluate.',true)
 }
 }catch(e){invalidate();message(e.message)}
 }
 drawer.showModal()
}

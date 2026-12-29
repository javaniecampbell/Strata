const input=document.querySelector('input'),results=document.querySelector('section')
const button=document.querySelector('header button'),nav=document.querySelector('nav')
button.onclick=()=>button.setAttribute('aria-expanded',nav.classList.toggle('open'))
input.oninput=()=>{
 const query=input.value.trim().toLowerCase()
 results.replaceChildren()
 results.hidden=!query
 document.querySelector('article').hidden=!!query
 document.querySelector('aside').hidden=!!query
 window.scrollTo(0,0)
 if(!query)return
 const matches=pages.filter(([,title,content])=>(title+' '+content).toLowerCase().includes(query))
 results.textContent=matches.length+' matching pages'
 for(const [slug,title,content] of matches){
 const link=document.createElement('a'), snippet=document.createElement('span')
 const start=Math.max(0,content.toLowerCase().indexOf(query)-45)
 link.href=slug+'.html'
 link.textContent=title
 snippet.textContent=(start?'…':'')+content.slice(start,start+170)+'…'
 link.append(snippet)
 results.append(link)
 }
}
document.addEventListener('keydown',e=>{
 if(e.key==='/'&&document.activeElement!==input){e.preventDefault();input.focus()}
 if(e.key==='Escape'){input.value='';input.oninput();input.blur();nav.classList.remove('open');button.setAttribute('aria-expanded','false')}
})

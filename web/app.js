const $ = id => document.getElementById(id)
const hosted = document.body.hasAttribute('data-demo')
let en = new URLSearchParams(location.search).get('lang') === 'en'
let data, demo, tab = 0, gapMode = false
const t = (es,eng) => en ? eng : es
const esc = v => String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const paths = {
 chart:'M3 3v18h18 M7 15l4-5 4 3 6-8',
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
 globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M2 12h20 M12 2q-8 10 0 20 8-10 0-20',
 plus:'M12 4v16M4 12h16', download:'M12 2v13m-5-5 5 5 5-5M3 15v5h18v-5',
 calendar:'M4 5h16v16H4zM8 3v4m8-4v4M4 10h16',
 delta:'M12 3 2 21h20Z M10 16h4',chevron:'M5 9l7 7 7-7',
 cash:'M2 5h20v14H2z M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M5 12h.5m13 0h.5',
 file:'M5 3h10l4 4v14H5zM14 3v6h5M9 13h6m-6 4h6'
}
function icon(name,size=18){
 return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" aria-hidden="true"><path d="${paths[name]}"/></svg>`
}
const fmt = (v,n=4) => Number(v).toFixed(n)
const signed = (v,n=4) => (Number(v)>0?'+':'') + fmt(v,n)
const day = (v,year=true) => new Date(v+'T12:00:00').toLocaleDateString(t('es-MX','en-US'),{day:'numeric',month:'short',year:year?'numeric':undefined})
const labels = () => ({month:t('Enero · Tres diferencias','January · Three discrepancies'),fee:t('Comisión de 1 USD','One-dollar fee'),same:t('Registros idénticos','Identical records')})
const colors = ['#6047ec','#009c8a']
function render(keepTable=false){
 document.documentElement.lang=t('es','en')
 $('dashboard').innerHTML=icon('chart')+t('Auditoría','Audit')
 $('market').innerHTML=icon('cash')+t('Mercado','Market')
 $('market').onclick=()=>market()
 $('method').innerHTML=icon('book')+t('Metodología','Method')
 $('lang').innerHTML=icon('globe')+t('EN','ES')
 $('title').textContent=t('Auditoría de cartera','Portfolio audit')
 $('print').innerHTML=icon('download')+t('Exportar PDF','Export PDF')
 $('new').innerHTML=icon('plus')+(hosted?t('Cambiar ejemplo','Switch example'):t('Nueva auditoría','New audit'))
 if(!data)return
 $('status').textContent=''
 $('report').hidden=false
 $('dates').innerHTML=icon('calendar',16)+day(data.start)+' – '+day(data.end)+' · '+esc(data.currency)+(demo?`<span class="badge">${t('Ejemplo','Sample')}</span>`:'')
 $('chartTitle').textContent=gapMode?t('Diferencia en pp','Gap in pp'):t('Rentabilidad','Cumulative return')
 $('mode').innerHTML=[t('Ambas','Both'),t('Brecha','Gap')].map((label,i)=>'<button aria-pressed="'+(gapMode===Boolean(i))+'">'+label+'</button>').join('')
 Array.from($('mode').children).forEach((el,i)=>el.onclick=()=>{gapMode=!!i;render(true)})
 $('legend').innerHTML=data.names.map((n,i)=>`<div class="key"><i style="background:${colors[i]}"></i><span class="name">${'AB'[i]} · ${esc(n)}</span><b>${signed(data.returns[i])}%</b></div>`).join('')
 $('waves').innerHTML=Array.from({length:28},(_,i)=>`<path d="M80 ${370+i*3} Q190 ${120+i*8} 300 ${175+i*3} T450 ${-60+i*10}" fill="none" stroke="#aaa4ff" opacity=".19"/>`).join('')
 let count=data.changes.length
 $('summary').innerHTML=`<div class="impactlabel">${icon('delta',20)} ${t('Impacto en rentabilidad','Return impact')}</div>
 <strong>${signed(data.gap)} <small>pp</small></strong>
 <p>${t('Diferencia de B respecto a A en puntos porcentuales.','Difference between B and A in percentage points.')}</p>
 <div class="metrics"><div class="line">${t('Movimientos analizados','Transactions checked')}<b>${data.records.flat().length}</b></div>
 <div class="line">${t('Diferencias detectadas','Discrepancies')}<b>${count}</b></div></div>`
 $('footer').textContent=(demo?t('Datos ficticios. ','Synthetic data. '):'')+t('Verifica las diferencias con los documentos originales. Uso educativo.','Verify discrepancies against the original records. Educational use only.')
 graph(); if(!keepTable)table()
}
function graph(){
 if(!data)return
 const points=[[null,0,0],...data.points.map(([d,a,b])=>gapMode?[d,Number(b)-Number(a)]:[d,a,b])], values=points.flatMap(p=>p.slice(1).map(Number))
 const max=Math.max(...values),min=Math.min(...values)
 const step=Math.pow(10,Math.floor(Math.log10((max-min||1)/4)))
 const tick=Math.ceil((max-min||1)/4/step)*step
 const lo=Math.floor(min/tick)*tick, hi=Math.max(lo+tick,Math.ceil(max/tick)*tick)
 const w=$('graph').clientWidth, h=217, left=54, width=w-left-23
 const time=p=>Date.parse(p||data.start), start=time(null), end=time(data.end)
 const x=i=>left+width*(start===end?i/(points.length-1):(time(points[i][0])-start)/(end-start))
 const y=v=>h-33-(Number(v)-lo)/(hi-lo)*(h-52)
 const percent=v=>(Math.abs(v)<tick*1e-6?0:Number(Number(v).toPrecision(4)))+(gapMode?'':'%')
 let svg=''
 for(let i=0;i<=Math.round((hi-lo)/tick);i++){
  let v=lo+i*tick
  svg+=`<path d="M${left} ${y(v)}h${width}" stroke="#dfe3ee" stroke-dasharray="4 4"/><text x="${left-10}" y="${y(v)+4}" text-anchor="end">${percent(v)}</text>`
 }
 const stride=Math.max(1,Math.ceil((points.length-1)/(w<500?3:6)))
 for(let i=0;i<points.length;i+=stride){
  if(i&&i<points.length-1&&x(i)-left<58)continue
  svg+=`<text x="${x(i)}" y="${h-7}" text-anchor="middle">${day(points[i][0]||data.start,false)}</text>`
 }
 ;(gapMode?['#5746e8']:colors).forEach((color,k)=>{
  const path=points.map((p,i)=>(i?'L':'M')+x(i)+' '+y(p[k+1])).join(' ')
  svg+=`<defs><linearGradient id="g${k}" x2="0" y2="1"><stop stop-color="${color}" stop-opacity=".13"/><stop offset="1" stop-color="${color}" stop-opacity=".01"/></linearGradient></defs>
  <path d="${path} V${y(0)} H${left}Z" fill="url(#g${k})"/>
  <path d="${path}" fill="none" stroke="${color}" stroke-width="2.8" stroke-linejoin="round" ${k?'stroke-dasharray="6 4"':''}/>
  <circle cx="${x(points.length-1)}" cy="${y(points.at(-1)[k+1])}" r="4.5" stroke="white" stroke-width="2" fill="${color}"/>`
 })
 $('graph').innerHTML=`<svg role="img" aria-label="${$('chartTitle').textContent}" viewBox="0 0 ${w} ${h}">${svg}<path id="marker" stroke="#848da5" stroke-dasharray="3 4"/></svg><div id="tip" hidden class="tip"></div>`
 $('graph').onpointermove=e=>{
  const px=e.clientX-$('graph').getBoundingClientRect().left
  const i=points.reduce((best,_,j)=>Math.abs(x(j)-px)<Math.abs(x(best)-px)?j:best,0)
  $('marker').setAttribute('d','M'+x(i)+' 16V184')
  $('tip').hidden=false
  $('tip').style.left=Math.max(0,Math.min(w-156,x(i)+9))+'px'
  $('tip').innerHTML=day(points[i][0]||data.start)+(gapMode?'<br>'+signed(points[i][1],6)+' pp':'<br>A · '+fmt(points[i][1],6)+'%<br>B · '+fmt(points[i][2],6)+'%')
 }
 $('graph').onpointerleave=()=>{$('tip').hidden=true;$('marker').removeAttribute('d')}
}
function type(k){
 return en?({compra:'Buy',venta:'Sell',deposito:'Deposit',retiro:'Withdrawal',comision:'Fee',dividendo:'Dividend',split:'Split'})[k]:k[0].toUpperCase()+k.slice(1)
}
function describe(c){
 if(!c.a.length||!c.b.length){
  const k=type((c.a[0]||c.b[0]).tipo)
  return k+t(' ausente en ',' missing from ')+(c.a.length?'B':'A')
 }
 if(c.a.length!==c.b.length)return t('Número de operaciones','Transaction count')
 if(c.a.length===1){
  const a=c.a[0],b=c.b[0]
  if(a.tipo!==b.tipo)return t('Tipo de operación','Transaction type')
  if(+a.cantidad!==+b.cantidad)return t('Cantidad distinta','Quantity mismatch')
  if(+a.precio!==+b.precio)return t('Precio distinto','Price mismatch')
  if(+a.comision!==+b.comision||a.tipo==='comision')return t('Comisión distinta','Fee mismatch')
 }
 return t('Movimientos distintos','Transaction mismatch')
}
function table(){
 let changes=data.changes
 $('tabs').innerHTML=[t('Diferencias','Discrepancies'),t('Movimientos','Transactions')].map((s,i)=>`<button class="${tab===i?'active':''}">${s}<span>${i?data.records.flat().length:changes.length}</span></button>`).join('')
 Array.from($('tabs').children).forEach((el,i)=>el.onclick=()=>{tab=i;table()})
 if(!tab&&!changes.length){$('list').innerHTML=`<div class="empty">✓ ${t('Ambos registros coinciden.','Both records match.')}</div>`;return}
 $('tabs').insertAdjacentHTML('beforeend','<label class="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><input id="search" type="search" aria-label="'+t('Buscar','Search')+'" placeholder="'+t('Filtrar filas','Filter rows')+'"></label>')
 $('search').oninput=filterList
 const cols=tab?[t('Fuente','Source'),t('Fecha','Date'),t('Activo','Asset'),t('Tipo','Type'),t('Cantidad','Quantity'),t('Precio','Price'),t('Importe','Amount'),t('Comisión','Fee')]:[t('Activo','Asset'),t('Fecha','Date'),t('Diferencia','Discrepancy'),t('Impacto','Impact'),'']
 const rows=tab?data.records.map((r,i)=>r.map(v=>`<tr>${['AB'[i]+' · '+v.id_origen.replace('fila_',t('Fila ','Row ')),v.fecha,v.instrumento||'—',type(v.tipo),v.cantidad,v.precio??'—',v.importe,v.comision].map(s=>'<td>'+esc(s)+'</td>').join('')}</tr>`).join('')).join(''):changes.map((c,i)=>{
 const kind=(c.a[0]||c.b[0]).tipo
 return `<tr><td><div class="tag"><span class="token ${kind==='dividendo'?'green':kind==='comision'?'gold':''}">${icon(kind==='dividendo'?'cash':kind==='comision'?'file':'chart')}</span>${esc(c.symbol||t('Efectivo','Cash'))}</div></td>
 <td>${day(c.day)}</td><td>${describe(c)}</td><td class="right ${+c.impact<0?'down':+c.impact>0?'up':''}"><b>${signed(c.impact,6)} pp</b></td>
 <td><button class="expand" aria-label="${t('Ver detalle','Details')} ${i+1}" aria-expanded="false">${icon('chevron')}</button></td></tr>
 <tr class="detail" hidden><td colspan="5"><div class="evidence">${[c.a,c.b].map(evidence).join('')}</div>${c.symbol?`<button class="lookup" data-asset="${esc(c.symbol)}">${icon('chart')} ${t('Consultar cierres de','Look up closes for')} ${esc(c.symbol)}</button>`:''}</td></tr>`
 }).join('')
 $('list').innerHTML=`<div class="scroll"><table class="${tab?'records':''}"><thead><tr>${cols.map((s,i)=>`<th class="${!tab&&i===3?'right':''}">${s}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div><p hidden id="noResults" class="empty">${t('No hay coincidencias','No matches')}</p>`
 document.querySelectorAll('.lookup').forEach(b=>b.onclick=()=>market(b.dataset.asset))
 document.querySelectorAll('.expand').forEach(btn=>{
  let tr=btn.closest('tr')
  tr.style.cursor='pointer'
  tr.onclick=()=>{let open=tr.nextElementSibling.hidden;tr.nextElementSibling.hidden=!open;btn.classList.toggle('expanded',open);btn.setAttribute('aria-expanded',open)}
 })
}
function dialog(html){
 $('body').innerHTML=html
 $('modal').showModal()
}
function method(){
 dialog(`<h2>${t('Cómo leer la auditoría','Reading the audit')}</h2>
 <p>${t('A y B son registros de la misma cartera. Abre una diferencia para ver las filas que la originan.','A and B describe the same portfolio. Open a discrepancy to inspect its source rows.')}</p>
 <p>${t('La rentabilidad ponderada por tiempo (TWR) separa el efecto de depósitos y retiros al cierre. Las líneas unen los cierres disponibles desde el saldo inicial.','Time-weighted return (TWR) accounts for end-of-day deposits and withdrawals. Lines connect available valuations starting at the opening balance.')}</p>
 <p>${t('El impacto es B menos A en puntos porcentuales (pp). Cada fila sustituye los movimientos de A por los de B por fecha y activo. El reparto depende del orden.','Impact is B minus A in percentage points (pp). Each row replaces A with B for one date and asset. Attribution depends on replacement order.')}</p>
 <p>${t('La IA extrae datos solo de PDF con autorización. Python verifica los importes y, para PDF, los saldos finales. Los errores pueden compensarse entre sí.','AI extracts PDF data only with consent. Python checks trade amounts and, for PDFs, closing balances. Errors can cancel out.')}</p>
 <a href="https://github.com/EliaquimTek/Hon/blob/main/EVALUATION.md" target="_blank" rel="noopener">${t('Ver evaluación completa','Read full evaluation')}</a>`)
}
async function get(url,options){
 const r=await fetch(url,options)
 if(r.status===413)throw Error(t('Máximo 8 MB en total.','8 MB total limit.'))
 if(!r.headers.get('content-type')?.includes('json'))throw Error(t('Revisa los archivos y el servidor.','Check files and server.'))
 const result=await r.json()
 if(!r.ok)throw Error(result.error)
 return result
}
async function load(key){
 try{
  data=await get(hosted?'assets/'+key+'.json':'/api/demo/'+key)
  demo=key;tab=0;gapMode=false;$('modal').close();render()
 }catch(e){$('status').textContent=e.message}
}
function choose(){
 dialog(`<h2>${t('Explorar ejemplos','Explore examples')}</h2>${Object.entries(labels()).map(([k,s])=>`<button class="option" data-key="${k}">${icon('chart')} ${s}</button>`).join('')}
 ${hosted?`<p>${t('Para usar tus archivos, ejecuta Hon en tu equipo.','Run Hon locally to use your files.')}</p><a href="https://github.com/EliaquimTek/Hon">GitHub</a>`:`<button id="upload" class="option">${icon('plus')} ${t('Comparar mis archivos','Compare my files')}</button>`}`)
 document.querySelectorAll('[data-key]').forEach(b=>b.onclick=()=>load(b.dataset.key))
 if(!hosted)$('upload').onclick=upload
}
function upload(){
 dialog(`<h2>${t('Comparar mis archivos','Compare my files')}</h2>
 <p>${t('Una moneda, mismo periodo y saldo inicial. Hasta 8 MB en total. Plantillas','One currency, same dates and starting balance. 8 MB total. Templates')} · <a href="/examples/a.csv">A</a> · <a href="/examples/b.csv">B</a> · <a href="/examples/mercado.json">JSON</a></p>
 <form id="files">${['a','b'].map(k=>`<label>${t('Registro','Record')} ${k.toUpperCase()} · CSV, Excel, PDF<input required type="file" name="${k}" accept=".csv,.xls,.xlsx,.pdf"></label>`).join('')}
 <label>${t('Capital y precios','Capital and prices')} · JSON<input required type="file" name="market" accept=".json"></label>
 <label id="consent" hidden><input name="consent" value="yes" type="checkbox"> ${t('Autorizo enviar el texto completo de los PDF a NVIDIA. Puede generar cargos. Requiere NVIDIA_API_KEY en el servidor local.','Send full PDF text to NVIDIA. Charges may apply. Requires NVIDIA_API_KEY on the local server.')}</label>
 <p id="error" class="error" role="alert"></p><button class="primary" id="submit">${t('Comparar','Compare')}</button></form>`)
 const form=$('files')
 form.onchange=()=>{
  const pdf=[...form.querySelectorAll('[type=file]')].some(f=>f.value.toLowerCase().endsWith('.pdf'))
  $('consent').hidden=!pdf;form.elements.consent.required=pdf;form.elements.consent.checked=pdf&&form.elements.consent.checked
 }
 form.onsubmit=async e=>{
  e.preventDefault()
  const submit=$('submit'),error=$('error')
  submit.disabled=true;submit.textContent=t('Procesando…','Processing…')
  try{
   const result=await get('/api/audit',{method:'POST',headers:{'X-Hon':'local'},body:new FormData(form)})
   if(form.isConnected&&$('modal').open){data=result;demo=null;tab=0;gapMode=false;$('modal').close();render()}
  }catch(ex){error.textContent=ex.message}
  finally{submit.disabled=false;submit.textContent=t('Comparar','Compare')}
 }
}
$('modal').onclose=()=>{$('body').replaceChildren()}
$('close').onclick=()=>$('modal').close()
$('dashboard').onclick=()=>{tab=0;render()}
$('method').onclick=$('info').onclick=method
$('new').onclick=choose
$('print').onclick=()=>window.print()
$('lang').onclick=()=>{en=!en;render()}
window.addEventListener('resize',graph)
render()
load('month')

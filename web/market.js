// External prices stay separate from the reconciliation inputs.
function market(symbol='NVDA'){
 dialog(`<h2>${t('Cierres de mercado','Market closes')}</h2>
 <p>${t('Consulta acciones y ETF de EE. UU. en USD. Solo se envían el símbolo y el periodo.','Look up US stocks and ETFs in USD. Only the symbol and period are sent.')}</p>
 <form id="lookup"><label>${t('Símbolo','Ticker')}<input name="symbol" value="${esc(symbol)}" maxlength="12" required></label>
 <label>${t('Periodo','Period')}<select name="period"><option value="1mo">${t('1 mes','1 month')}</option><option value="3mo">${t('3 meses','3 months')}</option><option value="1y">${t('1 año','1 year')}</option></select></label>
 <button class="primary">${t('Consultar','Look up')}</button></form>
 <div id="quotes" aria-live="polite"></div>
 <p class="note">Yahoo Finance · ${t('Solo referencia. Se excluye el día en curso. Los precios pueden reflejar desdoblamientos. La consulta no cambia tu auditoría.','Reference only. Today is excluded. Prices may reflect stock splits. This lookup leaves the audit unchanged.')}</p>`)
 if(hosted){
  $('lookup').elements.period.parentElement.hidden=true
  $('lookup').querySelector('button').textContent=t('Ver fuente','View source')
 }
 const form=$('lookup'), out=$('quotes'), button=form.querySelector('button')
 form.oninput=()=>{out.textContent=''}
 form.onsubmit=async e=>{
  e.preventDefault()
  const fields=new FormData(form), ticker=fields.get('symbol').trim().toUpperCase()
  if(!/^[A-Z][A-Z0-9-]{0,11}$/.test(ticker)){out.textContent=t('Revisa el símbolo.','Check the ticker.');return}
  if(hosted){
   out.innerHTML=`<p><a target="_blank" rel="noopener" href="https://finance.yahoo.com/quote/${ticker}/history/">${t('Ver historial de','View history for')} ${ticker} · Yahoo Finance</a></p><p>${t('La gráfica por periodo está en la versión local.','Use the local version to chart a date range.')}</p>`
   return
  }
  button.disabled=true
  out.textContent=t('Consultando Yahoo Finance…','Looking up Yahoo Finance…')
  try{
   const result=await get('/api/market',{method:'POST',headers:{'X-Hon':'local'},body:fields})
   if(fields.get('symbol')!==form.elements.symbol.value || fields.get('period')!==form.elements.period.value)return
   const p=result.prices,values=p.map(v=>+v[1]),min=Math.min(...values),max=Math.max(...values)
   const delta=(values.at(-1)/values[0]-1)*100
   const xy=values.map((v,i)=>[6+428*i/(p.length-1||1),111-(v-min)*99/(max-min||1)])
   out.innerHTML=`<section class="quote"><div class="row"><b>${esc(result.symbol)} · ${esc(result.exchange)}</b><a target="_blank" rel="noopener" href="${esc(result.url)}">Yahoo Finance</a></div>
   <h2>$${fmt(values.at(-1),4)} USD <small class="${delta<0?'down':'up'}">${signed(delta,2)}%</small></h2>
   <svg viewBox="0 0 440 120" width="100%" role="img" aria-label="${t('Cierres históricos','Historical closes')}"><polyline fill="none" stroke="#5746e8" stroke-width="3" points="${xy.join(' ')}"/><circle cx="${xy.at(-1)[0]}" cy="${xy.at(-1)[1]}" r="5" fill="#5746e8"/></svg>
   <div class="row note"><span>${day(p[0][0])}</span><span>${day(p.at(-1)[0])}</span></div>
   <details><summary>${p.length} ${t('cierres diarios','daily closes')}</summary><div class="history">${p.slice().reverse().map(([d,v])=>`<div class="row"><span>${day(d)}</span><b>$${fmt(v)}</b></div>`).join('')}</div></details></section>`
  }catch(ex){out.textContent=ex.message}
  finally{button.disabled=false}
 }
}
function evidence(rows,j){
 return `<section><b>${'AB'[j]} · ${esc(data.names[j])}</b>${rows.map(r=>`<p>${esc(r.id_origen.replace('fila_',t('Fila ','Row ')))} · ${type(r.tipo)}${r.precio!=null?' · '+esc(r.cantidad)+' × '+esc(r.precio):''}</p><div>${t('Importe','Amount')} <b>${esc(r.importe)} ${esc(r.moneda)}</b>${['compra','venta'].includes(r.tipo)?' · '+t('Comisión ','Fee ')+'<b>'+esc(r.comision)+'</b>':''}</div>`).join('')||`<p>${t('Sin movimiento','No transaction')}</p>`}</section>`
}
function filterList(){
 const value=$('search').value.trim().toLowerCase()
 let total=0
 for(let r of document.querySelectorAll('tbody tr:not(.detail)')){
  const visible=r.textContent.toLowerCase().includes(value)
  r.hidden=!visible
  if(visible)total++
  const btn=r.querySelector('button')
  if(btn)r.nextElementSibling.hidden=!visible||btn.getAttribute('aria-expanded')!=='true'
 }
 $('noResults').hidden=total!==0
}

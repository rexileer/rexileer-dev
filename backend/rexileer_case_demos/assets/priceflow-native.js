/* Offline example. Synthetic rows only; no file reading, storage or external connectors. */
(() => {
  'use strict';
  const alternatives = Object.freeze({'BR-0250':250,'BR-1000':1000});
  const fixture = Object.freeze([
    Object.freeze({row:2, name:'ethiopia', quantity:4, price:185000, sku:'ET-1000', grams:1000}),
    Object.freeze({row:3, name:'brazil', quantity:6, price:53000, sku:null, grams:null}),
    Object.freeze({row:4, name:'kenya', quantity:3, price:62000, sku:'KE-0250', grams:250}),
  ]);
  const copy = {
    ru: {
      original:['Эфиопия 1 кг','Бразилия','Кения 250 г'],
      products:{ethiopia:'Эфиопия',brazil:'Бразилия',kenya:'Кения'},
      csv:['Строка CSV','Товар','Шт.','Цена, ₽','Артикул','Каталог','Фасовка','Сумма, ₽','Сопоставление'],
      zero:'2 из 3 строк сопоставлены',done:'3 из 3 строк сопоставлены',
      prompt:'Выберите фасовку, чтобы получить итог и открыть выгрузку.',
      ready:'Выбрана фасовка {pack}. Все строки сопоставлены. Итого: {total}.',
      reset:'Выбор сброшен. Выберите фасовку, чтобы показать итог и выгрузить CSV.',
      exported:'CSV подготовлен в браузере.',
      error:'Не удалось подготовить CSV. Выбор фасовки сохранён; попробуйте скачать снова.',
      auto:'По названию и весу',manual:'Вручную',kg:'кг',g:'г',decimal:','
    },
    en: {
      original:['Ethiopia 1 kg','Brazil','Kenya 250 g'],
      products:{ethiopia:'Ethiopia',brazil:'Brazil',kenya:'Kenya'},
      csv:['CSV row','Original name','Units','Unit price (RUB)','SKU','Catalog name','Pack size','Subtotal (RUB)','Match'],
      zero:'2 of 3 rows matched',done:'All 3 rows matched',
      prompt:'Choose a pack size to see the total and enable the CSV export.',
      ready:'Selected {pack}. All rows matched. Total: {total}.',
      reset:'Selection cleared. Choose a pack size to see the total and download the CSV.',
      exported:'CSV prepared in your browser.',
      error:'Could not prepare the CSV. Your selection is unchanged; try downloading again.',
      auto:'By name and weight',manual:'Manual',kg:'kg',g:'g',decimal:'.'
    }
  };
  const labels = lang => lang==='en'?copy.en:copy.ru;
  const total = fixture.reduce((sum,row)=>sum+row.quantity*row.price,0);
  const known = sku => Object.hasOwn(alternatives,sku);
  const measure = (grams,c) => grams===1000 ? '1 '+c.kg : grams+' '+c.g;
  const money = (minor,c) => (minor/100).toFixed(2).replace('.',c.decimal);
  function rowsFor(lang,sku) {
    if(!known(sku)) return null;
    const c=labels(lang);
    return fixture.map((row,index)=>({
      line:row.row,original:c.original[index],quantity:row.quantity,price:row.price,
      sku:row.sku||sku,name:c.products[row.name],pack:measure(row.grams||alternatives[sku],c),
      subtotal:row.quantity*row.price,method:row.sku?c.auto:c.manual
    }));
  }
  function csvEscaped(value) {
    const s=String(value);
    const safe=/^[\t\r\n]|^\s*[=+@-]/.test(s) ? "'"+s : s;
    return '"'+safe.replaceAll('"','""')+'"';
  }
  function makeCsv(lang,sku) {
    const rows=rowsFor(lang,sku);
    if(!rows) return null;
    const c=labels(lang);
    const data=rows.map(r=>[
      r.line,r.original,r.quantity,money(r.price,c),r.sku,r.name,r.pack,money(r.subtotal,c),r.method
    ]);
    return '\uFEFF'+[c.csv,...data].map(line=>line.map(csvEscaped).join(';')).join('\r\n')+'\r\n';
  }
  if(typeof module!=='undefined') module.exports={rowsFor,makeCsv,total,csvEscaped};
  if(typeof document==='undefined') return;

  const init=root=>{
    const pick=selector=>root.querySelector('[data-pf-'+selector+']');
    const lang=root.getAttribute('lang')==='en'?'en':'ru';
    const c=labels(lang);
    const moneyUI=new Intl.NumberFormat(lang,{style:'currency',currency:'RUB',currencyDisplay:lang==='en'?'code':'symbol',maximumFractionDigits:0});
    const price=minor=>moneyUI.format(minor/100);
    const inputs=[...root.querySelectorAll('[data-pf-pack]')];
    const fields=Object.fromEntries(['source','original','sku','row-subtotal','total','status','report','trace','choices','download','reset'].map(key=>[key,pick(key)]));
    let selected=null;

    function announce(text, error = false) {
      root.toggleAttribute('data-pf-error', error);
      if(fields.report.textContent!==text) fields.report.textContent=text;
    }
    function render(cleared = false) {
      const row=rowsFor(lang,selected)?.[1];
      root.setAttribute('data-pf-state',row?'ready':'pending');
      for(const field of inputs) field.checked=field.value===selected;
      fields.source.textContent=fields.original.textContent=c.original[1];
      fields.status.textContent=row?c.done:c.zero;
      fields.sku.textContent=row?row.sku+' · '+row.pack:'—';
      fields.trace.hidden=!row;
      fields['row-subtotal'].textContent=row?price(row.subtotal):'—';
      fields.total.textContent=row?price(total):'—';
      fields.download.disabled=!row;
      fields.reset.disabled=!row;
      announce(row ? c.ready.replace('{pack}', row.pack).replace('{total}', price(total)) : cleared ? c.reset : c.prompt);
    }
    for(const input of inputs) input.addEventListener('change',()=>{
      if(!input.checked||!known(input.value)) return;
      selected=input.value;
      render();
    });
    fields.reset.addEventListener('click',()=>{
      selected=null;
      render(true);
      const first = inputs[0];
      first?.focus({preventScroll:true});
      // Return the focused choice to the visible area, respecting the host's
      // scroll padding for its fixed header and never animating focus movement.
      first?.scrollIntoView({block:'nearest',behavior:'instant'});
    });
    fields.download.addEventListener('click',()=>{
      const content=makeCsv(lang,selected);
      if(!content) return;
      let url;
      let anchor;
      try {
        url=URL.createObjectURL(new Blob([content],{type:'text/csv;charset=utf-8'}));
        anchor=document.createElement('a');
        anchor.download='priceflow-demo.csv';
        anchor.href=url;
        document.body.append(anchor);
        anchor.click();
        announce(c.exported);
      } catch {
        announce(c.error, true);
      } finally {
        if(anchor?.parentElement) anchor.remove();
        if(url) window.setTimeout(()=>URL.revokeObjectURL(url),10000);
      }
    });
    fields.choices.disabled=false;
    render();
  };
  document.querySelectorAll('[data-pf-demo]').forEach(init);
})();

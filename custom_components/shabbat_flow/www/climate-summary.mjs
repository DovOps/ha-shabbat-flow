// Summary values come from the same retained-evidence projection as the PDF.
export function renderClimateSummary(summary,{node,t,lang,compact=false}){
 const root=node('section',undefined,'climate-summary'),w=k=>t('cs_'+k),label=v=>typeof v==='object'?(v?.[lang()]??Object.values(v??{})[0]??'—'):String(v??'—');
 const n=v=>Number.isFinite(v)?v.toFixed(1):'—',range=s=>s?.valid?`‎${n(s.minimum)}–${n(s.maximum)}‎`:'—';
 root.append(node('h2',w('title')));
 if(!summary){root.append(node('p',w('missing')));return root;}
 root.append(node('p',w('hint'),'hint'));
 if(summary.partial)root.append(node('p',w('partial'),'hint'));
 const outside=summary.outdoor?.temperature;
 root.append(node('h3',w('outdoor')),node('p',`${w('range')}: ${range(outside)} °C · ${w('mean')}: ${n(outside?.mean)} °C · ${w('latest')}: ${n(outside?.latest)} °C · ${w('samples')}: ${outside?.valid??0}/${outside?.expected??0}`),node('p',summary.outdoor?.source?`${w('weather')}: ${summary.outdoor.source.name??summary.outdoor.source.entity_id}`:w('no_outdoor'),'hint'));
 const wrap=node('div',undefined,'climate-summary-scroll'),table=node('table'),thead=node('thead'),head=node('tr');
 for(const k of ['room','scope','range','mean','latest','samples']){const th=node('th',w(k));th.scope='col';head.append(th);}thead.append(head);table.append(thead);const body=node('tbody');
 for(const source of summary.rows){const row=node('tr'),room=node('th');room.scope='row';room.append(node('span',source.rooms.map(label).join(' / ')),node('small',`${w(source.kind)} · ${source.name}`));row.append(room);
  for(const value of [w(source.scope),range(source.temperature),n(source.temperature.mean),n(source.temperature.latest),`${source.temperature.valid}/${source.temperature.expected}`])row.append(node('td',value));body.append(row);
 }table.append(body);wrap.append(table);root.append(wrap);
 if(!summary.rows.length)root.append(node('p',w('missing')));
 if(summary.missing_rooms.length)root.append(node('p',w('missing_rooms')+': '+summary.missing_rooms.map(label).join(', '),'hint'));
 if(summary.truncated)root.append(node('p',w('truncated'),'hint'));
 if(!compact){
  const policies=summary.rows.filter(s=>s.policy);
  if(policies.length){root.append(node('h3',w('policies')),node('p',w('policy_hint'),'hint'));
   for(const source of policies){const p=source.policy,card=node('div',undefined,'climate-policy-summary');card.append(node('h4',source.rooms.map(label).join(' / ')));
    const start=Number.isFinite(p.target)?[...(p.direction!=='cool'?[`${w('heat_below')} ${n(p.target-p.start_delta)} °C`]:[]),...(p.direction!=='heat'?[`${w('cool_above')} ${n(p.target+p.start_delta)} °C`]:[])].join(' · '):w('missing');
    card.append(node('p',`${w('target')}: ${n(p.target)} °C (${w(p.target_source)}) · ${start}`),node('p',`${w('start_delta')}: ${n(p.start_delta)} °C · ${w('stop_delta')}: ${n(p.stop_delta)} °C · ${w('minimum_on')}: ${p.minimum_on} ${w('minutes')} · ${w('minimum_off')}: ${p.minimum_off} ${w('minutes')}`));root.append(card);
   }
  }
 }
 return root;
}

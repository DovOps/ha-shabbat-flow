import {request} from './transport.mjs';
export const commonAreaWords={
 en:{title:'Common-area lighting for this plan',help:'Review hallways, bathrooms and shared rooms. These choices apply to the whole weekly plan. Including lighting uses its configured times; it does not turn anything on now. A/C and fans keep their separate choices.',include:'Include scheduled lighting',leave:'Leave lighting unchanged',mixed:'Some lights are left unchanged',needs:'Needs lighting times',setup_needed:'Finish room setup',main:'Main lights',night:'Night / bookshelf lights',none:'None mapped',timed:'Timing rules in this draft',untimed:'No timing rules in this draft',uses:'Actual actions depend on home, room-use and meal choices. Check Preview after changes.',setup:'Open room setup (new tab)',setup_help:'Your draft stays open here. Save room setup in the other tab, then apply its lighting here.',apply:'Apply this room’s saved lighting',applying:'Applying…',applied:'Lighting updated. Preview again to see what will run.',error:'Could not apply lighting. Check the saved room setup and mappings, then try again. Existing draft choices were preserved.',stale:'The draft changed while lighting was loading. Apply again to use the latest draft.',loading:'Loading house areas…',offline:'Could not load house areas. Showing rooms already in this draft.',empty:'No common areas configured yet.',included:'Included where scheduled',excluded:'Lighting left unchanged',summary:'Common-area lighting choices'},
 he:{title:'תאורת אזורים משותפים בתוכנית זו',help:'בדקו מסדרונות, חדרי רחצה וחדרים משותפים. הבחירות חלות על כל התוכנית השבועית. הכללת תאורה משתמשת בזמנים שהוגדרו ואינה מפעילה דבר עכשיו. בחירות המזגנים והמאווררים נשארות נפרדות.',include:'כלול תאורה מתוזמנת',leave:'השאר תאורה ללא שינוי',mixed:'חלק מהאורות נשארים ללא שינוי',needs:'נדרשים זמני תאורה',setup_needed:'השלימו את הגדרת החדר',main:'תאורה ראשית',night:'תאורת לילה / מדפים',none:'לא משויכים אורות',timed:'כללי תזמון בטיוטה זו',untimed:'אין כללי תזמון בטיוטה זו',uses:'הפעולות בפועל תלויות בשהייה בבית, בשימוש בחדרים ובארוחות. בדקו את התצוגה לאחר שינויים.',setup:'פתיחת הגדרת החדר (לשונית חדשה)',setup_help:'הטיוטה נשארת פתוחה כאן. שמרו את הגדרת החדר בלשונית השנייה, ואז החילו כאן את התאורה שלו.',apply:'החל את הגדרות התאורה השמורות של חדר זה',applying:'מחיל…',applied:'התאורה עודכנה. הציגו שוב את התוכנית כדי לראות מה יפעל.',error:'לא ניתן להחיל את התאורה. בדקו את הגדרת החדר והשיוכים השמורים ונסו שוב. הבחירות בטיוטה נשמרו.',stale:'הטיוטה השתנתה בזמן טעינת התאורה. החילו שוב כדי להשתמש בטיוטה העדכנית.',loading:'טוען את אזורי הבית…',offline:'לא ניתן לטעון את אזורי הבית. מוצגים החדרים שכבר קיימים בטיוטה.',empty:'עדיין לא הוגדרו אזורים משותפים.',included:'כלול בזמנים שתוזמנו',excluded:'התאורה נשארת ללא שינוי',summary:'בחירות תאורה לאזורים משותפים'}
};
const light=l=>['main_lights','night_lights'].includes(l.display?.role)&&l.kind==='binary';
export function commonAreas(bundle,catalog=[]){
 const result=new Map(catalog.map(a=>[a.room,{...a,lights:a.lights??[]}]));
 for(const [id,l] of Object.entries(bundle.config.loads))if(light(l)&&['common','hallway','bathroom'].includes(l.display.area_type)){
  const room=l.display.room;if(!result.has(room))result.set(room,{room,name:bundle.config.rooms[room]?.[bundle.plan.language]??room,ready:true,lights:[]});
  const a=result.get(room);if(!a.lights.some(v=>v.id===id))a.lights=[...a.lights,{id,name:l.label[bundle.plan.language],role:l.display.role}];
 }
 return [...result.values()].map(a=>{
  const ids=Object.entries(bundle.config.loads).filter(([id,l])=>light(l)&&l.display.room===a.room).map(([id])=>id);
  const excluded=ids.filter(id=>bundle.config.loads[id].lighting_disabled||bundle.plan.flex?.overrides.some(o=>o.load===id&&o.mode==='unchanged'));
  const timed=id=>Object.values(bundle.config.groups).some(g=>g.rules.some(r=>r.targets.includes(id)&&(!r.active_windows||r.active_windows.length)))||bundle.plan.flex?.windows.some(w=>w.targets.includes(id));
  return {...a,ids,mode:ids.length&&excluded.length===ids.length?'leave':excluded.length?'mixed':'include',timed:ids.filter(timed)};
 });
}
export function setCommonLighting(bundle,room,include){
 const next=structuredClone(bundle),ids=Object.entries(next.config.loads).filter(([id,l])=>light(l)&&l.display.room===room).map(([id])=>id);
 if(!ids.length)throw Error('invalid_mapping');
 const physical=new Set(ids.map(id=>next.config.loads[id].physical_id));
 for(const [id,l] of Object.entries(next.config.loads))if(light(l)&&physical.has(l.physical_id)){if(include)delete l.lighting_disabled;else l.lighting_disabled=true;}
 if(include&&next.plan.flex)next.plan.flex.overrides=next.plan.flex.overrides.filter(o=>!ids.includes(o.load)||o.mode!=='unchanged');
 return next;
}
export function renderCommonAreas({bundle,catalog=[],loaded=true,node,lang,getBundle,onChange,send=async body=>{const r=await request('/api/v2/household_plan',{method:'POST',body:JSON.stringify(body)});const v=await r.json();if(!r.ok)throw Error(v.error);return v;}}){
 const t=commonAreaWords[lang()],root=node('section',undefined,'card common-areas');root.append(node('h2',t.title),node('p',t.help,'hint'));
 if(!loaded)root.append(node('p',t.offline,'hint'));
 const areas=commonAreas(bundle,catalog);if(!areas.length)root.append(node('p',t.empty));
 for(const a of areas){
  const box=node('fieldset',undefined,'room-tile'),heading=node('legend',a.name);box.append(heading);
  const status=!a.ready?t.setup_needed:!a.timed.length?t.needs:a.mode==='leave'?t.excluded:t.included;
  box.append(node('strong',status));
  for(const [role,key] of [['main_lights','main'],['night_lights','night']]){const lights=a.lights.filter(l=>l.role===role);box.append(node('p',`${t[key]}: ${lights.map(l=>l.name).join(', ')||t.none}`));if(lights.length)box.append(node('small',lights.some(l=>a.timed.includes(l.id))?t.timed:t.untimed,'hint'));}
  const label=node('label',undefined,'field'),select=node('select');label.append(node('span',t.summary));
  for(const [v,text]of [['include',t.include],['leave',t.leave],...(a.mode==='mixed'?[['mixed',t.mixed]]:[])]){const o=node('option',text);o.value=v;select.append(o);}select.value=a.mode;select.disabled=!a.ids.length;
  select.onchange=()=>{if(select.value!=='mixed')onChange(setCommonLighting(getBundle(),a.room,select.value==='include'));};label.append(select);box.append(label,node('p',t.uses,'hint'));
  if(a.area){const link=node('a',t.setup);link.href='/shabbat-flow?setup_room='+encodeURIComponent(a.area);link.target='_blank';link.rel='noopener';box.append(link,node('p',t.setup_help,'hint'));
   const apply=node('button',t.apply),feedback=node('p',undefined,'hint');apply.type='button';feedback.setAttribute('role','status');
   apply.onclick=async()=>{const original=getBundle(),signature=JSON.stringify(original);apply.disabled=true;apply.textContent=t.applying;try{const response=await send({op:'apply_common_lighting',area:a.area,bundle:structuredClone(original)});if(getBundle()!==original||JSON.stringify(getBundle())!==signature){feedback.textContent=t.stale;return;}onChange(response.bundle,response.common_areas);feedback.textContent=t.applied;}catch{feedback.textContent=t.error;}finally{apply.disabled=false;apply.textContent=t.apply;}};
   box.append(apply,feedback);
  }root.append(box);
 }return root;
}

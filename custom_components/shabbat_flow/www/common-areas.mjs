import {temporaryWords,usageSummary} from './temporary-usage.mjs';
import {request} from './transport.mjs';
export const commonAreaWords={
 en:{bathroom:'Bathrooms',hallway:'Hallways',common:'Common areas',attention:'Need attention',total:'Areas',filter:'Show only areas needing attention',clear:'No areas need attention in this group. Clear the filter to see all areas.',partial:'Some lights need timing',enough:'No areas need attention. Expand a group to review its lighting.',title:'Common-area lighting for this plan',help:'Review hallways, bathrooms and shared rooms. These choices apply to the whole weekly plan. Including lighting uses its configured times; it does not turn anything on now. A/C and fans keep their separate choices.',include:'Include scheduled lighting',leave:'Leave lighting unchanged',mixed:'Some lights are left unchanged',needs:'Needs lighting times',setup_needed:'Finish room setup',main:'Main lights',night:'Night / bookshelf lights',none:'None mapped',timed:'Timing rules in this draft',untimed:'No timing rules in this draft',uses:'Actual actions depend on home, room-use and meal choices. Check Preview after changes.',setup:'Open room setup (new tab)',setup_help:'Your draft stays open here. Save room setup in the other tab, then apply its lighting here.',apply:'Apply this room’s saved lighting',applying:'Applying…',applied:'Lighting updated. Preview again to see what will run.',error:'Could not apply lighting. Check the saved room setup and mappings, then try again. Existing draft choices were preserved.',stale:'The draft changed while lighting was loading. Apply again to use the latest draft.',loading:'Loading house areas…',offline:'Could not load house areas. Showing rooms already in this draft.',empty:'No common areas configured yet.',included:'Included where scheduled',excluded:'Lighting left unchanged',summary:'Common-area lighting choices'},
 he:{bathroom:'חדרי רחצה',hallway:'מסדרונות',common:'אזורים משותפים',attention:'דורשים טיפול',total:'אזורים',filter:'הצג רק אזורים הדורשים טיפול',clear:'אין אזורים הדורשים טיפול בקבוצה זו. בטלו את הסינון כדי לראות את כולם.',partial:'לחלק מהאורות נדרשים זמנים',enough:'אין אזורים הדורשים טיפול. פתחו קבוצה לבדיקת התאורה שלה.',title:'תאורת אזורים משותפים בתוכנית זו',help:'בדקו מסדרונות, חדרי רחצה וחדרים משותפים. הבחירות חלות על כל התוכנית השבועית. הכללת תאורה משתמשת בזמנים שהוגדרו ואינה מפעילה דבר עכשיו. בחירות המזגנים והמאווררים נשארות נפרדות.',include:'כלול תאורה מתוזמנת',leave:'השאר תאורה ללא שינוי',mixed:'חלק מהאורות נשארים ללא שינוי',needs:'נדרשים זמני תאורה',setup_needed:'השלימו את הגדרת החדר',main:'תאורה ראשית',night:'תאורת לילה / מדפים',none:'לא משויכים אורות',timed:'כללי תזמון בטיוטה זו',untimed:'אין כללי תזמון בטיוטה זו',uses:'הפעולות בפועל תלויות בשהייה בבית, בשימוש בחדרים ובארוחות. בדקו את התצוגה לאחר שינויים.',setup:'פתיחת הגדרת החדר (לשונית חדשה)',setup_help:'הטיוטה נשארת פתוחה כאן. שמרו את הגדרת החדר בלשונית השנייה, ואז החילו כאן את התאורה שלו.',apply:'החל את הגדרות התאורה השמורות של חדר זה',applying:'מחיל…',applied:'התאורה עודכנה. הציגו שוב את התוכנית כדי לראות מה יפעל.',error:'לא ניתן להחיל את התאורה. בדקו את הגדרת החדר והשיוכים השמורים ונסו שוב. הבחירות בטיוטה נשמרו.',stale:'הטיוטה השתנתה בזמן טעינת התאורה. החילו שוב כדי להשתמש בטיוטה העדכנית.',loading:'טוען את אזורי הבית…',offline:'לא ניתן לטעון את אזורי הבית. מוצגים החדרים שכבר קיימים בטיוטה.',empty:'עדיין לא הוגדרו אזורים משותפים.',included:'כלול בזמנים שתוזמנו',excluded:'התאורה נשארת ללא שינוי',summary:'בחירות תאורה לאזורים משותפים'}
};
const light=l=>['main_lights','night_lights'].includes(l.display?.role)&&l.kind==='binary';
export function commonAreas(bundle,catalog=[]){
 const result=new Map(catalog.map(a=>[a.room,{...a,lights:a.lights??[]}]));
 for(const [id,l] of Object.entries(bundle.config.loads))if(light(l)&&['common','hallway','bathroom'].includes(l.display.area_type)){
  const room=l.display.room;if(!result.has(room))result.set(room,{room,name:bundle.config.rooms[room]?.[bundle.plan.language]??room,ready:true,category:l.display.area_type,lights:[]});
  const a=result.get(room);if(!a.lights.some(v=>v.id===id))a.lights=[...a.lights,{id,name:l.label[bundle.plan.language],role:l.display.role}];
 }
 return [...result.values()].map(a=>{
  const ids=Object.entries(bundle.config.loads).filter(([id,l])=>light(l)&&l.display.room===a.room).map(([id])=>id);
  const excluded=ids.filter(id=>bundle.config.loads[id].lighting_disabled||bundle.plan.flex?.overrides.some(o=>o.load===id&&o.mode==='unchanged'));
  const timed=id=>Object.values(bundle.config.groups).some(g=>g.rules.some(r=>r.targets.includes(id)&&(!r.active_windows||r.active_windows.length)))||bundle.plan.flex?.windows.some(w=>w.targets.includes(id));
  const mode=ids.length&&excluded.length===ids.length?'leave':excluded.length?'mixed':'include',timedIds=ids.filter(timed);
  const category=a.category??Object.values(bundle.config.loads).find(l=>light(l)&&l.display.room===a.room)?.display.area_type;
  const missing=a.lights.some(l=>!excluded.includes(l.id)&&!timedIds.includes(l.id));
  return {...a,category:['bathroom','hallway'].includes(category)?category:'common',ids,mode,timed:timedIds,attention:mode!=='leave'&&(!a.ready||missing)};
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
export function renderCommonAreas({onTemporary,bundle,catalog=[],loaded=true,viewState={},node,lang,getBundle,onChange,send=async body=>{const r=await request('/api/v2/household_plan',{method:'POST',body:JSON.stringify(body)});const v=await r.json();if(!r.ok)throw Error(v.error);return v;}}){
 const t=commonAreaWords[lang()],root=node('section',undefined,'card common-areas');root.append(node('h2',t.title),node('p',t.help,'hint'));
 if(!loaded)root.append(node('p',t.offline,'hint'));
 const areas=commonAreas(bundle,catalog);if(!areas.length)root.append(node('p',t.empty));
 const attention=areas.filter(a=>a.attention).length;
 if(viewState.onlyAttention===undefined)viewState.onlyAttention=attention>0;
 viewState.open??={};
 const filterLabel=node('label',undefined,'common-filter'),filter=node('input');filter.type='checkbox';filter.checked=viewState.onlyAttention;filterLabel.append(filter,node('span',t.filter));root.append(filterLabel);
 if(!attention)root.append(node('p',t.enough,'hint'));
 const groups=node('div');root.append(groups);
 const draw=()=>{
 for(const category of ['bathroom','hallway','common']){
  const members=areas.filter(a=>a.category===category);if(!members.length)continue;
  const count=members.filter(a=>a.attention).length,group=node('details',undefined,'common-area-group');group.open=viewState.open[category]??count>0;
  group.ontoggle=()=>{viewState.open[category]=group.open;};
  group.append(node('summary',`${t[category]} · ${t.total}: ${members.length} · ${t.attention}: ${count}`));
  const shown=members.filter(a=>!viewState.onlyAttention||a.attention).sort((a,b)=>Number(b.attention)-Number(a.attention)||a.name.localeCompare(b.name,lang()));
  if(!shown.length)group.append(node('p',t.clear,'hint'));
 for(const a of shown){
  const box=node('fieldset',undefined,'room-tile'),heading=node('legend',a.name);box.append(heading);
  const status=a.mode==='leave'?t.excluded:!a.ready?t.setup_needed:a.attention?(a.timed.length?t.partial:t.needs):a.mode==='mixed'?t.mixed:t.included;
  const room=node('details',undefined,'common-area-room'),key='room:'+a.room;room.open=viewState.open[key]??a.attention;room.ontoggle=()=>{viewState.open[key]=room.open;};room.append(node('summary',`${a.name} — ${status}`));
  if(onTemporary&&bundle.config.rooms[a.room]){const action=node('button',temporaryWords[lang()].context);action.type='button';action.onclick=()=>onTemporary(a.room);room.append(action);for(const item of bundle.plan.temporary_usage??[])if(item.room===a.room)room.append(node('p',temporaryWords[lang()].sleeping+' · '+usageSummary(item,lang())));}
  box.append(node('strong',status));
  for(const [role,key] of [['main_lights','main'],['night_lights','night']]){const lights=a.lights.filter(l=>l.role===role);box.append(node('p',`${t[key]}: ${lights.map(l=>l.name).join(', ')||t.none}`));if(lights.length)box.append(node('small',lights.some(l=>a.timed.includes(l.id))?t.timed:t.untimed,'hint'));}
  const label=node('label',undefined,'field'),select=node('select');label.append(node('span',t.summary));
  for(const [v,text]of [['include',t.include],['leave',t.leave],...(a.mode==='mixed'?[['mixed',t.mixed]]:[])]){const o=node('option',text);o.value=v;select.append(o);}select.value=a.mode;select.disabled=!a.ids.length;
  select.onchange=()=>{if(select.value!=='mixed')onChange(setCommonLighting(getBundle(),a.room,select.value==='include'));};label.append(select);box.append(label,node('p',t.uses,'hint'));
  if(a.area){const link=node('a',t.setup);link.href='/shabbat-flow?setup_room='+encodeURIComponent(a.area);link.target='_blank';link.rel='noopener';box.append(link,node('p',t.setup_help,'hint'));
   const apply=node('button',t.apply),feedback=node('p',undefined,'hint');apply.type='button';feedback.setAttribute('role','status');
   apply.onclick=async()=>{const original=getBundle(),signature=JSON.stringify(original);apply.disabled=true;apply.textContent=t.applying;try{const response=await send({op:'apply_common_lighting',area:a.area,bundle:structuredClone(original)});if(getBundle()!==original||JSON.stringify(getBundle())!==signature){feedback.textContent=t.stale;return;}onChange(response.bundle,response.common_areas);feedback.textContent=t.applied;}catch{feedback.textContent=t.error;}finally{apply.disabled=false;apply.textContent=t.apply;}};
   box.append(apply,feedback);
  }room.append(box);group.append(room);
 }groups.append(group);
 }};
 filter.onchange=()=>{viewState.onlyAttention=filter.checked;groups.replaceChildren();draw();};draw();return root;
}

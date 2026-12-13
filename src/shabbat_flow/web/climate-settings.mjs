import {platformWords} from './outdoor-climate.mjs';
import {request} from './transport.mjs';
export const climateSettingsWords={
 en:{title:'A/C system settings',help:'Define physical outdoor systems once for the house. Choose this Shabbat’s direction on House setup. Existing drafts change only when you apply these settings in Plan. Armed schedules keep their frozen settings. No devices change here.',enabled:'Use saved A/C system setup',scope:'Outdoor-system arrangement',one_system:'All mapped A/Cs share one outdoor system',per_plan:'Configure outdoor groups in each plan',direction:'Temperature control direction',cool:'Cooling only',heat:'Heating only',auto:'Dynamic heating / cooling',conflict:'Scheduled requests in the opposite direction',align:'Use the selected system direction',suppress:'Skip conflicting requests',shared:'One shared system uses one fixed direction for the entire armed period. Each room keeps its own thermostat target, thresholds and timing. Includes mapped units left unchanged; unmapped units are not covered.',independent:'Dynamic is for independent units. Saved outdoor groups restrict their members to that group’s fixed direction. This default changes temperature policies; scheduled On/Off uses the plan’s outdoor policy or remembered mode.',save:'Save A/C settings',saved:'A/C settings saved. Existing drafts and armed schedules are unchanged.',error:'Unable to save or load A/C settings. Refresh Settings and try again.',stale:'Settings changed elsewhere. Refresh Settings before saving.',apply:'Apply A/C settings to this plan',apply_help:'Uses the saved direction for these dates when available, otherwise the instance default. Physical outdoor groups come from Settings; the one-system option includes all mapped A/Cs. Timing, lighting, room behavior and thresholds stay unchanged. Preview again afterward.',missing:'No instance A/C defaults are saved. Configure them in Settings first.',changed:'The draft changed while settings were loading. Apply again to your latest draft.',applied:'A/C settings applied to this draft. Generate Preview to review them.',settings:'Open A/C settings',effective:'Direction governed by shared outdoor system',loading:'Loading A/C settings…'},
 he:{title:'הגדרות מערכת המיזוג',help:'הגדירו את המערכות החיצוניות פעם אחת לבית. בחרו את הכיוון לשבת בהגדרות הבית. טיוטות קיימות משתנות רק בהחלה מפורשת מתוך התוכנית. תוכניות שנדרכו שומרות על ההגדרות שקובעו. אין כאן שינוי במכשירים.',enabled:'שימוש בהגדרות מערכת המיזוג השמורות',scope:'מבנה המערכות החיצוניות',one_system:'כל המזגנים המשויכים מחוברים לאותה יחידה חיצונית',per_plan:'הגדרת קבוצות חיצוניות בכל תוכנית',direction:'כיוון בקרת הטמפרטורה',cool:'קירור בלבד',heat:'חימום בלבד',auto:'חימום / קירור דינמיים',conflict:'בקשות מתוזמנות לכיוון הנגדי',align:'שימוש בכיוון שנבחר למערכת',suppress:'דילוג על בקשות סותרות',shared:'מערכת משותפת משתמשת בכיוון קבוע אחד לכל התקופה שנדרכה. לכל חדר נשארים יעד התרמוסטט, הספים והתזמון שלו. כולל יחידות משויכות שנשארות ללא שינוי; יחידות שאינן משויכות אינן מכוסות.',independent:'מצב דינמי מיועד ליחידות עצמאיות. הקבוצות החיצוניות השמורות מגבילות את היחידות לכיוון הקבוע שלהן. ברירת מחדל זו משנה מדיניות טמפרטורה; הפעלה וכיבוי מתוזמנים משתמשים במדיניות הקבוצה או במצב הזכור.',save:'שמירת הגדרות מיזוג',saved:'הגדרות המיזוג נשמרו. טיוטות קיימות ותוכניות שנדרכו לא השתנו.',error:'לא ניתן לשמור או לטעון הגדרות מיזוג. רעננו את ההגדרות ונסו שוב.',stale:'ההגדרות השתנו במקום אחר. רעננו לפני השמירה.',apply:'החלת הגדרות המיזוג על תוכנית זו',apply_help:'משתמש בכיוון שנשמר לתאריכים אלה, אם קיים, ואחרת בברירת המחדל של הבית. הקבוצות הפיזיות מגיעות מההגדרות; האפשרות למערכת אחת כוללת את כל המזגנים המשויכים. התזמון, התאורה, התנהגות החדרים והספים נשמרים. לאחר מכן הציגו תצוגה מקדימה חדשה.',missing:'לא נשמרו ברירות מחדל למיזוג. הגדירו אותן תחילה בהגדרות.',changed:'הטיוטה השתנתה בזמן טעינת ההגדרות. החילו שוב על הטיוטה העדכנית.',applied:'הגדרות המיזוג הוחלו על הטיוטה. הציגו תצוגה מקדימה לבדיקה.',settings:'פתיחת הגדרות המיזוג',effective:'הכיוון נקבע לפי המערכת החיצונית המשותפת',loading:'טוען הגדרות מיזוג…'}
};
Object.assign(climateSettingsWords.en,{invalid_systems:'Each system needs a name and at least one mapped indoor unit. A unit can belong to only one system.',groups:'Separate outdoor systems / independent units',topology:'Physical outdoor-system membership',topology_help:'Set this once for the house. Include units left unchanged in weekly plans. Weekly plans choose direction and participation, not physical membership. Units outside these groups are independent.',add_system:'Add outdoor system',remove_system:'Remove system',system_name:'System name',members:'Indoor units',missing_unit:'Mapped unit no longer available',empty_units:'Map A/C units in House setup first.'});
Object.assign(climateSettingsWords.he,{invalid_systems:'לכל מערכת נדרשים שם ולפחות יחידה פנימית משויכת אחת. יחידה יכולה להשתייך למערכת אחת בלבד.',groups:'מערכות חיצוניות נפרדות / יחידות עצמאיות',topology:'שיוך פיזי למערכות חיצוניות',topology_help:'הגדירו פעם אחת לבית. כללו גם יחידות שנשארות ללא שינוי בתוכניות שבועיות. בתוכנית בוחרים כיוון והשתתפות, לא חיבור פיזי. יחידות מחוץ לקבוצות עצמאיות.',add_system:'הוספת מערכת חיצונית',remove_system:'הסרת מערכת',system_name:'שם המערכת',members:'יחידות פנימיות',missing_unit:'יחידה משויכת אינה זמינה עוד',empty_units:'שייכו תחילה מזגנים בהגדרות הבית.'});
export function renderSystemMembership({root,node,t,draft,units,render}){
 root.append(node('h3',t('topology')),node('p',t('topology_help'),'hint'));
 const systems=draft.systems??={},used=new Set(Object.values(systems).flatMap(g=>g.members));
 for(const [id,g] of Object.entries(systems)){
  const box=node('fieldset',undefined,'card');box.append(node('legend',g.name||t('system_name')));
  const label=node('label',undefined,'field'),name=node('input');name.value=g.name;name.maxLength=100;name.oninput=()=>g.name=name.value;label.append(node('span',t('system_name')),name);box.append(label,node('p',t('members')));
  const candidates=[...units,...g.members.filter(id=>!units.some(u=>u.id===id)).map(id=>({id,name:t('missing_unit')}))];
  for(const u of candidates){const l=node('label',undefined,'toggle'),c=node('input');c.type='checkbox';c.checked=g.members.includes(u.id);c.disabled=used.has(u.id)&&!c.checked;c.onchange=()=>{g.members=g.members.filter(m=>m!==u.id);if(c.checked)g.members.push(u.id);render();};l.append(c,node('span',u.name));box.append(l);}
  const remove=node('button',t('remove_system'));remove.type='button';remove.onclick=()=>{delete systems[id];render();};box.append(remove);root.append(box);
 }
 const add=node('button',t('add_system'));add.type='button';add.disabled=!units.length;add.onclick=()=>{let i=1;while(systems['system_'+i])i++;draft.systems=systems;systems['system_'+i]={name:t('system_name')+' '+i,members:[]};if(draft.direction==='auto')draft.direction='cool';render();};root.append(add);
 if(!units.length)root.append(node('p',t('empty_units')));
}
async function api(body){const r=await request('/api/v2/climate_settings',body?{method:'POST',body:JSON.stringify(body)}:undefined);const data=await r.json();if(!r.ok)throw Error(data.error??'invalid_request');return data;}
export function directionOptions(scope){return scope==='one_system'?['cool','heat']:['cool','heat','auto'];}
export async function setupClimateSettings({root,node,lang,send=api}){
 const t=k=>climateSettingsWords[lang()][k]??platformWords[lang()][k];root.replaceChildren(node('p',t('loading')));
 let saved;
 try{saved=await send();}catch{root.replaceChildren(node('p',t('error'),'error'));return;}
 let enabled=saved.defaults!==null,draft=structuredClone(saved.defaults??{scope:'groups',direction:'cool',conflict:'align',systems:{}});
 if(draft.scope==='per_plan')draft={...draft,scope:'groups',systems:{}};
 const render=()=>{
  root.replaceChildren(node('h2',t('title')),node('p',t('help'),'hint'));
  const toggle=node('label',undefined,'toggle'),check=node('input');check.type='checkbox';check.checked=enabled;check.onchange=()=>{enabled=check.checked;render();};toggle.append(check,node('span',t('enabled')));root.append(toggle);
  const choose=(key,value,values,fn)=>{const field=node('label',undefined,'field'),input=node('select');for(const v of values){const option=node('option',t(v));option.value=v;input.append(option);}input.value=value;input.onchange=()=>fn(input.value);field.append(node('span',t(key)),input);root.append(field);};
  if(enabled){
   choose('scope',draft.scope,['one_system','groups'],v=>{draft.scope=v;if(v==='one_system'){delete draft.systems;if(draft.direction==='auto')draft.direction='cool';}else draft.systems??={};render();});
   if(draft.scope==='groups')renderSystemMembership({root,node,t,draft,units:saved.units??[],render});
   choose('direction',draft.direction,directionOptions(draft.scope==='one_system'||Object.keys(draft.systems??{}).length?'one_system':'per_plan'),v=>draft.direction=v);
   if(draft.scope==='one_system'||Object.keys(draft.systems??{}).length)choose('conflict',draft.conflict,['align','suppress'],v=>draft.conflict=v);
   if(draft.scope==='one_system'||Object.keys(draft.systems??{}).length){const label=node('label',undefined,'toggle'),check=node('input');check.type='checkbox';check.checked=!!draft.stop_conflicts;check.onchange=()=>draft.stop_conflicts=check.checked;label.append(check,node('span',t('platform_stop_conflicts')));root.append(label,node('p',t('platform_clearance_help'),'hint'));}
   root.append(node('p',t(draft.scope==='one_system'?'shared':'independent'),'hint'));
  }
  const status=node('p');status.setAttribute('role','status');
  const save=node('button',t('save'));save.type='button';save.onclick=async()=>{
   // Disable the complete editor until the write finishes, so late responses cannot erase edits.
   const controls=[...root.querySelectorAll('input,select,button')];controls.forEach(c=>c.disabled=true);
   try{saved=await send({op:'save',revision:saved.revision,defaults:enabled?structuredClone(draft):null});status.textContent=t('saved');}
   catch(e){status.textContent=t(e.message==='stale_household'?'stale':e.message==='climate_defaults_invalid'?'invalid_systems':'error');}
   finally{controls.forEach(c=>c.disabled=false);}
  };root.append(save,status);
 };render();
}
export function renderApplyClimateSettings({node,lang,getBundle,onChange,send=api}){
 const t=k=>climateSettingsWords[lang()][k],root=node('div',undefined,'card');
 const settings=node('a',t('settings'));settings.href='./settings.html#climate-settings';
 const button=node('button',t('apply'));button.type='button';const status=node('p');status.setAttribute?.('role','status');
 button.onclick=async()=>{
  const snapshot=structuredClone(getBundle());button.disabled=true;
  try{const response=await send({op:'apply',bundle:snapshot});
   if(JSON.stringify(getBundle())!==JSON.stringify(snapshot)){status.textContent=t('changed');return;}
   status.textContent=t('applied');onChange(response.bundle,true);
  }catch(e){status.textContent=t(e.message==='climate_defaults_missing'?'missing':'error');}
  finally{button.disabled=false;}
 };
 root.append(settings,node('p',t('apply_help'),'hint'),button,status);return root;
}

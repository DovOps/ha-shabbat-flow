import {request} from './transport.mjs';
export const climateSettingsWords={
 en:{title:'A/C system settings',help:'Save defaults for new plans. Existing drafts change only when you apply these settings in Plan. Armed schedules keep their frozen settings. No devices change here.',enabled:'Use instance A/C defaults',scope:'Outdoor-system arrangement',one_system:'All mapped A/Cs share one outdoor system',per_plan:'Configure outdoor groups in each plan',direction:'Temperature control direction',cool:'Cooling only',heat:'Heating only',auto:'Dynamic heating / cooling',conflict:'Scheduled requests in the opposite direction',align:'Use the selected system direction',suppress:'Skip conflicting requests',shared:'One shared system uses one fixed direction for the entire armed period. Each room keeps its own thermostat target, thresholds and timing. Includes mapped units left unchanged; unmapped units are not covered.',independent:'Dynamic is for independent units. Any outdoor group configured in a plan still restricts its members to that group’s fixed direction. This default changes temperature policies; scheduled On/Off uses the plan’s outdoor policy or remembered mode.',save:'Save A/C settings',saved:'A/C settings saved. Existing drafts and armed schedules are unchanged.',error:'Unable to save or load A/C settings. Refresh Settings and try again.',stale:'Settings changed elsewhere. Refresh Settings before saving.',apply:'Apply A/C settings to this plan',apply_help:'Uses the saved direction for temperature control. The one-system option replaces outdoor groups with all mapped A/Cs. Timing, lighting, room behavior and thresholds stay unchanged. Preview again afterward.',missing:'No instance A/C defaults are saved. Configure them in Settings first.',changed:'The draft changed while settings were loading. Apply again to your latest draft.',applied:'A/C settings applied to this draft. Generate Preview to review them.',settings:'Open A/C settings',effective:'Direction governed by shared outdoor system',loading:'Loading A/C settings…'},
 he:{title:'הגדרות מערכת המיזוג',help:'שמירת ברירות מחדל לתוכניות חדשות. טיוטות קיימות משתנות רק בהחלה מפורשת מתוך התוכנית. תוכניות שנדרכו שומרות על ההגדרות שקובעו. אין כאן שינוי במכשירים.',enabled:'שימוש בברירות מחדל למיזוג בבית',scope:'מבנה המערכות החיצוניות',one_system:'כל המזגנים המשויכים מחוברים לאותה יחידה חיצונית',per_plan:'הגדרת קבוצות חיצוניות בכל תוכנית',direction:'כיוון בקרת הטמפרטורה',cool:'קירור בלבד',heat:'חימום בלבד',auto:'חימום / קירור דינמיים',conflict:'בקשות מתוזמנות לכיוון הנגדי',align:'שימוש בכיוון שנבחר למערכת',suppress:'דילוג על בקשות סותרות',shared:'מערכת משותפת משתמשת בכיוון קבוע אחד לכל התקופה שנדרכה. לכל חדר נשארים יעד התרמוסטט, הספים והתזמון שלו. כולל יחידות משויכות שנשארות ללא שינוי; יחידות שאינן משויכות אינן מכוסות.',independent:'מצב דינמי מיועד ליחידות עצמאיות. קבוצה חיצונית בתוכנית עדיין מגבילה את היחידות לכיוון הקבוע שלה. ברירת מחדל זו משנה מדיניות טמפרטורה; הפעלה וכיבוי מתוזמנים משתמשים במדיניות הקבוצה או במצב הזכור.',save:'שמירת הגדרות מיזוג',saved:'הגדרות המיזוג נשמרו. טיוטות קיימות ותוכניות שנדרכו לא השתנו.',error:'לא ניתן לשמור או לטעון הגדרות מיזוג. רעננו את ההגדרות ונסו שוב.',stale:'ההגדרות השתנו במקום אחר. רעננו לפני השמירה.',apply:'החלת הגדרות המיזוג על תוכנית זו',apply_help:'משתמש בכיוון השמור לבקרת טמפרטורה. האפשרות למערכת אחת מחליפה את הקבוצות החיצוניות בכל המזגנים המשויכים. התזמון, התאורה, התנהגות החדרים והספים נשמרים. לאחר מכן הציגו תצוגה מקדימה חדשה.',missing:'לא נשמרו ברירות מחדל למיזוג. הגדירו אותן תחילה בהגדרות.',changed:'הטיוטה השתנתה בזמן טעינת ההגדרות. החילו שוב על הטיוטה העדכנית.',applied:'הגדרות המיזוג הוחלו על הטיוטה. הציגו תצוגה מקדימה לבדיקה.',settings:'פתיחת הגדרות המיזוג',effective:'הכיוון נקבע לפי המערכת החיצונית המשותפת',loading:'טוען הגדרות מיזוג…'}
};
async function api(body){const r=await request('/api/v2/climate_settings',body?{method:'POST',body:JSON.stringify(body)}:undefined);const data=await r.json();if(!r.ok)throw Error(data.error??'invalid_request');return data;}
export function directionOptions(scope){return scope==='one_system'?['cool','heat']:['cool','heat','auto'];}
export async function setupClimateSettings({root,node,lang,send=api}){
 const t=k=>climateSettingsWords[lang()][k];root.replaceChildren(node('p',t('loading')));
 let saved;
 try{saved=await send();}catch{root.replaceChildren(node('p',t('error'),'error'));return;}
 let enabled=saved.defaults!==null,draft=structuredClone(saved.defaults??{scope:'per_plan',direction:'cool',conflict:'align'});
 const render=()=>{
  root.replaceChildren(node('h2',t('title')),node('p',t('help'),'hint'));
  const toggle=node('label',undefined,'toggle'),check=node('input');check.type='checkbox';check.checked=enabled;check.onchange=()=>{enabled=check.checked;render();};toggle.append(check,node('span',t('enabled')));root.append(toggle);
  const choose=(key,value,values,fn)=>{const field=node('label',undefined,'field'),input=node('select');for(const v of values){const option=node('option',t(v));option.value=v;input.append(option);}input.value=value;input.onchange=()=>fn(input.value);field.append(node('span',t(key)),input);root.append(field);};
  if(enabled){
   choose('scope',draft.scope,['per_plan','one_system'],v=>{draft.scope=v;if(v==='one_system'&&draft.direction==='auto')draft.direction='cool';render();});
   choose('direction',draft.direction,directionOptions(draft.scope),v=>draft.direction=v);
   if(draft.scope==='one_system')choose('conflict',draft.conflict,['align','suppress'],v=>draft.conflict=v);
   root.append(node('p',t(draft.scope==='one_system'?'shared':'independent'),'hint'));
  }
  const status=node('p');status.setAttribute('role','status');
  const save=node('button',t('save'));save.type='button';save.onclick=async()=>{
   // Disable the complete editor until the write finishes, so late responses cannot erase edits.
   const controls=[...root.querySelectorAll('input,select,button')];controls.forEach(c=>c.disabled=true);
   try{saved=await send({op:'save',revision:saved.revision,defaults:enabled?structuredClone(draft):null});status.textContent=t('saved');}
   catch(e){status.textContent=t(e.message==='stale_household'?'stale':'error');}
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

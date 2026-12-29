// Presentation state only. Metadata never enters a schedule bundle or execution request.
export const uxWords={
 en:{draft:'Your editable draft',unsaved:'Unsaved changes in this browser',saved:'Draft saved in this browser',never:'Draft not saved in this browser',saved_at:'Last saved',local:'Browser-local only. Saving does not arm or update a saved schedule.',leave:'Leave without saving your draft changes?',storage:'The browser could not save this draft. Your changes are still open; retry saving before leaving.',more_exports:'More export options',pdf:'Download draft preview PDF',print:'Print this draft preview',json:'Export draft and preview JSON',export_scope:'These exports describe this draft preview, not the saved armed schedule.',coverage:'Device coverage by room',coverage_hint:'Configured devices in this plan. Omitted devices have no commands from this schedule; existing controls remain responsible.',frozen_coverage:'Coverage of all configured rooms from this saved snapshot, regardless of timeline filters. Later setup changes are not included.',included:'Included',omitted:'Omitted',no_actions:'No scheduled actions',not_in_run:'Not included in this saved run. A historical reason was not recorded.',other:'Other areas',unknown:'Details unavailable. Refresh to check again.',retry:'Try again',readiness_error:'Could not check this draft for arming. No new schedule was armed. Retry the check.',no_saved:'No saved control run is active.'},
 he:{draft:'הטיוטה הניתנת לעריכה',unsaved:'שינויים שלא נשמרו בדפדפן זה',saved:'הטיוטה נשמרה בדפדפן זה',never:'הטיוטה לא נשמרה בדפדפן זה',saved_at:'נשמרה לאחרונה',local:'שמירה בדפדפן זה בלבד. שמירה אינה דורכת או מעדכנת תוכנית שמורה.',leave:'לצאת בלי לשמור את השינויים בטיוטה?',storage:'הדפדפן לא הצליח לשמור את הטיוטה. השינויים עדיין פתוחים; נסו לשמור שוב לפני היציאה.',more_exports:'אפשרויות ייצוא נוספות',pdf:'הורדת PDF של תצוגת הטיוטה',print:'הדפסת תצוגת טיוטה זו',json:'ייצוא הטיוטה והתצוגה כ־JSON',export_scope:'הייצוא מתאר את תצוגת הטיוטה הזו, ולא את התוכנית הדרוכה השמורה.',coverage:'כיסוי מכשירים לפי חדר',coverage_hint:'המכשירים המוגדרים בתוכנית זו. למכשירים שהושמטו אין פקודות בתוכנית; השליטה הקיימת נשארת אחראית.',frozen_coverage:'כיסוי כל החדרים המוגדרים בעותק השמור, ללא תלות בסינון ציר הזמן. שינויים מאוחרים בהגדרות אינם נכללים.',included:'נכלל',omitted:'הושמט',no_actions:'ללא פעולות מתוזמנות',not_in_run:'לא נכלל בריצה השמורה. סיבה היסטורית לא נשמרה.',other:'אזורים נוספים',unknown:'הפרטים אינם זמינים. רעננו לבדיקה חוזרת.',retry:'ניסיון חוזר',readiness_error:'לא ניתן לבדוק את כשירות הטיוטה לדריכה. לא נדרכה תוכנית חדשה. נסו שוב.',no_saved:'אין ריצת שליטה שמורה פעילה.'}
};
export function draftState(storage,key){
 let baseline=null,savedAt=null,failed=false;
 function read(){savedAt=null;try{baseline=storage.getItem(key);failed=false;}catch{baseline=null;failed=true;return;}try{const metadata=JSON.parse(storage.getItem(key+'-saved-at')||'null');savedAt=metadata?.draft===baseline&&Number.isFinite(Date.parse(metadata?.at))?metadata.at:null;}catch{/* Optional metadata must not invalidate a readable draft. */}}
 read();
 return {
  status:bundle=>({saved:baseline===JSON.stringify(bundle),dirty:baseline!==JSON.stringify(bundle),savedAt,failed,hasSavedDraft:baseline!==null}),
  save(bundle){const value=JSON.stringify(bundle);try{storage.setItem(key,value);}catch(e){failed=true;throw e;}baseline=value;failed=false;savedAt=new Date().toISOString();try{storage.setItem(key+'-saved-at',JSON.stringify({draft:value,at:savedAt}));}catch{savedAt=null;}},
  reload:read,
  remove(){storage.removeItem(key);baseline=null;savedAt=null;failed=false;try{storage.removeItem(key+'-saved-at');}catch{}}
 };
}
const name=(v,lang)=>typeof v==='object'&&v!==null?(v[lang]??v.en??''):String(v??'');
export function previewCoverage(bundle,report){
 const states=new Map(report.loads.map(l=>[l.physical_id,l])),seen=new Set();
 return Object.values(bundle.config.loads).flatMap(load=>{
  if(seen.has(load.physical_id))return [];seen.add(load.physical_id);const state=states.get(load.physical_id),included=!!state?.first_event&&!state.reasons.length;
  return [{id:load.physical_id,label:load.label,room:bundle.config.rooms[load.display?.room],included,reasons:state?.reasons??[],hint:state?.first_event?null:state?.planning_hint??'no_actions'}];
 });
}
export function renderCoverage(rows,lang,node,reason=k=>uxWords[lang][k]??uxWords[lang].unknown,frozen=false,compact=false){
 const w=uxWords[lang],root=node('section',undefined,'coverage-card');root.append(node('h3',w.coverage),node('p',w[frozen?'frozen_coverage':'coverage_hint'],'hint'));
 const groups=new Map();for(const row of rows){const room=name(row.room,lang)||w.other;if(!groups.has(room))groups.set(room,[]);groups.get(room).push(row);}
 for(const [room,devices]of groups){const detail=node('details');const included=devices.filter(d=>d.included).length;detail.open=!compact||devices.some(d=>d.reasons.length);detail.append(node('summary',`${room} · ${w.included}: ${included} · ${w.omitted}: ${devices.length-included}`));const list=node('ul');for(const d of devices){const line=node('li'),state=d.included?w.included:w.omitted;line.append(node('strong',name(d.label,lang)||d.id),node('span',' · '+state));if(!d.included)line.append(node('p',frozen?w.not_in_run:(d.reasons.length?d.reasons.map(reason).join(' '):reason(d.hint??'no_actions')),'hint'));list.append(line);}detail.append(list);root.append(detail);}
 return root;
}

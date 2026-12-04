import {request} from './transport.mjs';
export const executionWords={en:{settings_changed:'Settings changed — inspect device',rehearsal_settings_changed:'The device changed settings during the test; preservation failed. No automatic correction or restore.',execute_observer:'Observation storage is unavailable; control has stopped. Review before continuing.',on:'On',off:'Off',cool:'Cooling',heat:'Heating',not_dispatched:'Not dispatched',control_notice:'Control and observation: consult the execution ledger for attempts and confirmations. State agreement alone does not prove command success, comfort or occupancy.',title:'Schedule and observe — lighting pilot',intro:'Review a complete preview, approve an exact device subset, then explicitly schedule it. Saving or previewing never activates devices. HVAC, fans and appliances are not qualified in this pilot.',review:'Review devices for control',scheduled_devices:'Devices in this preview',unscheduled_devices:'Devices with no scheduled actions',select_all:'Select all eligible devices',clear_all:'Clear selection',automation_questions:'Unresolved automation questions',select:'Include',qualification:'Weekday verification: describe the On/Off test you performed on this exact lighting control (at least 10 characters).',unknown:'Unresolved automation: explain why it cannot control this selected device. A known writer cannot be overridden here.',exclusions:'I reviewed the excluded devices. Only the explicitly selected lighting controls will run; excluded HVAC and other devices will not be controlled.',approve:'Approve selected lighting — does not start control',arm:'Schedule and observe',arm_confirm:'I approve automatic device changes during these exact dates, for the included devices only.',disarm:'Disarm future actions (leave devices as they are)',refresh:'Refresh execution status',export:'Download execution ledger',deadline:'Schedule before',start:'Period / preparation starts',end:'Period ends',already:'At each due action: leave matching devices alone; change only known mismatches. Unknown states block that device.',recovery:'Optional recovery corrections for devices this run previously changed and confirmed',boot:'Restart wait (minutes)',interval:'Correction interval (minutes)',recovery_help:'Off by default. When enabled, at most two corrections per device per run, no faster than this interval. A detected user override, changed automation, unavailable state or expired plan blocks corrections.',approved:'Approved — not scheduled',armed:'Scheduled for automatic control',running:'Control and observation running',completed:'Completed',disarmed:'Disarmed',blocked:'Blocked — review required',included:'Included devices',excluded:'Excluded devices',none:'No control run is scheduled.',first:'First action',last:'Last action',status:'Execution status',report:'Open linked observation report',action:'Action',outcome:'Outcome',execute_invalid:'Invalid execution request.',execute_store:'Execution storage is unavailable. No new commands will be sent.',execute_incomplete:'Preview the complete plan first.',execute_mapping:'Device identity or mapping changed.',execute_unsupported:'Not qualified for this lighting pilot (HVAC, fan, appliance or unclassified control).',execute_no_events:'No executable lighting events.',execute_handoff:'External handoffs are not supported by this pilot; exclude this control.',execute_unavailable:'Device state is unknown or unavailable.',execute_service:'Required On/Off service is unavailable.',execute_writer:'An existing automation may write this device. Resolve ownership or exclude it.',execute_source:'Automation definitions cannot be fully read.',execute_source_changed:'Automation ownership changed; control is blocked.',execute_stale:'The plan or review changed. Review and approve again.',execute_away:'Nobody home throughout: nothing can be armed.',execute_deadline:'Too late to schedule this period. Approval must be armed at least five minutes before preparation.',execute_qualification:'Provide weekday On/Off verification notes for every included device.',execute_attestation:'Review every unresolved source for each included device.',execute_exclusions:'Acknowledge the exact device exclusions.',execute_overlap:'Another armed plan owns an overlapping device/time window.',execute_missing:'Execution record not found.',execute_limit:'Execution retention limit reached.',execute_missed:'Action missed its 120-second grace; this device is blocked.',execute_unconfirmed:'Command outcome was not confirmed; this device is blocked.',execute_external_change:'Unexpected state change; automatic correction is blocked.',execute_recovery_budget:'Recovery correction limit reached.',already_correct:'Already correct — no command',dispatching:'Dispatch intent saved',acknowledged:'Service acknowledged; awaiting state',confirmed:'State confirmed',satisfied_uncertain:'State satisfied; attribution uncertain',uncertain:'Uncertain outcome',superseded:'Superseded — not replayed',pending:'Working…',done:'Saved',changed:'Preview changed; review again before approval.',evidence:'Execution evidence',calls:'Recorded dispatch attempts'},he:{settings_changed:'ההגדרות השתנו — בדקו את המכשיר',rehearsal_settings_changed:'המכשיר שינה הגדרות במהלך הבדיקה; השימור נכשל. אין תיקון או שחזור אוטומטי.',execute_observer:'אחסון המעקב אינו זמין; השליטה נעצרה. יש לבדוק לפני המשך.',on:'הפעלה',off:'כיבוי',cool:'קירור',heat:'חימום',not_dispatched:'לא נשלח',control_notice:'ביצוע ומעקב: עיינו ביומן לניסיונות ולאימותים. התאמת מצב לבדה אינה הוכחה להצלחת פקודה, לנוחות או לנוכחות.',title:'תזמון ומעקב — פיילוט תאורה',intro:'בדקו תצוגה מלאה, אשרו רשימת מכשירים מדויקת ואז תזמנו אותה במפורש. שמירה ותצוגה אינן מפעילות מכשירים. מיזוג, מאווררים ומכשירים בשקעים אינם כשירים בפיילוט זה.',review:'בדיקת מכשירים לשליטה',scheduled_devices:'מכשירים בתצוגה המקדימה',unscheduled_devices:'מכשירים ללא פעולות מתוזמנות',select_all:'בחירת כל המכשירים הכשירים',clear_all:'ניקוי הבחירה',automation_questions:'שאלות על אוטומציות לא פתורות',select:'לכלול',qualification:'בדיקת יום חול: תארו בדיקת הפעלה וכיבוי שביצעתם בבקר תאורה זה (לפחות 10 תווים).',unknown:'אוטומציה לא פתורה: הסבירו מדוע אין לה אפשרות לשלוט במכשיר שנבחר. לא ניתן לעקוף כאן כותב ידוע.',exclusions:'בדקתי את המכשירים המוחרגים. רק בקרי התאורה שבחרתי יופעלו; מיזוג ומכשירים מוחרגים לא יישלטו.',approve:'אישור התאורה שנבחרה — ללא התחלת שליטה',arm:'תזמון ומעקב',arm_confirm:'אני מאשר שינויים אוטומטיים במכשירים בתאריכים המדויקים האלה, ורק במכשירים שנכללו.',disarm:'ביטול פעולות עתידיות (ללא שינוי מצב המכשירים)',refresh:'רענון מצב הביצוע',export:'הורדת יומן הביצוע',deadline:'יש לתזמן לפני',start:'תחילת התקופה / ההכנה',end:'סיום התקופה',already:'בזמן כל פעולה: מכשיר במצב המתאים נשאר ללא שינוי; רק מצב שונה וידוע יתוקן. מצב לא ידוע חוסם את המכשיר.',recovery:'תיקוני התאוששות לבחירה במכשירים שריצה זו שינתה ואימתה',boot:'המתנה לאחר אתחול (דקות)',interval:'מרווח תיקונים (דקות)',recovery_help:'כבוי כברירת מחדל. כשמופעל, עד שני תיקונים למכשיר בריצה ובמרווח שנבחר. שינוי משתמש מזוהה, שינוי אוטומציה, מצב לא זמין או תום התקופה חוסמים תיקונים.',approved:'מאושר — טרם תוזמן',armed:'מתוזמן לשליטה אוטומטית',running:'שליטה ומעקב פעילים',completed:'הושלם',disarmed:'בוטל',blocked:'חסום — נדרשת בדיקה',included:'מכשירים שנכללו',excluded:'מכשירים מוחרגים',none:'אין ריצת שליטה מתוזמנת.',first:'פעולה ראשונה',last:'פעולה אחרונה',status:'מצב ביצוע',report:'פתיחת דוח המעקב המקושר',action:'פעולה',outcome:'תוצאה',execute_invalid:'בקשת ביצוע לא תקינה.',execute_store:'אחסון הביצוע אינו זמין. לא יישלחו פקודות חדשות.',execute_incomplete:'יש להציג תחילה תוכנית מלאה.',execute_mapping:'זהות המכשיר או השיוך השתנו.',execute_unsupported:'לא כשיר לפיילוט תאורה זה (מיזוג, מאוורר, מכשיר בשקע או בקר לא מסווג).',execute_no_events:'אין פעולות תאורה לביצוע.',execute_handoff:'העברת שליטה לאוטומציה חיצונית אינה נתמכת בפיילוט; יש להחריג את הבקר.',execute_unavailable:'מצב המכשיר לא ידוע או לא זמין.',execute_service:'שירות ההפעלה או הכיבוי הנדרש אינו זמין.',execute_writer:'אוטומציה קיימת עשויה לשלוט במכשיר. יש לפתור בעלות או להחריג אותו.',execute_source:'לא ניתן לקרוא את הגדרות האוטומציות במלואן.',execute_source_changed:'בעלות האוטומציות השתנתה; השליטה חסומה.',execute_stale:'התוכנית או הבדיקה השתנו. יש לבדוק ולאשר מחדש.',execute_away:'אף אחד לא בבית לאורך התקופה: אין אפשרות להפעלה.',execute_deadline:'מאוחר מדי לתזמן תקופה זו. יש להפעיל לפחות חמש דקות לפני ההכנה.',execute_qualification:'יש לתאר בדיקת יום חול להפעלה וכיבוי בכל מכשיר שנכלל.',execute_attestation:'יש לבדוק כל מקור לא פתור לכל מכשיר שנכלל.',execute_exclusions:'יש לאשר את רשימת המכשירים המוחרגים.',execute_overlap:'תוכנית פעילה אחרת מחזיקה במכשיר ובזמן חופפים.',execute_missing:'רשומת הביצוע לא נמצאה.',execute_limit:'הושגה מגבלת שמירת הביצועים.',execute_missed:'הפעולה החמיצה את חלון 120 השניות; המכשיר חסום.',execute_unconfirmed:'תוצאת הפקודה לא אומתה; המכשיר חסום.',execute_external_change:'שינוי מצב לא צפוי; תיקון אוטומטי חסום.',execute_recovery_budget:'הושגה מגבלת תיקוני ההתאוששות.',already_correct:'כבר במצב המתאים — ללא פקודה',dispatching:'כוונת שליחה נשמרה',acknowledged:'השירות אישר; ממתין למצב',confirmed:'המצב אומת',satisfied_uncertain:'המצב מתאים; מקור השינוי אינו ודאי',uncertain:'תוצאה לא ודאית',superseded:'הוחלף — לא שוחזר',pending:'בתהליך…',done:'נשמר',changed:'התצוגה השתנתה; יש לבדוק מחדש לפני אישור.',evidence:'ראיות ביצוע',calls:'ניסיונות שליחה שנרשמו'}};
const element=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const saveJSON=(data)=>{const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'})),a=element('a');a.href=u;a.download='shabbat-flow-execution.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
export function renderExecutionEvidence(data,lang='en'){
 const r=data.execution,t=k=>executionWords[lang][k]??k,root=element('section');if(!r)return root;
 root.append(element('h2',t('evidence')),element('p',`${t(r.status)} · ${r.id}`),element('p',`${t('included')}: ${r.included.length} · ${t('excluded')}: ${r.excluded.length}`));
 const table=element('table'),head=element('tr');for(const k of ['action','outcome'])head.append(element('th',t(k)));table.append(head);
 for(const a of Object.values(r.ledger??{})){const tr=element('tr');tr.append(element('td',`${r.mapping[a.physical_id]?.entity_id??a.physical_id} · ${t(a.wanted??'')} · ${a.at??''}`),element('td',t(a.status)));table.append(tr);}root.append(table);
 for(const [id,reason]of Object.entries(r.blocked))root.append(element('p',`${r.mapping[id]?.entity_id??id}: ${t(reason)}`,'error'));return root;
}
export function setupExecution({root,getBundle,isReady,lang}){
 root.hidden=false;root.replaceChildren();const t=k=>executionWords[lang()][k]??k;
 const status=element('p');status.setAttribute('role','status');const reviewBox=element('div'),runs=element('div');
 root.append(element('h2',t('title')),element('p',t('intro')),element('p',t('already'),'hint'));
 const api=async body=>{const response=await request('/api/v2/execution',body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:undefined);const v=await response.json();if(!response.ok||v.error)throw Error(v.error??'execute_invalid');return v;};
 const button=(text,fn)=>{const b=element('button',t(text));b.type='button';b.onclick=async()=>{b.disabled=true;status.textContent=t('pending');try{await fn();status.textContent=t('done');status.className='';}catch(e){status.textContent=t(e.message);status.className='error';}finally{b.disabled=false;}};return b;};
 const check=(text)=>{const label=element('label',undefined,'toggle'),input=element('input');input.type='checkbox';label.append(input,element('span',text));return {label,input};};
 const date=(s,zone=getBundle().plan.snapshot.timezone)=>new Intl.DateTimeFormat(lang(),{timeZone:zone,dateStyle:'medium',timeStyle:'short'}).format(new Date(s));
 const refresh=async()=>{const listing=await api();runs.replaceChildren(element('h3',t('status')));if(!listing.runs.length)runs.append(element('p',t('none')));for(const r of listing.runs){const card=element('div',undefined,'card');card.append(element('h3',t(r.status)),element('p',`${date(r.start,r.timezone)} — ${date(r.end,r.timezone)} · ${r.timezone}`),element('p',`${t('included')}: ${r.included.map(i=>r.mapping[i].entity_id).join(', ')}`),element('p',`${t('excluded')}: ${r.excluded.length}`));
 if(r.status==='approved'){const consent=check(t('arm_confirm'));const arm=button('arm',async()=>{if(!consent.input.checked)throw Error('execute_invalid');await api({op:'arm',id:r.id,revision:r.revision,approval_digest:r.approval_digest});await refresh();});arm.disabled=true;consent.input.onchange=()=>arm.disabled=!consent.input.checked;card.append(consent.label,arm);}
 if(['approved','armed','running','blocked'].includes(r.status))card.append(button('disarm',async()=>{await api({op:'disarm',id:r.id,revision:r.revision});await refresh();}));
 if(r.observer_id){const link=element('a',t('report'));link.href='./observation.html?run='+r.observer_id;card.append(link);}
 card.append(button('export',async()=>saveJSON(await api({op:'export',id:r.id}))),renderExecutionEvidence({execution:r},lang()));runs.append(card);}};
 root.append(button('review',async()=>{
 if(!isReady())throw Error('execute_incomplete');const bundle=structuredClone(getBundle()),identity=JSON.stringify(bundle),report=await api({op:'review',bundle}),requestId=crypto.randomUUID();reviewBox.replaceChildren();
 reviewBox.append(element('p',`${t('start')}: ${date(report.start)} · ${t('end')}: ${date(report.end)}`),element('p',`${t('deadline')}: ${date(report.deadline)}`));if(!report.has_home)reviewBox.append(element('p',t('execute_away'),'error'));
 const selections=new Map();
 const unscheduled=element('details');
 const withoutEvents=report.loads.filter(load=>!load.first_event);
 unscheduled.append(element('summary',`${t('unscheduled_devices')} (${withoutEvents.length})`));
 const questions=element('section');
 questions.append(element('h3',t('automation_questions')));
 const updateQuestions=()=>{questions.hidden=!report.unknown_sources.length||![...selections.values()].some(device=>device.input.checked);};
 const selectAll=element('button',t('select_all')),clearAll=element('button',t('clear_all'));
 selectAll.type=clearAll.type='button';
 const setSelection=checked=>{
  for(const device of selections.values())if(!device.input.disabled){
   device.input.checked=checked;
   device.input.onchange();
  }
 };
 selectAll.onclick=()=>setSelection(true);
 clearAll.onclick=()=>setSelection(false);
 const controls=element('div',undefined,'toolbar');controls.append(selectAll,clearAll);
 reviewBox.append(element('h3',t('scheduled_devices')),controls);
 for(const load of report.loads){
  const name=load.name[lang()]??load.entity_id??load.physical_id;
  const label=load.entity_id&&load.entity_id!==name?`${name} · ${load.entity_id}`:name;
  if(!load.first_event){
   unscheduled.append(element('p',label));
   continue;
  }
  const row=element('div',undefined,'card'),selected=check(`${t('select')}: ${label}`);
  selected.input.disabled=!!load.reasons.length||!report.has_home;
  row.append(selected.label);
  for(const reason of load.reasons)row.append(element('p',t(reason),'error'));
  if(load.writers.length)row.append(element('p',load.writers.join(', ')));
  row.append(element('p',`${t('first')}: ${date(load.first_event.utc)} · ${t(load.first_event.action.state??load.first_event.action.mode)}; ${t('last')}: ${date(load.last_event.utc)}`));
  const fields=element('label'),note=element('textarea');
  fields.hidden=true;note.maxLength=1000;
  fields.append(element('span',t('qualification')),note);
  if(!selected.input.disabled)row.append(fields);
  const device={input:selected.input,note,label,questionRows:[]};
  selections.set(load.physical_id,device);
  selected.input.onchange=()=>{
   fields.hidden=!selected.input.checked;
   for(const question of device.questionRows)question.hidden=!selected.input.checked;
   updateQuestions();
  };
  reviewBox.append(row);
 }
 const eligible=[...selections].filter(([,device])=>!device.input.disabled);
 controls.hidden=!eligible.length;
 if(withoutEvents.length)reviewBox.append(unscheduled);
 const answers=[];
 for(const source of report.unknown_sources){
  const detail=element('details');
  detail.append(element('summary',source.name),element('p',t('unknown')));
  for(const [id,device]of eligible){
   const label=element('label'),note=element('textarea');
   label.hidden=true;note.maxLength=1000;
   note.setAttribute('aria-label',`${source.name} · ${device.label}`);
   label.append(element('span',device.label),note);
   detail.append(label);
   device.questionRows.push(label);
   answers.push({key:source.id+'|'+id,device,note});
  }
  questions.append(detail);
 }
 updateQuestions();
 reviewBox.append(questions);
 const options={enabled:false,boot_delay_minutes:5,interval_minutes:30},enable=check(t('recovery'));enable.input.onchange=()=>options.enabled=enable.input.checked;const recoveryDetails=element('details');recoveryDetails.append(element('summary',t('recovery')),enable.label,element('p',t('recovery_help'),'hint'));for(const [key,label,min,max]of [['boot_delay_minutes','boot',1,60],['interval_minutes','interval',5,1440]]){const labelEl=element('label',t(label)),input=element('input');input.type='number';input.min=min;input.max=max;input.value=options[key];input.oninput=()=>options[key]=Number(input.value);labelEl.append(input);recoveryDetails.append(labelEl);}
 reviewBox.append(recoveryDetails);
 const excluded=check(t('exclusions'));reviewBox.append(excluded.label,button('approve',async()=>{
 if(!isReady()||identity!==JSON.stringify(getBundle()))throw Error('changed');
 const included=[],qualifications={},attestations={};
 for(const [id,device]of eligible)if(device.input.checked){
  included.push(id);qualifications[id]=device.note.value.trim();
 }
 for(const {key,device,note}of answers)if(device.input.checked)attestations[key]=note.value.trim();
 await api({op:'approve',bundle,included,qualifications,attestations,review_digest:report.review_digest,recovery:options,request_id:requestId,acknowledge_exclusions:excluded.input.checked});reviewBox.replaceChildren();await refresh();}));
 }),button('refresh',refresh),status,reviewBox,runs);refresh().catch(e=>{status.textContent=t(e.message);status.className='error';});
}

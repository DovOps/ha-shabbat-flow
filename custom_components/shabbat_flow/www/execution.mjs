import {platformWords} from './outdoor-climate.mjs';
import {thermalSummary,thermalAction,climateWords} from './climate-ui.mjs';
import {request} from './transport.mjs';
export const executionWords={en:{execute_external_off:'Scheduled nightlight On; morning Off is left to existing HA automation and is not verified here.',settings_changed:'Settings changed — inspect device',rehearsal_settings_changed:'The device changed settings during the test; preservation failed. No automatic correction or restore.',execute_observer:'Observation storage is unavailable; control has stopped. Review before continuing.',on:'On',off:'Off',cool:'Cooling',heat:'Heating',not_dispatched:'Not dispatched',control_notice:'Control and observation: consult the execution ledger for attempts and confirmations. State agreement alone does not prove command success, comfort or occupancy.',title:'Schedule and observe — lighting pilot',intro:'Review a complete preview, approve an exact device subset, then explicitly schedule it. Saving or previewing never activates devices. HVAC, fans and appliances are not qualified in this pilot.',review:'Review devices for control',scheduled_devices:'Devices in this preview',unscheduled_devices:'Devices with no scheduled actions',select_all:'Select all eligible devices',clear_all:'Clear selection',automation_questions:'Unresolved automation questions',select:'Include',qualification:'Weekday verification: describe the On/Off test you performed on this exact lighting control (at least 10 characters).',unknown:'Unresolved automation: explain why it cannot control this selected device. A known writer cannot be overridden here.',exclusions:'I reviewed the excluded devices. Only the explicitly selected lighting controls will run; excluded HVAC and other devices will not be controlled.',approve:'Approve selected lighting — does not start control',arm:'Schedule and observe',arm_confirm:'I approve automatic device changes during these exact dates, for the included devices only.',disarm:'Disarm future actions (leave devices as they are)',refresh:'Refresh execution status',export:'Download execution ledger',deadline:'Schedule before',start:'Period / preparation starts',end:'Period ends',already:'At each due action: leave matching devices alone; change only known mismatches. Unknown states block that device.',recovery:'Optional recovery corrections for devices this run previously changed and confirmed',boot:'Restart wait (minutes)',interval:'Correction interval (minutes)',recovery_help:'Off by default. When enabled, at most two corrections per device per run, no faster than this interval. A detected user override, changed automation, unavailable state or expired plan blocks corrections.',approved:'Approved — not scheduled',armed:'Scheduled for automatic control',running:'Control and observation running',completed:'Completed',disarmed:'Disarmed',blocked:'Blocked — review required',included:'Included devices',excluded:'Excluded devices',none:'No control run is scheduled.',first:'First action',last:'Last action',status:'Execution status',report:'Open linked observation report',action:'Action',outcome:'Outcome',execute_invalid:'Invalid execution request.',execute_store:'Execution storage is unavailable. No new commands will be sent.',execute_incomplete:'Preview the complete plan first.',execute_mapping:'Device identity or mapping changed.',execute_unsupported:'Not qualified for this lighting pilot (HVAC, fan, appliance or unclassified control).',execute_no_events:'No executable lighting events.',execute_handoff:'External handoffs are not supported by this pilot; exclude this control.',execute_unavailable:'Device state is unknown or unavailable.',execute_service:'Required On/Off service is unavailable.',execute_writer:'An existing automation may write this device. Resolve ownership or exclude it.',execute_source:'Automation definitions cannot be fully read.',execute_source_changed:'Automation ownership changed; control is blocked.',execute_stale:'The plan or review changed. Review and approve again.',execute_away:'Nobody home throughout: nothing can be armed.',execute_deadline:'Too late to schedule this period. Approval must be armed at least five minutes before preparation.',execute_qualification:'Provide weekday On/Off verification notes for every included device.',execute_attestation:'Review every unresolved source for each included device.',execute_exclusions:'Acknowledge the exact device exclusions.',execute_overlap:'Another armed plan owns an overlapping device/time window.',execute_missing:'Execution record not found.',execute_limit:'Execution retention limit reached.',execute_missed:'Action missed its 120-second grace; this device is blocked.',execute_unconfirmed:'Command outcome was not confirmed; this device is blocked.',execute_external_change:'Unexpected state change; automatic correction is blocked.',execute_recovery_budget:'Recovery correction limit reached.',already_correct:'Already correct — no command',dispatching:'Dispatch intent saved',acknowledged:'Service acknowledged; awaiting state',confirmed:'State confirmed',satisfied_uncertain:'State satisfied; attribution uncertain',uncertain:'Uncertain outcome',superseded:'Superseded — not replayed',pending:'Working…',done:'Saved',changed:'Preview changed; review again before approval.',evidence:'Execution evidence',calls:'Recorded dispatch attempts'},he:{execute_external_off:'הדלקת תאורת הלילה מתוזמנת; כיבוי הבוקר נשאר בידי אוטומציה קיימת ואינו מאומת כאן.',settings_changed:'ההגדרות השתנו — בדקו את המכשיר',rehearsal_settings_changed:'המכשיר שינה הגדרות במהלך הבדיקה; השימור נכשל. אין תיקון או שחזור אוטומטי.',execute_observer:'אחסון המעקב אינו זמין; השליטה נעצרה. יש לבדוק לפני המשך.',on:'הפעלה',off:'כיבוי',cool:'קירור',heat:'חימום',not_dispatched:'לא נשלח',control_notice:'ביצוע ומעקב: עיינו ביומן לניסיונות ולאימותים. התאמת מצב לבדה אינה הוכחה להצלחת פקודה, לנוחות או לנוכחות.',title:'תזמון ומעקב — פיילוט תאורה',intro:'בדקו תצוגה מלאה, אשרו רשימת מכשירים מדויקת ואז תזמנו אותה במפורש. שמירה ותצוגה אינן מפעילות מכשירים. מיזוג, מאווררים ומכשירים בשקעים אינם כשירים בפיילוט זה.',review:'בדיקת מכשירים לשליטה',scheduled_devices:'מכשירים בתצוגה המקדימה',unscheduled_devices:'מכשירים ללא פעולות מתוזמנות',select_all:'בחירת כל המכשירים הכשירים',clear_all:'ניקוי הבחירה',automation_questions:'שאלות על אוטומציות לא פתורות',select:'לכלול',qualification:'בדיקת יום חול: תארו בדיקת הפעלה וכיבוי שביצעתם בבקר תאורה זה (לפחות 10 תווים).',unknown:'אוטומציה לא פתורה: הסבירו מדוע אין לה אפשרות לשלוט במכשיר שנבחר. לא ניתן לעקוף כאן כותב ידוע.',exclusions:'בדקתי את המכשירים המוחרגים. רק בקרי התאורה שבחרתי יופעלו; מיזוג ומכשירים מוחרגים לא יישלטו.',approve:'אישור התאורה שנבחרה — ללא התחלת שליטה',arm:'תזמון ומעקב',arm_confirm:'אני מאשר שינויים אוטומטיים במכשירים בתאריכים המדויקים האלה, ורק במכשירים שנכללו.',disarm:'ביטול פעולות עתידיות (ללא שינוי מצב המכשירים)',refresh:'רענון מצב הביצוע',export:'הורדת יומן הביצוע',deadline:'יש לתזמן לפני',start:'תחילת התקופה / ההכנה',end:'סיום התקופה',already:'בזמן כל פעולה: מכשיר במצב המתאים נשאר ללא שינוי; רק מצב שונה וידוע יתוקן. מצב לא ידוע חוסם את המכשיר.',recovery:'תיקוני התאוששות לבחירה במכשירים שריצה זו שינתה ואימתה',boot:'המתנה לאחר אתחול (דקות)',interval:'מרווח תיקונים (דקות)',recovery_help:'כבוי כברירת מחדל. כשמופעל, עד שני תיקונים למכשיר בריצה ובמרווח שנבחר. שינוי משתמש מזוהה, שינוי אוטומציה, מצב לא זמין או תום התקופה חוסמים תיקונים.',approved:'מאושר — טרם תוזמן',armed:'מתוזמן לשליטה אוטומטית',running:'שליטה ומעקב פעילים',completed:'הושלם',disarmed:'בוטל',blocked:'חסום — נדרשת בדיקה',included:'מכשירים שנכללו',excluded:'מכשירים מוחרגים',none:'אין ריצת שליטה מתוזמנת.',first:'פעולה ראשונה',last:'פעולה אחרונה',status:'מצב ביצוע',report:'פתיחת דוח המעקב המקושר',action:'פעולה',outcome:'תוצאה',execute_invalid:'בקשת ביצוע לא תקינה.',execute_store:'אחסון הביצוע אינו זמין. לא יישלחו פקודות חדשות.',execute_incomplete:'יש להציג תחילה תוכנית מלאה.',execute_mapping:'זהות המכשיר או השיוך השתנו.',execute_unsupported:'לא כשיר לפיילוט תאורה זה (מיזוג, מאוורר, מכשיר בשקע או בקר לא מסווג).',execute_no_events:'אין פעולות תאורה לביצוע.',execute_handoff:'העברת שליטה לאוטומציה חיצונית אינה נתמכת בפיילוט; יש להחריג את הבקר.',execute_unavailable:'מצב המכשיר לא ידוע או לא זמין.',execute_service:'שירות ההפעלה או הכיבוי הנדרש אינו זמין.',execute_writer:'אוטומציה קיימת עשויה לשלוט במכשיר. יש לפתור בעלות או להחריג אותו.',execute_source:'לא ניתן לקרוא את הגדרות האוטומציות במלואן.',execute_source_changed:'בעלות האוטומציות השתנתה; השליטה חסומה.',execute_stale:'התוכנית או הבדיקה השתנו. יש לבדוק ולאשר מחדש.',execute_away:'אף אחד לא בבית לאורך התקופה: אין אפשרות להפעלה.',execute_deadline:'מאוחר מדי לתזמן תקופה זו. יש להפעיל לפחות חמש דקות לפני ההכנה.',execute_qualification:'יש לתאר בדיקת יום חול להפעלה וכיבוי בכל מכשיר שנכלל.',execute_attestation:'יש לבדוק כל מקור לא פתור לכל מכשיר שנכלל.',execute_exclusions:'יש לאשר את רשימת המכשירים המוחרגים.',execute_overlap:'תוכנית פעילה אחרת מחזיקה במכשיר ובזמן חופפים.',execute_missing:'רשומת הביצוע לא נמצאה.',execute_limit:'הושגה מגבלת שמירת הביצועים.',execute_missed:'הפעולה החמיצה את חלון 120 השניות; המכשיר חסום.',execute_unconfirmed:'תוצאת הפקודה לא אומתה; המכשיר חסום.',execute_external_change:'שינוי מצב לא צפוי; תיקון אוטומטי חסום.',execute_recovery_budget:'הושגה מגבלת תיקוני ההתאוששות.',already_correct:'כבר במצב המתאים — ללא פקודה',dispatching:'כוונת שליחה נשמרה',acknowledged:'השירות אישר; ממתין למצב',confirmed:'המצב אומת',satisfied_uncertain:'המצב מתאים; מקור השינוי אינו ודאי',uncertain:'תוצאה לא ודאית',superseded:'הוחלף — לא שוחזר',pending:'בתהליך…',done:'נשמר',changed:'התצוגה השתנתה; יש לבדוק מחדש לפני אישור.',evidence:'ראיות ביצוע',calls:'ניסיונות שליחה שנרשמו'}};
Object.assign(executionWords.en,{
 title:'Review and arm your schedule',intro:'Preview first. Review what will run and what is excluded, then confirm once to arm. Only verified lighting is supported; HVAC, fans and appliances remain excluded.',
 review:'Review what will run',arm:'Arm this schedule',armed:'ARMED — automatic control scheduled',running:'ARMED — control running',
 automation_questions:'Automations with unresolved target reach',missing_test_link:'Open supervised tests',will_run:'Will run',not_selected:'Not selected for this run',test_reused:'Verified On/Off tests reused',execute_test_missing:'Excluded: no matching confirmed On AND Off tests in the last 90 days. Complete the missing supervised test, then review again.',
 execute_unresolved:'Excluded: an automation has unresolved target reach. Its effect on this device must be resolved before unattended control.',
 confirm_schedule:'I confirm automatic control of only the devices listed under Will run, during these dates. All other devices are excluded. Reuse the verified tests shown.',
 execute_blocked:'One or more selected devices are excluded. Review again.',none_ready:'Nothing selected can run. Review the exclusion reasons below.',not_armed:'NOT ARMED — review only',next_action:'Next action',failed_arm:'Arming did not complete. Check execution status before retrying; an approval alone is not armed.',
});
Object.assign(executionWords.he,{
 title:'בדיקה ודריכת התוכנית',intro:'הציגו תצוגה מקדימה. בדקו מה יופעל ומה מוחרג, ואז אשרו פעם אחת לדריכה. רק תאורה מאומתת נתמכת; מיזוג, מאווררים ומכשירים אחרים מוחרגים.',
 review:'בדיקת מה שיופעל',arm:'דריכת תוכנית זו',armed:'דרוך — שליטה אוטומטית מתוזמנת',running:'דרוך — שליטה פעילה',
 automation_questions:'אוטומציות שיעדיהן לא פתורים',missing_test_link:'פתיחת בדיקות מפוקחות',will_run:'יופעלו',not_selected:'לא נבחר לריצה זו',test_reused:'נעשה שימוש חוזר בבדיקות הפעלה וכיבוי מאומתות',execute_test_missing:'מוחרג: חסרות בדיקות הפעלה וגם כיבוי מאומתות ותואמות מ־90 הימים האחרונים. השלימו בדיקה מפוקחת חסרה ובדקו שוב.',
 execute_unresolved:'מוחרג: יעדי אוטומציה אינם פתורים. יש לברר את השפעתה על מכשיר זה לפני שליטה ללא השגחה.',
 confirm_schedule:'אני מאשר שליטה אוטומטית רק במכשירים שברשימת יופעלו ובתאריכים אלה. כל היתר מוחרגים. יש להשתמש בבדיקות המאומתות המוצגות.',
 execute_blocked:'מכשיר שנבחר מוחרג. יש לבדוק שוב.',none_ready:'אין מכשירים שנבחרו וכשירים להפעלה. בדקו את סיבות ההחרגה למטה.',not_armed:'לא דרוך — בדיקה בלבד',next_action:'הפעולה הבאה',failed_arm:'הדריכה לא הושלמה. בדקו את מצב הביצוע לפני ניסיון חוזר; אישור בלבד אינו דריכה.',
});
Object.assign(executionWords.en,{
 planned_notice:'Planned timings — not an armed schedule. Only the ready actions below will be included when you arm.',ready_actions:'Ready actions to be armed',details:'Device details',
 edit_plan:'Back to plan',scheduled_actions:'scheduled actions',view_frozen:'View armed schedule',
 frozen_notice:'This is the saved schedule. Editing your draft does not change it.',
 drift_notice:'State differs from the schedule. Monitoring only; the next scheduled action remains enabled.',
 transition_policy:'At each scheduled time, set the listed state and verify it. Between actions, monitor differences without correcting them. Disarm to stop future actions.',
 arm_meaning:'Arm this schedule confirms automatic control of exactly the actions above. Excluded devices will not be controlled. No further confirmation.',
 disarmed_notice:'DISARMED — future actions canceled. Devices stay as they are. Linked observation continues.',
 disarm_help:'Stops future commands and leaves devices as they are. Linked observation continues separately. Already-dispatched commands may finish.',
 inflight_notice:'Commands already in flight',
 status_read_failed:'Status could not be refreshed; the disarm was saved.',
});
Object.assign(executionWords.he,{
 planned_notice:'זמנים מתוכננים — זו אינה תוכנית דרוכה. רק הפעולות הכשירות למטה ייכללו בדריכה.',ready_actions:'פעולות כשירות לדריכה',details:'פרטי מכשירים',
 edit_plan:'חזרה לתוכנית',scheduled_actions:'פעולות מתוזמנות',view_frozen:'הצגת התוכנית הדרוכה',
 frozen_notice:'זו התוכנית השמורה. עריכת הטיוטה אינה משנה אותה.',
 drift_notice:'המצב שונה מהתוכנית. מעקב בלבד; הפעולה המתוזמנת הבאה נשארת פעילה.',
 transition_policy:'בכל זמן מתוזמן יוגדר ויאומת המצב המוצג. בין פעולות יתבצע מעקב ללא תיקון הבדלים. לביטול פעולות עתידיות יש לבטל דריכה.',
 arm_meaning:'דריכת תוכנית זו מאשרת שליטה אוטומטית בדיוק בפעולות שלמעלה. מכשירים מוחרגים לא יישלטו. לא נדרש אישור נוסף.',
 disarmed_notice:'לא דרוך — הפעולות העתידיות בוטלו. מצב המכשירים לא משתנה. המעקב המקושר ממשיך.',
 disarm_help:'מבטל פקודות עתידיות ללא שינוי מצב המכשירים. המעקב המקושר ממשיך בנפרד. פקודות שכבר נשלחו עשויות להסתיים.',
 inflight_notice:'פקודות שכבר נשלחו',
 status_read_failed:'לא ניתן לרענן את המצב; ביטול הדריכה נשמר.',
});
Object.assign(executionWords.en,{"intro": "Preview the scheduled On/Off actions, then arm once. Automation conflicts and test history are information, not prerequisites.", "execute_unsupported": "This target or action is not supported for scheduled power control.", "execute_no_events": "No supported On/Off actions are scheduled.", "execute_handoff": "This entry delegates to an external automation; it is not a direct scheduled command.", "execute_writer": "Another automation may change this device. Scheduled commands will still run.", "execute_source": "Some automation definitions cannot be read. Scheduled commands will still run.", "execute_unresolved": "Some automation targets cannot be determined. This does not block the schedule.", "execute_test_missing": "No matching confirmed On/Off test record. Testing is optional and does not block arming.", "execute_mode_unknown": "No supported last active A/C mode is known. This A/C needs a mode before its On actions can run.", "information": "Device checks — informational", "mode_notice": "A/C On mode", "current": "currently active", "history": "last active in recorded history", "captured": "previously captured setting", "auto": "Auto", "heat_cool": "Heat / cool", "dry": "Dry", "fan_only": "Fan only", "failed": "Not confirmed — later actions remain scheduled", "missed": "Missed — later actions remain scheduled", "unavailable": "Unavailable at this action — later actions remain scheduled", "confirm_schedule": "I confirm the exact scheduled commands shown for these dates.", "none_ready": "No supported actions are scheduled. Device details explain why."});
Object.assign(executionWords.he,{"intro": "הציגו את פעולות ההפעלה והכיבוי ואז דרכו פעם אחת. התנגשויות אוטומציה והיסטוריית בדיקות הן מידע בלבד, לא תנאי להפעלה.", "execute_unsupported": "היעד או הפעולה אינם נתמכים לשליטת הפעלה וכיבוי מתוזמנת.", "execute_no_events": "אין פעולות הפעלה וכיבוי נתמכות בתוכנית.", "execute_handoff": "רשומה זו מעבירה שליטה לאוטומציה חיצונית; היא אינה פקודה מתוזמנת ישירה.", "execute_writer": "אוטומציה אחרת עשויה לשנות מכשיר זה. הפקודות המתוזמנות עדיין יבוצעו.", "execute_source": "לא ניתן לקרוא חלק מהגדרות האוטומציות. הפקודות המתוזמנות עדיין יבוצעו.", "execute_unresolved": "לא ניתן לקבוע חלק מיעדי האוטומציות. הדבר אינו חוסם את התוכנית.", "execute_test_missing": "אין רשומת בדיקה מאומתת ותואמת להפעלה וכיבוי. הבדיקה לבחירה ואינה חוסמת דריכה.", "execute_mode_unknown": "לא ידוע מצב פעולה אחרון שנתמך במזגן. נדרש מצב עבור פעולות ההפעלה של מזגן זה.", "information": "בדיקות מכשירים — למידע בלבד", "mode_notice": "מצב המזגן בהפעלה", "current": "פעיל כעת", "history": "מצב פעיל אחרון בהיסטוריה", "captured": "הגדרה שנשמרה בעבר", "auto": "אוטומטי", "heat_cool": "חימום / קירור", "dry": "ייבוש", "fan_only": "אוורור בלבד", "failed": "לא אומת — הפעולות הבאות נשארות מתוזמנות", "missed": "הוחמץ — הפעולות הבאות נשארות מתוזמנות", "unavailable": "לא זמין בזמן הפעולה — הפעולות הבאות נשארות מתוזמנות", "confirm_schedule": "אני מאשר את הפקודות המתוזמנות המדויקות המוצגות לתאריכים אלה.", "none_ready": "אין פעולות נתמכות בתוכנית. ההסברים זמינים בפרטי המכשירים."});
Object.assign(executionWords.en,{"default_cool": "default: Cool (no previous mode known)", "not_scheduled": "Not scheduled in this plan", "schedule_fan": "Add a fan time window under activities, or leave this fan unchanged.", "schedule_lighting": "Choose this room’s use or lighting phases to add times; otherwise it stays under existing control.", "schedule_climate": "Choose this room’s use or HVAC window to add times; otherwise it stays under existing control."});
Object.assign(executionWords.he,{"default_cool": "ברירת מחדל: קירור (אין מצב קודם ידוע)", "not_scheduled": "ללא תזמון בתוכנית זו", "schedule_fan": "הוסיפו חלון פעילות למאוורר, או השאירו אותו ללא שינוי.", "schedule_lighting": "בחרו שימוש בחדר או שלבי תאורה להוספת זמנים; אחרת השליטה הקיימת נשמרת.", "schedule_climate": "בחרו שימוש בחדר או חלון מיזוג להוספת זמנים; אחרת השליטה הקיימת נשמרת."});
for(const lang of ['en','he'])Object.assign(executionWords[lang],climateWords[lang]);
const element=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const saveJSON=(data)=>{const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'})),a=element('a');a.href=u;a.download='shabbat-flow-execution.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
for(const locale of ['en','he'])Object.assign(executionWords[locale],platformWords[locale]);

export function renderExecutionEvidence(data,lang='en'){
 const r=data.execution,t=k=>executionWords[lang][k]??k,root=element('section');if(!r)return root;
 root.append(element('h2',t('evidence')),element('p',`${t(r.status)} · ${r.id}`),element('p',`${t('included')}: ${r.included.length} · ${t('excluded')}: ${r.excluded.length}`));
 const table=element('table'),head=element('tr');for(const k of ['action','outcome'])head.append(element('th',t(k)));table.append(head);
 for(const a of Object.values(r.ledger??{})){const tr=element('tr');tr.append(element('td',`${r.mapping[a.physical_id]?.entity_id??a.physical_id} · ${t(a.wanted??'')} · ${a.at??''}`),element('td',`${t(a.status)}${a.reason?' · '+t(a.reason):''}`));table.append(tr);}root.append(table);
 for(const [id,runtime] of Object.entries(r.thermal??{})){root.append(element('h3',`${t('thermal_history')} · ${r.mapping[id]?.entity_id??id}`));for(const item of runtime.history??[])root.append(element('p',`${item.at} · ${t(item.status==='thermal_cool'?'thermal_cool_status':item.status)} · ${item.measured??''} / ${item.target??''} ${item.unit??''} ${item.mode??''}`));}
 for(const [id,reason]of Object.entries(r.blocked))root.append(element('p',`${r.mapping[id]?.entity_id??id}: ${t(reason)}`,'error'));return root;
}
Object.assign(executionWords.en,{try_title:'Try it in a room first?',try_help:'Optional: walk through a scheduled moment before arming. Opening the rehearsal changes nothing; you choose the rooms and devices, review, then confirm real changes separately.',try_now:'Try this schedule now',try_optional:'Already happy with the preview? You can arm without a rehearsal.'});
Object.assign(executionWords.he,{try_title:'רוצים לנסות בחדר קודם?',try_help:'לבחירה: בדקו רגע מתוכנן לפני הדריכה. פתיחת החזרה אינה משנה דבר; בוחרים חדרים ומכשירים, בודקים ואז מאשרים שינויים אמיתיים בנפרד.',try_now:'נסו את התוכנית עכשיו',try_optional:'התצוגה מתאימה לכם? אפשר לדרוך גם ללא חזרה.'});
export function setupExecution({root,getBundle,isReady,lang,onChange=()=>{},onState=()=>{},onEdit=()=>{},onRehearse=null,integrated=false}){
 root.hidden=false;root.replaceChildren();const t=k=>executionWords[lang()][k]??k;
 const status=element('p');status.setAttribute('role','status');status.setAttribute('aria-live','polite');
 const runs=element('div'),reviewBox=element('div');let generation=0;
 const api=async body=>{const response=await request('/api/v2/execution',body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:undefined);const v=await response.json();if(!response.ok||v.error)throw Error(v.error??'execute_invalid');return v;};
 const date=(s,zone=getBundle().plan.snapshot.timezone)=>new Intl.DateTimeFormat(lang(),{timeZone:zone,dateStyle:'medium',timeStyle:'short'}).format(new Date(s));
 const button=(key,fn)=>{const b=element('button',t(key));b.type='button';b.onclick=async()=>{b.disabled=true;status.textContent=t('pending');try{await fn();status.className='';}catch(e){status.textContent=t(e.message);status.className='error';}finally{b.disabled=false;}};return b;};
 const timeline=(events,mapping,zone,contracts={})=>{
  const list=element('ol',undefined,'executable-timeline');
  for(const e of events){const device=contracts[e.physical_id]??mapping[e.physical_id]?.contract;const row=element('li'),action=element('strong',e.action.state==='on'&&device?.on_suppressed?t('platform_suppressed'):device?.thermal?thermalAction(e.action.state,lang()):t(e.action.state),e.action.state==='on'?'action-on':'action-off');
   row.append(element('time',date(e.utc,zone)),element('span',mapping[e.physical_id]?.name?.[lang()]??mapping[e.physical_id]?.entity_id??e.physical_id),action);
   if(device?.platform)row.append(element('span',`${device.platform.name}: ${t('platform_'+device.platform.mode)} · ${t('platform_'+device.platform.conflict)}${device.thermal?' · '+t('platform_thermal'):''}`));
   if(device?.thermal)row.append(element('span',thermalSummary(device.thermal,lang(),device.target)));else if(e.action.state==='on'&&device?.domain==='climate'&&!device.on_suppressed)row.append(element('span',`${t('mode_notice')}: ${t(device.mode)} (${t(device.mode_source)})`));list.append(row);}
  return list;
 };
 const refresh=async()=>{
  const listing=await api();runs.replaceChildren(element('h3',t('status')));
  if(!listing.runs.length)runs.append(element('p',t('none')));
  for(const r of [...listing.runs].sort((a,b)=>Number(['armed','running'].includes(b.status))-Number(['armed','running'].includes(a.status)))){
   const active=['armed','running'].includes(r.status),card=element('section',undefined,active?'card armed-card':'card');card.setAttribute('aria-label',t(r.status));
   card.append(element('h2',t(r.status)),element('p',`${date(r.start,r.timezone)} — ${date(r.end,r.timezone)} · ${r.timezone}`),element('p',`${t('included')} (${r.included.length}): ${r.included.map(i=>r.mapping[i].entity_id).join(', ')}`),element('p',`${t('excluded')}: ${r.excluded.length}`));
   if(active)card.append(element('p',t('frozen_notice')));
   if(['approved','armed','running','blocked'].includes(r.status))card.append(button('disarm',async()=>{const stopped=await api({op:'disarm',id:r.id,revision:r.revision});let notice=t('disarmed_notice');if(stopped.inflight>0)notice+=` ${t('inflight_notice')}: ${stopped.inflight}.`;try{await refresh();}catch{notice+=' '+t('status_read_failed');card.className='card';card.setAttribute('aria-label',t('disarmed'));card.replaceChildren(element('h2',t('disarmed')),element('p',notice));}onChange();status.textContent=notice;}),element('p',t('disarm_help'),'hint'));
   if(r.next_event)card.append(element('p',`${t('next_action')}: ${date(r.next_event.utc,r.timezone)} · ${r.next_event.entity_id} · ${r.next_event.conditional?thermalAction(r.next_event.state,lang()):t(r.next_event.state)}`,'next-action'));
   for(const [id,reason]of Object.entries(r.blocked??{}))card.append(element('p',`${r.mapping[id]?.entity_id??id}: ${t(reason)}`,'error'));
   for(const id of Object.keys(r.deviations??{}))card.append(element('p',`${r.mapping[id]?.entity_id??id}: ${t('drift_notice')}`,'hint'));
   const visual=element('a',lang()==='he'?'תצוגת התוכנית הדרוכה ו־PDF':'View armed plan / PDF');visual.href='./armed-plan.html?id='+encodeURIComponent(r.id);visual.className='command-link';card.append(visual);
   const frozen=element('div');card.append(button('view_frozen',async()=>{const value=await api({op:'export',id:r.id});frozen.replaceChildren(timeline(value.events,value.mapping,value.timezone,value.contracts),renderExecutionEvidence({execution:value},lang()));status.textContent=t('frozen_notice');}),frozen);
   if(r.observer_id){const a=element('a',t('report'));a.href='./observation.html?run='+r.observer_id;card.append(a);}
   card.append(button('export',async()=>saveJSON(await api({op:'export',id:r.id}))));runs.append(card);
  }
  return listing;
 };
 const showPreview=async()=>{
  const token=++generation;reviewBox.replaceChildren();runs.hidden=true;
  if(!isReady())throw Error('execute_incomplete');
  status.textContent=t('pending');
  const bundle=structuredClone(getBundle()),identity=JSON.stringify(bundle),report=await api({op:'readiness',bundle});
  if(token!==generation||identity!==JSON.stringify(getBundle()))throw Error('changed');
  const requestId=crypto.randomUUID();let busy=false;
  const included=report.loads.filter(l=>l.first_event&&!l.reasons.length).map(l=>l.physical_id);
  reviewBox.append(element('h2',t('ready_actions')),element('p',`${t('start')}: ${date(report.start)} — ${t('end')}: ${date(report.end)}`),element('p',`${t('deadline')}: ${date(report.deadline)}`));
  const canArm=included.length&&report.has_home&&new Date(report.deadline)>new Date();
  const names=Object.fromEntries(report.loads.map(l=>[l.physical_id,l]));
  const skipped=report.events.filter(e=>e.action.state==='on'&&names[e.physical_id]?.contract?.on_suppressed).length;
  reviewBox.append(element('h3',`${t('ready_actions')}: ${included.length} · ${report.events.length-skipped} ${t(report.loads.some(l=>l.contract?.thermal)?'thermal_count':'scheduled_actions')}`));
  if(skipped)reviewBox.append(element('p',`${t('platform_skipped_count')}: ${skipped}`));
  const readyEvents=element('details');readyEvents.open=true;readyEvents.append(element('summary',t('ready_actions')),timeline(report.events,names,bundle.plan.snapshot.timezone));
  if(report.events.length)reviewBox.append(readyEvents);
  const proofs=element('details');proofs.append(element('summary',t('information')));
  for(const load of report.loads.filter(l=>included.includes(l.physical_id))){
   for(const info of load.information??[])proofs.append(element('p',`${load.name[lang()]??load.entity_id} · ${t(info)}`));
   for(const [action,proof]of Object.entries(load.test_evidence??{}))proofs.append(element('p',`${load.name[lang()]??load.entity_id} · ${t('test_reused')} · ${t(action)} · ${date(proof.at)}`));
  }
  if(included.length)reviewBox.append(proofs);
  const excluded=report.loads.filter(l=>l.first_event&&!included.includes(l.physical_id)),unscheduled=report.loads.filter(l=>!l.first_event);
  const exclusions=element('details',undefined,'excluded-card');exclusions.append(element('summary',`${t('excluded')} (${excluded.length})`));
  for(const load of excluded){
   exclusions.append(element('p',`${load.name[lang()]??load.entity_id??load.physical_id}: ${(load.reasons.length?load.reasons:['execute_no_events']).map(t).join(' ')}`));

  }
  if(excluded.length)reviewBox.append(exclusions);
  if(unscheduled.length){const idle=element('details',undefined,'unscheduled-card');idle.append(element('summary',`${t('not_scheduled')} (${unscheduled.length})`));for(const load of unscheduled)idle.append(element('p',`${load.name[lang()]??load.entity_id??load.physical_id}: ${t(load.planning_hint??'execute_no_events')}`));reviewBox.append(idle);}
  reviewBox.append(element('p',t(report.loads.some(l=>l.contract?.thermal)?'thermal_run_notice':'transition_policy'),'policy-note'));
  if(!included.length)reviewBox.append(element('p',t('none_ready'),'error'));
  if(!report.has_home)reviewBox.append(element('p',t('execute_away'),'error'));
  if(new Date(report.deadline)<=new Date())reviewBox.append(element('p',t('execute_deadline'),'error'));
  if(report.unknown_sources?.length){const detail=element('details');detail.append(element('summary',`${t('automation_questions')} (${report.unknown_sources.length})`));detail.append(element('p',t('execute_unresolved')));for(const source of report.unknown_sources)detail.append(element('p',source.name));reviewBox.append(detail);}
  const arm=element('button',t('arm'),'primary');arm.type='button';arm.disabled=!canArm;
  arm.onclick=async()=>{
   if(busy||arm.disabled)return;
   if(!isReady()||identity!==JSON.stringify(getBundle())||token!==generation){arm.disabled=true;status.textContent=t('changed');return;}
   busy=true;arm.disabled=true;status.textContent=t('pending');
   try{
    const run=await api({op:'activate',bundle,included,review_digest:report.review_digest,request_id:requestId,confirmed:true});
    if(!['armed','running'].includes(run.status))throw Error('failed_arm');
    reviewBox.replaceChildren();runs.hidden=false;status.textContent=t(run.status);onState('armed');onChange();
    try{await refresh();}catch(e){status.textContent=`${t(run.status)} · ${t(e.message)}`;}
   }catch(e){status.textContent=`${t('failed_arm')} ${t(e.message)}`;status.className='error';arm.disabled=false;}
   finally{busy=false;}
  };
  if(onRehearse){
   const invitation=element('section',undefined,'rehearsal-invitation');
   invitation.append(element('h3',t('try_title')),element('p',t('try_help')),button('try_now',onRehearse),element('p',t('try_optional'),'hint'));
   reviewBox.append(invitation);
  }
  const actions=element('div',undefined,'flow-actions');actions.append(button('edit_plan',()=>onEdit()),arm);
  reviewBox.append(element('p',t('arm_meaning')),actions);status.textContent=t('not_armed');
 };
 const showStatus=async()=>{generation++;reviewBox.replaceChildren();runs.hidden=false;await refresh();};
 root.append(status,reviewBox,runs);
 if(!integrated)root.append(button('review',showPreview));
 root.append(button('refresh',async()=>{runs.hidden=false;await refresh();status.textContent='';}));
 refresh().then(list=>{if(list.runs.some(r=>['armed','running'].includes(r.status)))onState('armed');}).catch(e=>{status.textContent=t(e.message);status.className='error';});
 return {showPreview,showStatus,invalidate:()=>{generation++;reviewBox.replaceChildren();}};
}

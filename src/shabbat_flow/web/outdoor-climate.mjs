export const platformWords={
 en:{platform_title:'Shared outdoor A/C systems',platform_help:'Group indoor units connected to the same outdoor system. This is separate from rooms sharing one indoor A/C. Applies to this weekly plan only; lighting stays independent.',platform_unconfigured:'Outdoor-system compatibility is not configured for these units. Add every indoor unit sharing a system, including units left unchanged.',platform_add:'Add outdoor system',platform_remove:'Remove system',platform_name:'System name',platform_members:'Indoor units on this system',platform_strategy:'Priority for the whole period',platform_cool:'Cool',platform_heat:'Heat',platform_weather:'Choose from forecast reference',platform_conflict:'Opposite-mode requests',platform_suppress:'Skip conflicting requests',platform_align:'Use the selected system mode',platform_threshold:'Choose Heat at or below (°C)',platform_fallback:'If forecast reference is missing or for other dates',platform_forecast:'Forecast reference temperature for this period',platform_unit:'Forecast units',platform_weather_help:'Enter a representative forecast temperature for these dates. No forecast is fetched automatically. The resolved direction is fixed when armed.',platform_fixed:'Explicit weekly choice',platform_fallback_basis:'Fallback — no matching dated forecast reference',platform_weather_basis:'Entered forecast reference',platform_effect:'Off commands remain. Temperature control runs only when the room needs the selected direction. An opposite-mode, unavailable or stale member prevents new starts; other devices are not changed.',platform_invalid:'Each outdoor system needs a name, unique mapped A/C members and valid policy/weather values.',platform_mapping:'Start skipped — a shared-system member is missing or its mapping changed.',platform_unavailable:'Start skipped — a shared-system member is unavailable or its state is stale.',platform_busy:'Start skipped — a shared-system member is running an incompatible or undetermined mode.',platform_suppressed:'On skipped — conflicts with the selected outdoor-system mode.',platform_unsupported:'This A/C does not advertise the selected outdoor-system mode.',platform_selected:'outdoor-system policy',suppressed:'Skipped by outdoor-system policy',platform_thermal:'Temperature demand is constrained to the selected system direction.',platform_skipped_count:'On requests suppressed by system policy'},
 he:{platform_title:'מערכות מיזוג עם יחידה חיצונית משותפת',platform_help:'קבצו יחידות פנימיות המחוברות לאותה יחידה חיצונית. זה נפרד מחדרים החולקים מזגן פנימי אחד. חל רק על התוכנית השבועית; התאורה נשארת עצמאית.',platform_unconfigured:'לא הוגדרה תאימות ליחידה חיצונית עבור יחידות אלה. הוסיפו כל יחידה פנימית באותה מערכת, כולל יחידות שנשארות ללא שינוי.',platform_add:'הוספת מערכת חיצונית',platform_remove:'הסרת מערכת',platform_name:'שם המערכת',platform_members:'יחידות פנימיות במערכת',platform_strategy:'עדיפות לכל התקופה',platform_cool:'קירור',platform_heat:'חימום',platform_weather:'בחירה לפי טמפרטורת תחזית',platform_conflict:'בקשות למצב הנגדי',platform_suppress:'דילוג על בקשות סותרות',platform_align:'שימוש במצב שנבחר למערכת',platform_threshold:'בחירת חימום בטמפרטורה זו או פחות (°C)',platform_fallback:'בהיעדר תחזית או כשהתאריכים אינם תואמים',platform_forecast:'טמפרטורת תחזית מייצגת לתקופה זו',platform_unit:'יחידות התחזית',platform_weather_help:'הזינו טמפרטורת תחזית מייצגת לתאריכים אלה. אין שליפה אוטומטית של תחזית. הכיוון נקבע בזמן הדריכה.',platform_fixed:'בחירה שבועית מפורשת',platform_fallback_basis:'ברירת מחדל — אין תחזית לתאריכים התואמים',platform_weather_basis:'טמפרטורת תחזית שהוזנה',platform_effect:'פקודות כיבוי נשמרות. בקרת טמפרטורה פועלת רק כשהחדר זקוק לכיוון שנבחר. יחידה במצב נגדי, לא זמינה או עם נתונים ישנים מונעת הפעלות חדשות; אין שינוי ביחידות אחרות.',platform_invalid:'לכל מערכת נדרשים שם, יחידות מיזוג משויכות ללא כפילויות וערכי מדיניות ותחזית תקינים.',platform_mapping:'הפעלה דולגה — יחידה במערכת חסרה או שהשיוך שלה השתנה.',platform_unavailable:'הפעלה דולגה — יחידה במערכת אינה זמינה או שהמצב שלה ישן.',platform_busy:'הפעלה דולגה — יחידה במערכת פועלת במצב שאינו תואם או שאינו ידוע.',platform_suppressed:'הפעלה דולגה — סותרת את מצב המערכת החיצונית שנבחר.',platform_unsupported:'המזגן אינו מדווח על תמיכה במצב המערכת שנבחר.',platform_selected:'מדיניות המערכת החיצונית',suppressed:'דולג לפי מדיניות המערכת החיצונית',platform_thermal:'דרישת הטמפרטורה מוגבלת לכיוון שנבחר למערכת.',platform_skipped_count:'בקשות הפעלה שדולגו לפי מדיניות המערכת'}
};
Object.assign(platformWords.en,{platform_question:'Do all your A/C units share one outdoor system?',platform_all:'Yes — all on one outdoor system',platform_separate:'No — choose groups',platform_all_help:'Includes every A/C mapped in this plan, even units left unchanged. Lighting and room schedules stay separate.',platform_whole_home:'Whole-home A/C system'});
Object.assign(platformWords.he,{platform_question:'האם כל המזגנים שלכם מחוברים לאותה יחידה חיצונית?',platform_all:'כן — כולם על יחידה חיצונית אחת',platform_separate:'לא — בחירת קבוצות',platform_all_help:'כולל כל מזגן שמשויך בתוכנית, גם יחידות שנשארות ללא שינוי. התאורה ולוחות הזמנים של החדרים נשארים נפרדים.',platform_whole_home:'מערכת מיזוג לכל הבית'});
export function groupAllPlatforms(bundle,name){
 const next=structuredClone(bundle);
 // The shortcut answers initial setup; a late click must never replace existing policies.
 if(Object.keys(next.config.climate_platforms??{}).length)throw Error('platform_invalid');
 const members=[...new Set(Object.values(next.config.loads).filter(l=>['hvac','hvac_power'].includes(l.kind)).map(l=>l.physical_id))].sort();
 if(!members.length)throw Error('platform_invalid');
 next.config.climate_platforms={system_1:{name,members,strategy:'cool',conflict:'suppress',threshold_c:20,fallback:'cool',weather:null}};
 return next;
}
export function resolvePlatform(group,snapshot){
 let mode=group.strategy,basis='fixed';
 if(mode==='weather'){
  const w=group.weather;
  if(!w||w.start!==snapshot.preparation_start||w.end!==snapshot.end){mode=group.fallback;basis='fallback';}
  else{const c=w.unit==='C'?w.temperature:(w.temperature-32)*5/9;mode=c<=group.threshold_c?'heat':'cool';basis='weather';}
 }
 return {mode,basis};
}
export function updatePlatform(bundle,id,patch){
 const next=structuredClone(bundle);next.config.climate_platforms??={};
 if(patch===null)delete next.config.climate_platforms[id];
 else next.config.climate_platforms[id]={...next.config.climate_platforms[id],...structuredClone(patch)};
 return next;
}
export function platformSummary(group,snapshot,lang){
 const t=k=>platformWords[lang][k],r=resolvePlatform(group,snapshot);
 return `${group.name}: ${t('platform_'+r.mode)} · ${t('platform_'+group.conflict)} · ${t(r.basis==='fixed'?'platform_fixed':'platform_'+r.basis+'_basis')}`;
}
Object.assign(platformWords.en,{platform_settings:'Manage outdoor systems in Settings',platform_topology:'Physical membership comes from Settings. For this plan, choose a fixed direction and room participation. Apply saved A/C settings explicitly to update this draft’s membership.',platform_no_groups:'No shared outdoor systems in this draft. Set them up in Settings, then apply A/C settings to this plan.'});
Object.assign(platformWords.he,{platform_settings:'ניהול מערכות חיצוניות בהגדרות',platform_topology:'השיוך הפיזי מגיע מההגדרות. בתוכנית זו בוחרים כיוון קבוע והשתתפות חדרים. לעדכון השיוך בטיוטה, החילו במפורש את הגדרות המיזוג השמורות.',platform_no_groups:'אין מערכות חיצוניות משותפות בטיוטה. הגדירו אותן בהגדרות, ואז החילו את הגדרות המיזוג על התוכנית.'});
export function renderPlatforms({bundle,zones,node,lang,getBundle,onChange,summary=false}){
 const locale=lang(),t=k=>platformWords[locale][k],root=node('section',undefined,'card outdoor-climate');
 root.append(node('h3',t('platform_title')));
 const groups=bundle.config.climate_platforms??{};
 if(!summary){root.append(node('p',t('platform_topology'),'hint'));const settings=node('a',t('platform_settings'));settings.href='./settings.html#climate-settings';root.append(settings);}
 if(!Object.keys(groups).length)root.append(node('p',t('platform_no_groups'),'hint'));
 const title=z=>z.rooms.map(r=>bundle.config.rooms[r]?.[locale]??r).join(' + ')||z.load.label[locale];
 for(const [id,group] of Object.entries(groups)){
  const box=node('div',undefined,'card');box.append(node('h4',group.name),node('p',platformSummary(group,bundle.plan.snapshot,locale)),node('p',zones.filter(z=>group.members.includes(z.physical)).map(title).join(', ')),node('p',t('platform_effect'),'hint'));
  if(!summary){
   const select=(key,value,values,fn)=>{const label=node('label',undefined,'field'),input=node('select');for(const v of values){const o=node('option',t('platform_'+v));o.value=v;input.append(o);}input.value=value;input.onchange=()=>fn(input.value);label.append(node('span',t(key)),input);box.append(label);};
   select('platform_strategy',resolvePlatform(group,bundle.plan.snapshot).mode,['cool','heat'],strategy=>onChange(updatePlatform(getBundle(),id,{strategy,weather:null}),true));
   select('platform_conflict',group.conflict,['align','suppress'],conflict=>onChange(updatePlatform(getBundle(),id,{conflict}),true));
  }
  root.append(box);
 }
 return root;
}

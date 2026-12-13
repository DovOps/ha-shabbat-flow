export function setupSMS({root,api,node,t}){
 const status=node('p');status.setAttribute('role','status');
 const show=async()=>{try{
  const data=await api({op:'sms_get'}),cfg=structuredClone(data.settings),cap=data.capability;
  root.replaceChildren();root.append(node('p',t(cap.available?'sms_available':'sms_unavailable')),node('p',t('sms_hint'),'hint'));
  root.append(node('p',t(cap.push_available?'sms_push_available':'sms_push_unavailable')));
  if(!cap.report_url_available)root.append(node('p',t('sms_no_url'),'hint'));
  let group=node('section',undefined,'notification-group');root.append(group);
  const field=(key,input)=>{const label=node('label',undefined,input.type==='checkbox'?'toggle':'study-field');label.append(node('span',t('sms_'+key)),input);group.append(label);};
  group.append(node('h3',t('sms_armed_title')),node('p',t('sms_armed_hint'),'hint'));
  const armed=node('input');armed.type='checkbox';armed.checked=cfg.armed_reminder_enabled;armed.onchange=()=>cfg.armed_reminder_enabled=armed.checked;field('armed_reminder_enabled',armed);
  const devices=node('fieldset');devices.append(node('legend',t('sms_armed_push_services')));
  const choices=new Map((cap.push_devices??cap.push_services.map(service=>({service,name:service}))).map(d=>[d.service,d.name]));
  for(const service of cfg.armed_push_services)if(!choices.has(service))choices.set(service,service+' · '+t('sms_status_unavailable'));
  for(const [service,name] of choices){const label=node('label',undefined,'toggle'),input=node('input');input.type='checkbox';input.checked=cfg.armed_push_services.includes(service);input.onchange=()=>{cfg.armed_push_services=input.checked?[...new Set([...cfg.armed_push_services,service])]:cfg.armed_push_services.filter(v=>v!==service);};label.append(input,node('span',name));devices.append(label);}
  if(!choices.size)devices.append(node('p',t('sms_push_unavailable')));group.append(devices);
  const phones=node('textarea');phones.rows=3;phones.dir='ltr';phones.autocomplete='off';phones.value=cfg.armed_sms_recipients.join('\n');phones.placeholder='+12025550101';phones.oninput=()=>cfg.armed_sms_recipients=[...new Set(phones.value.split(/[\n,;]+/).map(v=>v.trim()).filter(Boolean))];field('armed_sms_recipients',phones);
  group.append(node('p',t('sms_armed_sms_hint'),'hint'));group=node('section',undefined,'notification-group');root.append(group);group.append(node('h3',t('sms_other_alerts')));
  for(const key of ['enabled','push_enabled','climate','plan','started','stopped','completed','report_link']){const input=node('input');input.type='checkbox';input.checked=cfg[key];input.disabled=(key==='enabled'&&!cap.available&&!cfg.enabled)||(key==='push_enabled'&&!cap.push_available&&!cfg.push_enabled);input.onchange=()=>cfg[key]=input.checked;field(key,input);}
  const reminder=node('input');reminder.type='checkbox';reminder.checked=cfg.reminder_enabled;reminder.disabled=!cap.reminder_available&&!cfg.reminder_enabled;reminder.onchange=()=>cfg.reminder_enabled=reminder.checked;field('reminder_enabled',reminder);
  group.append(node('p',t(cap.reminder_available?'sms_reminder_hint':'sms_reminder_missing'),'hint'));
  const offsets=node('input');offsets.type='text';offsets.value=cfg.reminder_offsets.join(', ');offsets.oninput=()=>cfg.reminder_offsets=offsets.value.split(',').map(s=>Number(s.trim()));field('reminder_offsets',offsets);
  const lifecycleGroup=group;const deliveryGroup=node('section',undefined,'notification-group');deliveryGroup.append(node('h3',t('sms_delivery')));root.append(deliveryGroup);group=deliveryGroup;
  const sender=node('select');const empty=node('option',t('study_none'));empty.value='';sender.append(empty);for(const value of new Set([...cap.senders,...(cfg.sender?[cfg.sender]:[])])){const option=node('option',value);option.value=value;sender.append(option);}sender.dir='ltr';sender.value=cfg.sender;sender.onchange=()=>cfg.sender=sender.value;field('sender',sender);
  group=lifecycleGroup;const push=node('select');const noPush=node('option',t('study_none'));noPush.value='';push.append(noPush);for(const value of new Set([...cap.push_services,...(cfg.push_service?[cfg.push_service]:[])])){const option=node('option',value);option.value=value;push.append(option);}push.value=cfg.push_service;push.onchange=()=>cfg.push_service=push.value;field('push_service',push);
  const recipient=node('input');recipient.dir='ltr';recipient.type='tel';recipient.autocomplete='off';recipient.value=cfg.recipient;recipient.placeholder='+…';recipient.oninput=()=>cfg.recipient=recipient.value.trim();field('recipient',recipient);
  group=deliveryGroup;const language=node('select');for(const [value,label] of [['en','English'],['he','עברית']]){const option=node('option',label);option.value=value;language.append(option);}language.value=cfg.language;language.onchange=()=>cfg.language=language.value;field('language',language);
  const save=node('button',t('sms_save'));save.type='button';save.onclick=async()=>{save.disabled=true;try{await api({op:'sms_save',settings:cfg});await show();status.textContent=t('sms_saved');}catch{status.textContent=t('sms_error');}finally{save.disabled=false;}};root.append(save);
  const refresh=node('button',t('sms_refresh'));refresh.type='button';refresh.onclick=show;root.append(refresh);
  if(data.error||data.reminder_error)root.append(node('p',t('sms_error'),'error'));
  if(data.events.length){root.append(node('h3',t('sms_recent')));for(const e of data.events)root.append(node('p',`${e.channel==='push'?t('sms_push_enabled'):t('sms_enabled')} · ${e.at}${e.target?' · '+e.target:''} · ${e.run_id.slice(0,8)} · ${t('sms_'+e.event)} · ${t('sms_status_'+e.status)}`));}
  root.append(status);
 }catch{root.replaceChildren(node('p',t('sms_error'),'error'));}};
 show();
}

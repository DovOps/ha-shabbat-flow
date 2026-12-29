import {localDateTimeCandidates,localDateTimeValue,zonedISO} from './period-model.mjs';

export function validFinishes(rules){
  return !!rules && typeof rules==='object' && !Array.isArray(rules) && Object.keys(rules).length>0 &&
    Object.entries(rules).every(([key,r])=>{
      if(!['family','hosting'].includes(key)||!['fixed','duration','cap'].includes(r?.mode))return false;
      const clock=r.mode!=='duration',duration=r.mode==='duration'||(r.mode==='cap'&&Object.hasOwn(r,'minutes'));
      return Object.keys(r).length===1+Number(clock)+Number(duration) &&
        (!clock||(typeof r.clock==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(r.clock))) &&
        (!duration||(Number.isInteger(r.minutes)&&r.minutes>=15&&r.minutes<=840));
    });
}

export function finishTime(start,end,rule,zone){
  if(!rule)return end;
  if(!validFinishes({family:rule})||!Number.isFinite(Date.parse(start)))return null;
  let result=rule.minutes?Date.parse(start)+rule.minutes*60000:Date.parse(end);
  if(rule.clock){
    const date=localDateTimeValue(start,zone).slice(0,10);
    const choices=localDateTimeCandidates(date+'T'+rule.clock,zone);
    if(choices.length!==1)return null;
    const cutoff=Date.parse(choices[0]);
    result=rule.mode==='fixed'?cutoff:Math.min(result,cutoff);
  }
  return result>Date.parse(start)?zonedISO(result,zone):null;
}

export function setFinish(plan,id,choice,rule){
  const flex=plan.flex??={version:1,windows:[],meals:[],overrides:[],feedback:[]};
  let entry=flex.meals.find(m=>m.id===id);
  if(!entry){entry={id};flex.meals.push(entry);}
  const rules=entry.finishes??={};
  if(rule)rules[choice]=structuredClone(rule);
  else delete rules[choice];
  if(!Object.keys(rules).length)delete entry.finishes;
  if(!entry.finishes&&!entry.preset)flex.meals=flex.meals.filter(m=>m!==entry);
}

const labels={
  planned:['Use planned end','לפי הסיום המתוכנן'],
  duration:['Duration from start','משך מההתחלה'],
  fixed:['Finish exactly at','סיום בשעה קבועה'],
  cap:['Finish no later than','סיום לכל המאוחר'],
  time:['Local time on start date','שעה מקומית ביום ההתחלה'],
  minutes:['Total minutes from start','סך דקות מההתחלה'],
  optional:['Blank uses the planned end','שדה ריק משתמש בסיום המתוכנן'],
  note:['Includes cleanup. Other schedules may keep devices on.','כולל פינוי. תוכניות אחרות עשויות להשאיר מכשירים פועלים.'],
  error:['Choose a valid local finish after the start.','יש לבחור שעת סיום מקומית תקינה אחרי ההתחלה.'],
  short:['Less than an hour remains. Check this window.','נותרה פחות משעה. יש לבדוק את החלון.'],
  weekly:['Finish this week','סיום השבוע'],
  total:['min total','דקות בסך הכול'],
};
export function finishEditor({lang,rule,title,onChange,start,end,zone,meal=true}){
  const t=k=>labels[k][lang==='he'?1:0];
  const make=(tag,text)=>{const n=document.createElement(tag);if(text)n.textContent=text;return n;};
  const root=make('details'),summary=make('summary'),mode=make('select'),time=make('input'),minutes=make('input');
  root.className='finish-editor';
  root.append(summary);
  function field(label,control){
    const row=make('label');row.className='field';row.append(make('span',label),control);root.append(row);return row;
  }
  for(const key of ['planned','duration','fixed','cap']){
    const o=make('option',t(key));o.value=key;mode.append(o);
  }
  mode.value=rule?.mode??'planned';
  field(title??t('weekly'),mode);
  time.type='time';time.value=rule?.clock??'';
  minutes.type='number';minutes.min=15;minutes.max=840;minutes.value=rule?.minutes??'';
  const timeRow=field(t('time'),time),minuteRow=field(t('minutes'),minutes);
  const optional=make('small',t('optional')),preview=make('p');
  preview.setAttribute('aria-live','polite');
  root.append(optional,preview);
  if(meal)root.append(make('small',t('note')));
  root.refreshFinish=(newStart,newEnd)=>{
    start=newStart;
    end=newEnd;
    update(false);
  };
  function update(write){
    const m=mode.value,clock=m==='fixed'||m==='cap',length=m==='duration'||m==='cap';
    timeRow.hidden=time.disabled=!clock;time.required=clock;
    minuteRow.hidden=minutes.disabled=!length;minutes.required=m==='duration';
    optional.hidden=m!=='cap';
    const next=m==='planned'?null:{mode:m};
    if(clock)next.clock=time.value;
    if(length&&(minutes.value||minutes.required))next.minutes=Number(minutes.value);
    const parts=[title??t('weekly'),t(m)];
    if(next?.clock)parts.push(next.clock);
    if(next?.minutes)parts.push(next.minutes+' '+t('total'));
    preview.textContent='';
    if(start&&end){
      const actual=finishTime(start,end,next,zone);
      if(actual){
        const local=localDateTimeValue(actual,zone);
        const sameDay=local.slice(0,10)===localDateTimeValue(start,zone).slice(0,10);
        parts.push('→ '+local.slice(sameDay?11:0,16).replace('T',' '));
        if(meal&&next&&Date.parse(actual)-Date.parse(start)<3600000)preview.textContent=t('short');
      }else preview.textContent=t('error');
    }
    summary.textContent=parts.join(' · ');
    if(preview.textContent)root.open=true;
    if(write)onChange(next);
  }
  mode.onchange=()=>update(true);
  time.oninput=minutes.oninput=()=>update(true);
  // Some native time pickers emit only change when a selection is committed.
  time.onchange=minutes.onchange=()=>update(true);
  update(false);
  return root;
}

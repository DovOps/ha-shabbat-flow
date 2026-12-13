import {renderTemporarySummary} from './temporary-usage.mjs';
import {renderCoverage} from './ux-state.mjs';
export const label=(value,lang='en')=>typeof value==='object'&&value!==null?(value[lang]??value.en??Object.values(value)[0]??''):String(value??'');
export function intervals(data,id){
 const events=data.events.filter(e=>e.device===id).sort((a,b)=>Date.parse(a.utc)-Date.parse(b.utc)),rows=[];
 let start=Date.parse(data.start),kind='unchanged';const end=Date.parse(data.end);
 for(const e of events){const at=Math.max(start,Math.min(end,Date.parse(e.utc)));if(at>start)rows.push({start,end:at,kind});kind=e.kind==='window_off'?'off':e.kind;start=at;}
 if(start<end)rows.push({start,end,kind});return rows;
}
export function model(data,lang='en',room='',category=''){
 const devices=data.devices.filter(d=>(!room||label(d.room,lang)===room)&&(!category||d.category===category)).sort((a,b)=>label(a.room,lang).localeCompare(label(b.room,lang),lang)||label(a.label,lang).localeCompare(label(b.label,lang),lang));
 const ids=new Set(devices.map(d=>d.id));return {devices,events:data.events.filter(e=>ids.has(e.device)).sort((a,b)=>Date.parse(a.utc)-Date.parse(b.utc))};
}
export function thermalText(d,w){
 const v=d.thermal;if(!v)return d.mode?w[d.mode]??d.mode:'';
 return [w[d.mode]??d.mode,v.target_source==='live'?w.live_target:`${w.target}: ${v.target??v.target_temperature??'—'}°${v.unit}`,`${w.start_delta}: ${v.start_delta}°${v.unit}`,`${w.stop_delta}: ${v.stop_delta}°${v.unit}`,`${w.min_on}: ${v.minimum_on} ${w.minutes}`,`${w.min_off}: ${v.minimum_off} ${w.minutes}`].filter(Boolean).join(' · ');
}
export function renderPlan(root,data,w,lang='en',filters={}){
 const node=(tag,text,cls)=>{const e=root.ownerDocument.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
 const fmt=(v,full=true)=>new Intl.DateTimeFormat(lang,{timeZone:data.timezone,...(full?{weekday:'short',day:'numeric',month:'short'}:{}),hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(new Date(v));
 const {devices,events}=model(data,lang,filters.room,filters.category);root.replaceChildren();
 const hero=node('section',undefined,'armed-hero');hero.append(node('p',w[data.status]??data.status,'armed-status'),node('h1',data.status==='replaced'?w.history_title:w.title),node('p',data.status==='replaced'?w.history_subtitle:w.subtitle),node('p',`${fmt(data.start)} — ${fmt(data.end)} · ${data.timezone}`,'armed-dates'),node('p',w.frozen));
 const metrics=node('div',undefined,'armed-metrics');for(const [n,key]of [[data.events.length,'actions'],[data.devices.length,'devices'],[new Set(data.devices.map(d=>label(d.room,lang))).size,'rooms']]){const m=node('div');m.append(node('strong',String(n)),node('span',w[key]));metrics.append(m);}hero.append(metrics);for(const anchor of data.anchors??[]){const a=node('p',undefined,'armed-anchors');for(const key of ['candle_lighting','sunrise'])if(anchor[key])a.append(node('span',`${w[key]}: ${fmt(anchor[key])}`));hero.append(a);}root.append(hero);
 root.append(renderTemporarySummary({node,lang,assignments:data.temporary_usage??[],timezone:data.timezone,result:{temporary_usage:{assignments:data.temporary_usage??[],reconciled:data.temporary_reconciled??[]}}}));
 root.append(node('p',w.intent,'armed-note'));
 if(data.coverage)root.append(renderCoverage(data.coverage,lang,node,undefined,true));
 if(!devices.length){root.append(node('p',w.empty));return;}
 const timeline=node('section');timeline.append(node('h2',w.timeline),node('p',w.legend,'armed-note'));
 const start=Date.parse(data.start),duration=Date.parse(data.end)-start;
 let lastRoom='';
 for(const d of devices){const room=label(d.room,lang);if(room!==lastRoom){timeline.append(node('h3',room,'armed-room'));lastRoom=room;}
  const row=node('article',undefined,'armed-device'),heading=node('div',undefined,'armed-device-title');heading.append(node('strong',label(d.label,lang)),node('span',w[d.category]));row.append(heading);
  const rail=node('div',undefined,'armed-rail');rail.dir='ltr';rail.setAttribute('role','img');
  const spans=intervals(data,d.id);rail.setAttribute('aria-label',spans.map(i=>`${fmt(i.start)} — ${fmt(i.end)}: ${w[i.kind]??i.kind}`).join('; '));
  for(const i of spans){const band=node('div',undefined,'armed-band '+i.kind);band.style.left=((i.start-start)/duration*100)+'%';band.style.width=((i.end-i.start)/duration*100)+'%';band.title=`${fmt(i.start)} — ${fmt(i.end)} · ${w[i.kind]??i.kind}`;rail.append(band);}
  const ticks=node('div',undefined,'armed-ticks');ticks.dir='ltr';for(let i=0;i<=4;i++)ticks.append(node('span',fmt(start+duration*i/4,i===0||i===4)));row.append(rail,ticks);
  const schedule=node('p',undefined,'armed-sequence');const es=events.filter(e=>e.device===d.id);for(const e of es)schedule.append(node('span',`${fmt(e.utc)}  ${w[e.kind]??e.kind}`,'armed-step '+e.kind));row.append(schedule);
  const policy=thermalText(d,w);if(policy)row.append(node('p',policy,'armed-policy'));if(d.platform?.name)row.append(node('p',`${w.shared}: ${d.platform.name} · ${w[d.platform.mode]??d.platform.mode}`,'armed-policy'));
  if(d.platform?.stop_conflicts)row.append(node('p',w.stop_conflicts,'armed-policy'));
  if(d.blocked)row.append(node('p',w.blocked_device+' · '+d.blocked,'armed-warning'));
  if(d.external_off)row.append(node('p',w.external_off,'armed-policy'));
  if(es.at(-1)?.state==='on'&&!d.suppressed&&!d.external_off)row.append(node('p',w.no_off,'armed-warning'));timeline.append(row);
 }
 root.append(timeline);if(devices.some(d=>d.thermal))root.append(node('p',w.thermal_hint,'armed-note'));
 const chronology=node('section');chronology.append(node('h2',w.chronological));const byId=new Map(devices.map(d=>[d.id,d]));let at='',group;
 for(const e of events){if(e.utc!==at){group=node('section',undefined,'armed-moment');group.append(node('h3',fmt(e.utc)));chronology.append(group);at=e.utc;}
  const d=byId.get(e.device),row=node('p',undefined,'armed-event');row.append(node('span',w[e.kind]??e.kind,'armed-pill '+e.kind),node('span',`${label(d.room,lang)} · ${label(d.label,lang)}`));if(e.outcome)row.append(node('small',`${w.outcome}: ${e.outcome}`));group.append(row);
 }
 root.append(chronology,node('p',`${w.identity}: ${data.id} · ${data.revision} · ${data.snapshot_hash.slice(0,12)}`,'armed-note'));if(data.excluded_count)root.append(node('p',`${data.excluded_count} · ${w.excluded}`,'armed-note'));
}

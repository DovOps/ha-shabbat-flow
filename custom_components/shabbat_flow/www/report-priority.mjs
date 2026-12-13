import {journeyWords} from './journey-words.mjs';
export function reportPriority(performance,language,node){
 const w=journeyWords[language],root=node('section',undefined,'report-priority'),totals=performance?.totals??performance;
 root.append(node('h2',w.differences));
 for(const [key,label]of [['mismatched','different'],['unknown','unknown']])root.append(node('p',w[label]+': '+(Number.isFinite(totals?.[key])?totals[key]+' '+w.minutes:'—')));
 root.append(node('p',w.evidence,'hint'));return root;
}

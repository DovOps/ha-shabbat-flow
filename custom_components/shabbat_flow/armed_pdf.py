"""Printable frozen-plan timeline and exact actions, using existing fonts only."""
import io,json
from datetime import datetime
from zoneinfo import ZoneInfo
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Flowable,Spacer,Table,TableStyle,KeepTogether,PageBreak
from .pdf_render import ROOT,Text,get_display

COLORS={'on':'#087d7b','off':'#dfe7ea','window_on':'#b8a0dc','window_off':'#dfe7ea','suppressed':'#f7d3c5','unchanged':'#f1f4f5'}
def instant(v):return datetime.fromisoformat(v.replace('Z','+00:00')).timestamp()
def label(v,lang):return v.get(lang,v.get('en',next(iter(v.values()),''))) if isinstance(v,dict) else str(v)

class Band(Flowable):
    def __init__(self,data,events,lang):super().__init__();self.data=data;self.events=events;self.lang=lang;self.height=35
    def wrap(self,width,height):self.width=width;return width,self.height
    def draw(self):
        c=self.canv;a,b=instant(self.data['start']),instant(self.data['end']);duration=max(1,b-a);last=a;kind='unchanged';spans=[]
        for e in self.events:
            at=max(last,min(b,instant(e['utc'])))
            if at>last:spans.append((last,at,kind))
            last=at;kind=e['kind']
        if last<b:spans.append((last,b,kind))
        for start,end,kind in spans:
            x=(start-a)/duration*self.width;w=(end-start)/duration*self.width
            c.setFillColor(colors.HexColor(COLORS[kind]));c.rect(x,19,w,14,fill=1,stroke=0)
            if kind=='unchanged':
                c.setStrokeColor(colors.HexColor('#bdcdd1'))
                for xx in range(int(x),int(x+w),7):c.line(xx,19,min(xx+7,x+w),33)
        c.setFont('SF',7);c.setFillColor(colors.HexColor('#526c76'));zone=ZoneInfo(self.data['timezone'])
        for i in range(5):
            value=datetime.fromtimestamp(a+duration*i/4,zone).strftime('%d/%m %H:%M' if i in (0,4) else '%H:%M')
            x=self.width*i/4
            (c.drawString if i==0 else c.drawRightString if i==4 else c.drawCentredString)(x,6,value)


def render(data,lang):
    for name,file in [('SF','DejaVuSans.ttf'),('SFBold','DejaVuSans-Bold.ttf')]:
        if name not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont(name,str(ROOT/'fonts'/file)))
    w=json.loads((ROOT/'www/armed-plan-i18n.json').read_text())[lang];zone=ZoneInfo(data['timezone'])
    fmt=lambda at:datetime.fromtimestamp(instant(at),zone).strftime('%d/%m %H:%M')
    story=[];out=io.BytesIO();width=A4[0]-72
    def text(v,size=9,bold=False):return Text(v,lang,size,bold)
    def add(v,size=9,bold=False):story.extend([text(v,size,bold),Spacer(1,7)])
    add('Shabbat Flow',12,True);add(w[data['status']],12,True);add(w['history_title'] if data['status']=='replaced' else w['title'],25,True);add(w['history_subtitle'] if data['status']=='replaced' else w['subtitle'],11)
    add(f"{fmt(data['start'])} - {fmt(data['end'])} | {data['timezone']}",11,True)
    add(w['captured']+': '+datetime.now(zone).strftime('%d/%m/%Y %H:%M'));add(w['static_hint']);add(w['frozen'])
    metrics=Table([[text(str(len(data['events']))+' '+w['actions'],12,True),text(str(len(data['devices']))+' '+w['devices'],12,True),text(str(len({label(d['room'],lang) for d in data['devices']}))+' '+w['rooms'],12,True)]],colWidths=[width/3]*3)
    metrics.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#e6f2ef')),('TOPPADDING',(0,0),(-1,-1),12),('BOTTOMPADDING',(0,0),(-1,-1),12)]));story.extend([metrics,Spacer(1,13)])
    for anchor in data.get('anchors',[]):
        add(' | '.join(w[k]+': '+fmt(anchor[k]) for k in ('candle_lighting','sunrise') if anchor.get(k)),9,True)
    for item in data.get('temporary_usage',[]):
        add(w['temporary_title']+' · '+label(item['room_label'],lang),12,True)
        add(w['temporary_sleeping']+' · '+fmt(item['start'])+' - '+fmt(item['end']))
        add(w['temporary_'+item['lighting']]+' · '+w['temporary_'+('sleeping_hvac' if item['hvac']=='sleeping' else item['hvac'])])
        if item.get('sleep_source_label'):add(w['temporary_source']+': '+label(item['sleep_source_label'],lang))
        if item.get('preserve_night'):add(w['temporary_night']+': '+', '.join(label(item.get('night_labels',{}).get(k,k),lang) for k in item['preserve_night']))
        if item.get('note'):add(item['note'])
        add(w['temporary_restore'])
    if data.get('temporary_reconciled'):
        add(w['temporary_reconciled'],11,True)
        for entry in data['temporary_reconciled']:add(label(entry['label'],lang)+' · '+fmt(entry['utc']))
    add(w['intent']);add(w['timeline'],17,True);add(w['legend'])
    devices=sorted(data['devices'],key=lambda d:(label(d['room'],lang),label(d['label'],lang)));last_room=None
    for d in devices:
        rows=[];room=label(d['room'],lang)
        if room!=last_room:rows.extend([Spacer(1,10),text(room,13,True),Spacer(1,6)]);last_room=room
        es=[e for e in data['events'] if e['device']==d['id']]
        rows.extend([text(label(d['label'],lang),10,True),Spacer(1,3),Band(data,es,lang)])
        rows.extend([text(' | '.join(fmt(e['utc'])+' '+w[e['kind']] for e in es),8),Spacer(1,5)])
        if d['mode']:rows.append(text(w.get(d['mode'],d['mode']),9,True))
        if d['thermal']:
            t=d['thermal'];target=w['live_target'] if t['target_source']=='live' else w['target']+': '+str(t.get('target',t.get('target_temperature','—')))+'°'+t['unit']
            rows.extend([text(target+f" | {w['start_delta']}: {t['start_delta']}°{t['unit']} | {w['stop_delta']}: {t['stop_delta']}°{t['unit']}",8),text(f"{w['min_on']}: {t['minimum_on']} {w['minutes']} | {w['min_off']}: {t['minimum_off']} {w['minutes']}",8)])
        if d['blocked']:rows.append(text(w['blocked_device']+': '+d['blocked'],8,True))
        if d.get('external_off'):rows.append(text(w['external_off'],8,True))
        if es and es[-1]['state']=='on' and not d['suppressed'] and not d.get('external_off'):rows.append(text(w['no_off'],8,True))
        rows.append(Spacer(1,9));story.append(KeepTogether(rows))
    if any(d['thermal'] for d in devices):add(w['thermal_hint'])
    platforms={d['platform'].get('name'):d['platform'].get('mode') for d in devices if d['platform']}
    for name,mode in platforms.items():add(w['shared']+': '+name+' | '+w.get(mode,mode),9,True)
    if any(d['platform'].get('stop_conflicts') for d in devices):add(w['stop_conflicts'],9)
    if not data.get('temporary_usage'):story.append(PageBreak())
    else:story.append(Spacer(1,16))
    add(w['chronological'],19,True)
    by_id={d['id']:d for d in devices};rows=[[w['time'],w['room'],w['device'],w['action']]]
    for e in data['events']:
        d=by_id[e['device']];action=w[e['kind']]+(' · '+w['outcome']+': '+e['outcome'] if e['outcome'] else '')
        rows.append([fmt(e['utc']),label(d['room'],lang),label(d['label'],lang),action])
    widths=[74,106,170,width-350]
    if lang=='he':rows=[list(reversed(r)) for r in rows];widths.reverse()
    table=Table([[text(v,8,i==0) for v in row] for i,row in enumerate(rows)],colWidths=widths,repeatRows=1,splitByRow=1,splitInRow=1)
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#d6ece8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f7f7')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#087d7b'))]));story.append(table)
    add(w['identity']+': '+data['id']+' | '+str(data['revision'])+' | '+data['snapshot_hash'][:12],7)
    if data['excluded_count']:add(str(data['excluded_count'])+' · '+w['excluded'],8)
    def footer(c,doc):
        c.saveState();c.setFont('SF',7);c.setFillColor(colors.HexColor('#526c76'));c.drawString(36,20,'Shabbat Flow | '+data['id'][:8]+' | '+fmt(data['start'])+' - '+fmt(data['end']));c.drawRightString(A4[0]-36,20,str(doc.page));c.restoreState()
    SimpleDocTemplate(out,pagesize=A4,rightMargin=36,leftMargin=36,topMargin=30,bottomMargin=36,title=w['title'],author='Shabbat Flow').build(story,onFirstPage=footer,onLaterPages=footer)
    return out.getvalue()

"""Fictional replacement lineage, never inferred from matching period dates."""
from copy import deepcopy
import pytest
from test_integration import host, observation_bundle
from custom_components.shabbat_flow.reports import replacement_summary


def test_retained_lineage_terminal_missing_cycle_and_nonmutation():
    runs={'a':{'status':'replaced','replaced_by':'b'},'b':{'status':'replaced','replaced_by':'c'},'c':{'status':'completed'}}
    before=deepcopy(runs)
    assert replacement_summary(runs,'a')=={'state':'available','id':'c','status':'completed'}
    assert replacement_summary(runs,'c') is None
    assert runs==before
    del runs['c']
    assert replacement_summary(runs,'a')=={'state':'unavailable','id':None}
    runs['b']['replaced_by']='a'
    assert replacement_summary(runs,'a')['state']=='unavailable'
    del runs['a']['replaced_by']
    assert replacement_summary(runs,'a')['state']=='unavailable'


@pytest.mark.asyncio
async def test_reports_and_export_expose_same_readonly_successor(host):
    from custom_components.shabbat_flow.observe import DEFAULT_POLICY
    from custom_components.shabbat_flow.ownership import instant
    hass,_=host;bundle,_=observation_bundle(hass)
    observer=hass.data['shabbat_flow']['observer']
    run=await observer.start(bundle,DEFAULT_POLICY,'history-fixture-001','admin',now=instant(bundle['plan']['snapshot']['preparation_start']))
    current=observer.data['runs'][run['id']]
    old=deepcopy(current);old.update(id='b'*32,status='replaced',replaced_by=run['id'])
    observer.data['runs'][old['id']]=old
    before=deepcopy(observer.data)
    exported=observer.export(old['id']);listed=next(r for r in observer.reports()['runs'] if r['id']==old['id'])
    assert listed['replacement']==exported['replacement']
    assert listed['replacement']['id']==run['id'] and listed['created_at']==old['created_at']
    assert observer.data==before

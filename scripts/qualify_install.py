"""Qualify a public release in a fresh, loopback-only HA instance; no live HA access."""
import argparse, asyncio, hashlib, io, json, logging, os, re, sys, tempfile, urllib.request, zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import aiohttp
from awesomeversion import AwesomeVersion
from homeassistant.core import HomeAssistant
from homeassistant import loader
from homeassistant.bootstrap import async_from_config_dict
from homeassistant.components.marketplace.repositories.base import RepositoryArchive, RepositoryManifest
from homeassistant.components.marketplace.repositories.integration import IntegrationRepository

logging.basicConfig(level=logging.WARNING)
parser=argparse.ArgumentParser()
parser.add_argument('--tag',required=True)
parser.add_argument('--report',type=Path,required=True)
args=parser.parse_args()
if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+',args.tag):raise ValueError('Expected vMAJOR.MINOR.PATCH')
TAG=args.tag
VERSION_EXPECTED=TAG[1:]
WORK=Path(tempfile.mkdtemp(prefix='shabbat-flow-public-install-'))
def fetch(url):
    headers={'User-Agent':'ShabbatFlow-install-qualification'}
    if url.startswith('https://api.github.com/repos/DovOps/ha-shabbat-flow/releases/tags/') and os.environ.get('GH_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as r:return r.read()
async def main():
    release=json.loads(await asyncio.to_thread(fetch,f'https://api.github.com/repos/DovOps/ha-shabbat-flow/releases/tags/{TAG}'))
    assert not release['draft'] and not release['prerelease']
    assets={a['name']:a['browser_download_url'] for a in release['assets']}
    package=await asyncio.to_thread(fetch,assets[f'shabbat-flow-{VERSION_EXPECTED}.zip'])
    checksum=(await asyncio.to_thread(fetch,assets[f'shabbat-flow-{VERSION_EXPECTED}.zip.sha256'])).decode().split()[0]
    assert hashlib.sha256(package).hexdigest()==checksum
    source=await asyncio.to_thread(fetch,f'https://github.com/DovOps/ha-shabbat-flow/archive/refs/tags/{TAG}.zip')
    source_zip=zipfile.ZipFile(io.BytesIO(source));prefix=source_zip.namelist()[0].split('/')[0]+'/'
    manifest=json.loads(source_zip.read(prefix+'hacs.json'))
    archive=RepositoryArchive(source)
    config=WORK/'config';config.mkdir()
    hass=HomeAssistant(str(config))
    loader.async_setup(hass)
    try:
        manager=SimpleNamespace(configuration=SimpleNamespace(plugin_path='www/community',theme_path='themes'),hass=hass,core=SimpleNamespace(config_path=str(config)),repositories=SimpleNamespace(list_installed=[]),async_dispatch=Mock(),version=AwesomeVersion('2026.12.2'))
        repo=IntegrationRepository(manager,'DovOps/ha-shabbat-flow')
        repo.data.domain='shabbat_flow';repo.data.config_flow=True;repo.content.path.local=repo.localpath
        async def download(url,**kwargs):return await asyncio.to_thread(fetch,'https://github.com/'+url.path)
        manager.async_download_file=download
        archive=await repo._async_download_archive(TAG)
        repo.repository_manifest=RepositoryManifest.from_dict(manifest)
        repo.tree=archive.tree;repo.treefiles=[e.path for e in archive.tree];repo.resolve_content()
        repo._check_minimum_version(repo.repository_manifest)
        await repo._async_write_content(lambda:repo._async_write_archive_content(archive))
        with zipfile.ZipFile(io.BytesIO(package)) as z:
            for name in z.namelist():assert (config/name).read_bytes()==z.read(name),name
            file_count=len(z.namelist())
        print('Published package checksum and Marketplace-installed files verified',file_count,flush=True)
        sys.path.insert(0,str(config))
        (config/'configuration.yaml').write_text('homeassistant:\n  name: Qualification fixture\n')
        cfg={'homeassistant':{'name':'Qualification fixture','latitude':0,'longitude':0,'elevation':0,'unit_system':'metric','time_zone':'UTC'},'http':{'server_host':'127.0.0.1','server_port':18123},'api':{},'frontend':{},'config':{}}
        assert await async_from_config_dict(cfg,hass) is not None
        await hass.async_start()
        user=await hass.auth.async_create_user('Qualification owner',group_ids=['system-admin'])
        refresh=await hass.auth.async_create_refresh_token(user,client_id="http://127.0.0.1:18123/")
        token=hass.auth.async_create_access_token(refresh)
        form=await hass.config_entries.flow.async_init('shabbat_flow',context={'source':'user'})
        assert form['type']=='form',form
        result=await hass.config_entries.flow.async_configure(form['flow_id'],{})
        assert result['type']=='create_entry',result
        await hass.async_block_till_done()
        entry=result['result'];assert entry.state.value=='loaded',entry.state
        from custom_components.shabbat_flow.const import VERSION,STATIC
        assert VERSION==VERSION_EXPECTED
        from custom_components import shabbat_flow
        assert Path(shabbat_flow.__file__).resolve().is_relative_to(config.resolve())
        data=hass.data['shabbat_flow'];assert data.get('registered') and data.get('entry')
        async with aiohttp.ClientSession() as session:
            async with session.get('http://127.0.0.1:18123/api/shabbat_flow/catalog') as r:assert r.status==401,r.status
            headers={'Authorization':'Bearer '+token}
            for endpoint in ['catalog','sample','household','calendar','execution','rehearsal']:
                async with session.get('http://127.0.0.1:18123/api/shabbat_flow/'+endpoint,headers=headers) as r:
                    value=await r.json();assert r.status==200,(endpoint,r.status,value)
            for path in ['panel.js','period.html','period-i18n.json']:
                async with session.get('http://127.0.0.1:18123'+STATIC+'/'+path,headers=headers) as r:
                    served=await r.read();assert r.status==200,(path,r.status)
                    assert served==(config/'custom_components/shabbat_flow/www'/path).read_bytes()
        duplicate=await hass.config_entries.flow.async_init('shabbat_flow',context={'source':'user'})
        assert duplicate['type']=='abort' and duplicate['reason']=='single_instance_allowed'
        report={'release':release['html_url'],'version':VERSION,'ha':'2026.12.2','checksum':checksum,'files':file_count,'fresh_config_flow':'passed','state':entry.state.value,'authenticated_apis':'passed','unauthenticated_denied':True,'served_assets':'byte-identical','duplicate_setup':'rejected','live_ha_accessed':False}
        args.report.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report),flush=True)
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_stop(force=True)
        print('REPORT',args.report,flush=True)
    finally:
        await hass.async_stop(force=True)
asyncio.run(main())

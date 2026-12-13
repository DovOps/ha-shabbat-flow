"""Actual HA Marketplace writer; synthetic archive/HA directory, no GitHub/live HA."""
import io
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import zipfile
import pytest
from awesomeversion import AwesomeVersion
from homeassistant.core import HomeAssistant

marketplace = pytest.importorskip('homeassistant.components.marketplace')
from homeassistant.components.marketplace.repositories.base import RepositoryArchive, RepositoryManifest
from homeassistant.components.marketplace.repositories.integration import IntegrationRepository
from homeassistant.components.marketplace.exceptions import MarketplaceError

ROOT=Path(__file__).resolve().parents[2]


def source_archive(version=None):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for p in (ROOT/'custom_components/shabbat_flow').rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            content=p.read_bytes()
            if p.name=='manifest.json' and version:
                m=json.loads(content);m['version']=version;content=json.dumps(m).encode()
            z.writestr('fixture-release/'+p.relative_to(ROOT).as_posix(),content)
        z.writestr('fixture-release/hacs.json',(ROOT/'hacs.json').read_bytes())
    return RepositoryArchive(out.getvalue())


def repository(hass,tmp_path):
    manager=SimpleNamespace(configuration=SimpleNamespace(plugin_path='www/community',theme_path='themes'),hass=hass,core=SimpleNamespace(config_path=str(tmp_path)),repositories=SimpleNamespace(list_installed=[]),async_dispatch=Mock(),version=AwesomeVersion('2026.12.2'))
    repo=IntegrationRepository(manager,'example/shabbat-flow')
    repo.data.domain='shabbat_flow';repo.data.config_flow=True
    repo.content.path.local=repo.localpath
    repo.repository_manifest=RepositoryManifest.from_dict(json.loads((ROOT/'hacs.json').read_text()))
    archive=source_archive();repo.tree=archive.tree;repo.treefiles=[e.path for e in archive.tree]
    repo.resolve_content()
    return repo


@pytest.mark.asyncio
async def test_marketplace_install_upgrade_and_rollback_preserve_saved_stores(tmp_path):
    hass=HomeAssistant(str(tmp_path));repo=repository(hass,tmp_path)
    store=tmp_path/'.storage';store.mkdir()
    snapshots={name:json.dumps({'fictional':True,'saved_schedule':'unchanged'}).encode() for name in ('household','execution','observe','rehearsal','notifications')}
    for name,value in snapshots.items():(store/('shabbat_flow.'+name)).write_bytes(value)
    try:
        repo._check_minimum_version(repo.repository_manifest)
        await repo._async_write_content(lambda:repo._async_write_archive_content(source_archive('0.39.0')))
        target=Path(repo.localpath)
        assert json.loads((target/'manifest.json').read_text())['version']=='0.39.0'
        (target/'obsolete-file.txt').write_text('old release artifact')
        repo.data.installed=True
        await repo._async_write_content(lambda:repo._async_write_archive_content(source_archive()))
        assert not (target/'obsolete-file.txt').exists()
        for p in (ROOT/'custom_components/shabbat_flow').rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                assert (target/p.relative_to(ROOT/'custom_components/shabbat_flow')).read_bytes()==p.read_bytes()
        assert (target/'LICENSE').read_bytes()==(ROOT/'LICENSE').read_bytes()
        before={p.relative_to(target):p.read_bytes() for p in target.rglob('*') if p.is_file()}
        async def broken_download():
            target.mkdir(parents=True,exist_ok=True)
            (target/'partial').write_text('incomplete')
            raise OSError('synthetic interrupted download')
        with pytest.raises(MarketplaceError):await repo._async_write_content(broken_download)
        assert {p.relative_to(target):p.read_bytes() for p in target.rglob('*') if p.is_file()}==before
        for name,value in snapshots.items():assert (store/('shabbat_flow.'+name)).read_bytes()==value
        repo.marketplace.version=AwesomeVersion('2026.8.1')
        with pytest.raises(MarketplaceError):repo._check_minimum_version(repo.repository_manifest)
    finally:await hass.async_stop(force=True)

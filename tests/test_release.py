"""Release gates use only synthetic metadata and temporary packages."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec=importlib.util.spec_from_file_location('release',Path(__file__).resolve().parents[1]/'scripts/release.py')
release=importlib.util.module_from_spec(spec);spec.loader.exec_module(release)


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.manifest=self.root/'custom_components/shabbat_flow/manifest.json'
        self.manifest.parent.mkdir(parents=True);self.manifest.write_text('{"version":"1.2.3"}')
        notes=self.root/'docs/releases';notes.mkdir(parents=True)
        (notes/'1.2.3.md').write_text('# 1.2.3\n\nReviewed changes.\n')
        self.dist=self.root/'dist';self.dist.mkdir()
        self.archive=self.dist/'shabbat-flow-1.2.3.zip'

    def package(self, extra=None):
        with zipfile.ZipFile(self.archive,'w') as z:
            z.writestr('custom_components/shabbat_flow/manifest.json',self.manifest.read_bytes())
            if extra:z.writestr(extra,'invalid')
        self.archive.with_suffix('.zip.sha256').write_text(hashlib.sha256(self.archive.read_bytes()).hexdigest()+'  '+self.archive.name+'\n')

    def test_exact_tag_notes_and_artifact(self):
        self.package()
        self.assertEqual(release.validate_release('v1.2.3',self.root,self.dist),'1.2.3')

    def test_wrong_tag_version_or_notes_blocks(self):
        for tag in ('main','v01.2.3','v1.2.3-rc1','v1.2.4','v1.2.3\n'):
            with self.assertRaises(ValueError):release.validate_release(tag,self.root)
        (self.root/'docs/releases/1.2.3.md').unlink()
        with self.assertRaises(ValueError):release.validate_release('v1.2.3',self.root)

    def test_corrupt_or_unexpected_package_blocks(self):
        self.package();self.archive.write_bytes(self.archive.read_bytes()+b'changed')
        with self.assertRaises(ValueError):release.validate_release('v1.2.3',self.root,self.dist)
        for path in ('../outside','custom_components/shabbat_flow/../../outside','other/manifest.json'):
            self.package(path)
            with self.assertRaises(ValueError):release.validate_release('v1.2.3',self.root,self.dist)
        self.package();self.manifest.write_text('{"version":"1.2.3","changed":true}')
        with self.assertRaises(ValueError):release.validate_release('v1.2.3',self.root,self.dist)

    def metadata(self):
        base='https://github.com/DovOps/ha-shabbat-flow/releases'
        name='shabbat-flow-1.2.3.zip'
        return {'tag_name':'v1.2.3','draft':False,'prerelease':False,'html_url':base+'/tag/v1.2.3','assets':[{'name':name+suffix,'browser_download_url':base+'/download/v1.2.3/'+name+suffix} for suffix in ('','.sha256')]}

    def test_published_metadata_requires_real_assets(self):
        data=self.metadata();self.assertEqual(release.release_metadata(data)['version'],'1.2.3')
        for changes in ({'draft':True},{'prerelease':True},{'tag_name':'main'},{'assets':[]},{'html_url':'https://example.test/'}):
            with self.assertRaises(ValueError):release.release_metadata({**data,**changes})

    def test_metadata_no_release_and_network_errors_are_distinct(self):
        from unittest.mock import patch
        from urllib.error import HTTPError
        for status in (404,403,500):
            with patch.object(release.urllib.request,'urlopen',side_effect=HTTPError('https://example.test',status,'test',{},None)):
                if status==404:self.assertIsNone(release.fetch_metadata())
                else:
                    with self.assertRaises(HTTPError):release.fetch_metadata()

    def test_latest_release_cannot_be_downgraded(self):
        release.require_newer('1.2.3',None)
        release.require_newer('1.10.0',{'version':'1.9.9'})
        for version in ('1.2.2','1.2.3'):
            with self.assertRaises(ValueError):release.require_newer(version,{'version':'1.2.3'})

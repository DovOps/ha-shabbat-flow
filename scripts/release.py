"""Validate release inputs/assets and fetch public website release metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import os
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPO = 'DovOps/ha-shabbat-flow'
TAG = re.compile(r'v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z')


def validate_release(tag, root=ROOT, artifacts=None):
    if not TAG.fullmatch(tag):
        raise ValueError('Use an explicit vMAJOR.MINOR.PATCH tag')
    version = tag[1:]
    manifest = json.loads((root/'custom_components/shabbat_flow/manifest.json').read_text())
    if manifest['version'] != version:
        raise ValueError('Tag does not match manifest version')
    notes = root/'docs/releases'/f'{version}.md'
    if not notes.is_file() or not notes.read_text().startswith(f'# {version}\n'):
        raise ValueError('Curated release notes required')
    if artifacts is not None:
        name = f'shabbat-flow-{version}.zip'
        archive = artifacts/name
        checksum = (artifacts/(name+'.sha256')).read_text().split()
        if checksum != [hashlib.sha256(archive.read_bytes()).hexdigest(), name]:
            raise ValueError('Archive checksum mismatch')
        with zipfile.ZipFile(archive) as z:
            entries = z.namelist()
            if len(entries) != len(set(entries)) or any(not n.startswith('custom_components/shabbat_flow/') or '..' in Path(n).parts for n in entries):
                raise ValueError('Invalid archive paths')
            if json.loads(z.read('custom_components/shabbat_flow/manifest.json')) != manifest:
                raise ValueError('Packaged manifest mismatch')
    return version


def release_metadata(data):
    if data.get('draft') or data.get('prerelease') or not TAG.fullmatch(data.get('tag_name','')):
        raise ValueError('Expected a published stable release')
    tag = data['tag_name']; base = f'https://github.com/{REPO}/releases'
    names = {a['name']:a['browser_download_url'] for a in data.get('assets',[])}
    package = f'shabbat-flow-{tag[1:]}.zip'
    expected = f'{base}/download/{tag}/{package}'
    if data.get('html_url') != f'{base}/tag/{tag}' or names.get(package) != expected or names.get(package+'.sha256') != expected+'.sha256':
        raise ValueError('Published release lacks expected package/checksum links')
    return {'version':tag[1:],'url':data['html_url'],'download':expected,'checksum':expected+'.sha256'}


def require_newer(version, latest):
    if latest and tuple(map(int, version.split('.'))) <= tuple(map(int, latest['version'].split('.'))):
        raise ValueError('Use a version newer than the latest published release')


def fetch_metadata():
    headers = {'Accept':'application/vnd.github+json','User-Agent':'ShabbatFlow-release'}
    if token := os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer '+token
    request = urllib.request.Request(f'https://api.github.com/repos/{REPO}/releases/latest',headers=headers)
    try:
        with urllib.request.urlopen(request,timeout=30) as response:
            return release_metadata(json.load(response))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tag');parser.add_argument('--artifacts',type=Path)
    parser.add_argument('--metadata',type=Path)
    parser.add_argument('--check-latest',action='store_true')
    args=parser.parse_args()
    if args.metadata:
        metadata=fetch_metadata();args.metadata.parent.mkdir(parents=True,exist_ok=True)
        args.metadata.write_text(json.dumps(metadata)+'\n')
    elif args.tag:
        version=validate_release(args.tag,artifacts=args.artifacts)
        if args.check_latest:require_newer(version,fetch_metadata())
        print(version)
    else:
        parser.error('--tag or --metadata is required')

"""Require a spec update in each contributor change set; substance needs review."""
import argparse
import subprocess


def changed_specs(changes):
    return any(status in ('A','M') and path.startswith('specs/') and path.endswith('.md') for status,path in changes)


def check(base, head='HEAD', cwd=None):
    if not base or set(base)=={'0'}:
        base=subprocess.check_output(['git','hash-object','-t','tree','--stdin'],input=b'',cwd=cwd).decode().strip()
    raw=subprocess.check_output(['git','diff','--name-status','--no-renames',base,head],cwd=cwd).decode()
    changes=[tuple(line.split('\t',1)) for line in raw.splitlines()]
    if changes and not changed_specs(changes):
        raise ValueError('Every change set must add or update specs/*.md; roadmap/generated docs or deletion alone are insufficient. Reviewers must check substantive coverage.')
    return len(changes)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--base',required=True);parser.add_argument('--head',default='HEAD');args=parser.parse_args()
    print(f'Spec change gate passed for {check(args.base,args.head)} changed paths.')

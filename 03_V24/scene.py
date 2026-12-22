"""Offline scene-data verification and installation. Only copy manifest entries."""
from pathlib import Path
import json, hashlib, zipfile, argparse, shutil, tempfile
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'project/V20/work'
TABLE=json.loads((ROOT/'data-files.json').read_text('utf8'))

def digest(stream):
    return hashlib.file_digest(stream,'sha256').hexdigest()

def verify(hash_all=True):
    bad=[]
    for name,m in TABLE.items():
        p=DATA/name
        if not p.is_file() or p.stat().st_size!=m['bytes']:
            bad.append(name)
        elif hash_all:
            with p.open('rb') as f:
                if digest(f)!=m['sha256']:
                    bad.append(name)
    if bad:
        raise SystemExit('Missing or changed scene files: '+', '.join(bad)+
                         '\nExtract a fresh copy of the project ZIP.')
    if hash_all:
        print('Verified',len(TABLE),'scene files.')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=['verify'])
    cli.parse_args()
    verify()

"""Fetch, validate, render, then atomically replace the public snapshot and SVGs."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET
from profile_data import collect, validate
from render_native import dynamic_assets, replace_data

ROOT = Path(__file__).resolve().parents[1]

def publish(files, root=ROOT):
    """Stage all outputs before any mutation; roll back on replacement failures."""
    for name,value in files.items():
        if name.endswith('.svg'):
            ET.fromstring(value)
    original = {}
    staged = {}
    replaced = []
    try:
        for name,value in files.items():
            dest=root/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            original[dest]=dest.read_bytes() if dest.exists() else None
            encoded=value.encode('utf-8')
            if original[dest]==encoded:
                continue
            with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False,suffix='.tmp') as handle:
                handle.write(encoded)
                staged[dest]=Path(handle.name)
        for dest,temp in staged.items():
            os.replace(temp,dest)
            replaced.append(dest)
    except BaseException:
        for dest in reversed(replaced):
            if original[dest] is None:
                dest.unlink(missing_ok=True)
            else:
                dest.write_bytes(original[dest])
        raise
    finally:
        for temp in staged.values():
            temp.unlink(missing_ok=True)
    return len(replaced)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public-bootstrap',action='store_true',help='Public GitHub HTML calendar for local review without a token; production uses GraphQL.')
    parser.add_argument('--snapshot',type=Path,help='Render an existing validated public snapshot, offline.')
    parser.add_argument('--end',type=date.fromisoformat,help='Last complete UTC day; cannot be today or future.')
    args=parser.parse_args()
    try:
        if args.end:
            from datetime import datetime,timezone
            if args.end>=datetime.now(timezone.utc).date():
                raise ValueError('End must be a completed UTC day')
        data=validate(json.loads(args.snapshot.read_text(encoding='utf-8'))) if args.snapshot else collect(args.public_bootstrap,args.end)
        files=dynamic_assets(data)
        files['README.md']=replace_data((ROOT/'README.md').read_text(encoding='utf-8'),data)
        files['data/public-snapshot.json']=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
        changed=publish(files)
        print(f'Validated {len(data["days"])} days / {data["start"]} to {data["end"]}; {changed} files changed.')
    except Exception as exc:
        # Only our contextual messages; no environment or API response dump.
        print(f'Update failed ({type(exc).__name__}). Last valid assets preserved. {exc if isinstance(exc,(ValueError,RuntimeError)) else "Check connectivity and API access."}',file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    raise SystemExit(main())

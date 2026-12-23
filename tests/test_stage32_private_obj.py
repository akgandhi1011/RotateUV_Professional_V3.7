#!/usr/bin/env python3
"""Optional local-only A/B regression for user-owned OBJ ZIPs (not committed).

Usage:
  python -I tests/test_stage32_private_obj.py path/to/10.zip baseline_worker candidate_worker

Triangulates OBJ n-gons by fan WITHOUT changing geometric vertex indices.
This may differ from 3ds Max snapshotAsMesh. It is not an Autodesk runtime test.
"""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evaluate import read_obj, read_seams
from test_stage3_seams import seam_length
from run_regression import grade


def triangulate(objtext):
    lines=[]
    for s in objtext.splitlines():
        tokens=s.split()
        if tokens and tokens[0]=='f':
            corners=tokens[1:]
            for i in range(1,len(corners)-1):
                lines.append('f '+' '.join((corners[0],corners[i],corners[i+1])))
        elif s.startswith(('v ','vt ','vn ')):
            lines.append(s)
    return '\n'.join(lines)+'\n'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('zip',type=Path)
    ap.add_argument('baseline',type=Path)
    ap.add_argument('candidate',type=Path)
    args=ap.parse_args()
    with zipfile.ZipFile(args.zip) as z, tempfile.TemporaryDirectory(prefix='stage32_private_') as work:
        td=Path(work)
        names=sorted(x for x in z.namelist() if x.lower().endswith('.obj'))
        if not names:raise AssertionError('No OBJ files found')
        print('name | baseline(seams, charts, length, stretch, flips) | candidate(...)')
        for index,n in enumerate(names):
            obj=td/f'mesh_{index}.obj'
            obj.write_text(triangulate(z.read(n).decode('utf-8',errors='replace')))
            outcomes=[]
            for k,worker in [('baseline',args.baseline),('candidate',args.candidate)]:
                seam=td/f'{k}_{index}.seams'
                p=subprocess.run([str(worker.resolve()),str(obj),str(seam)],
                                 text=True,capture_output=True,timeout=120)
                if p.returncode:raise AssertionError(f'{n} {k}: {p.stderr}')
                v,_=read_obj(obj)
                q=grade(obj,seam)
                q['length']=seam_length(v,read_seams(seam))
                if q['non_disk'] or q['flips'] or q['unsolved']:
                    raise AssertionError(f'{n} {k} poor chart topology or LSCM flip: {q}')
                outcomes.append(q)
            a,b=outcomes
            if b['charts']!=4 or a['charts']!=6 or b['length']>=a['length']:
                raise AssertionError(f'{n}: missing expected graph change')
            print(f'{n} | {a["seams"]}, {a["charts"]}, {a["length"]:.2f}, {a["stretch"]:.3f}, {a["flips"]} | '
                  f'{b["seams"]}, {b["charts"]}, {b["length"]:.2f}, {b["stretch"]:.3f}, {b["flips"]}')
    print('PASS: private A/B geometric-graph consistency (offline only)')

if __name__=='__main__':main()

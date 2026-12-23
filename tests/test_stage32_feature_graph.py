#!/usr/bin/env python3
"""Experimental Stage 3.2 A/B gate; NEVER claims the artist has approved the seams.

Checks 10 exact fillet counts x 8 pose/topology variants: baseline unchanged,
candidate uses a coherent feature-region graph, 4 disk islands, zero seam
fragments, deterministic selection, and no new flips in selected offline LSCM
solves. The candidate trades reduced seam length for modestly higher stretch;
this is not a native 3ds Max validation or proof of better subjective layout.
"""
import argparse
from collections import Counter
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rounded_box_stage2 import write_obj
from evaluate import read_obj, read_seams, build_charts, chart_local, chart_topology
from run_regression import grade, check_protocol
from test_stage3_seams import SEGMENTS, VARIANTS, seam_length, sample_seam_curve
from scipy.spatial import cKDTree


def run(worker, obj, out, extra=()):
    result=subprocess.run([str(worker),str(obj),str(out),*extra],
                          capture_output=True,text=True,timeout=120)
    if result.returncode or not out.is_file():
        raise AssertionError(f'{obj.name}: worker failed: {result.stderr}')
    check_protocol(obj,out)
    return read_seams(out)


def assert_graph(seams):
    degree=Counter()
    for a,b in seams:degree[a]+=1;degree[b]+=1
    if degree and (min(degree.values())<2 or max(degree.values())>3):
        raise AssertionError('Feature net contains dangling seams or >3-way junction')


def assert_charts(v,f,seams,expected):
    charts,start,dsu,_=build_charts(v,f,seams)
    if len(charts)!=expected:
        raise AssertionError(f'Expected {expected} disk charts; got {len(charts)}')
    for idx,ch in enumerate(charts):
        p,t=chart_local(v,f,ch,start,dsu)
        chi,loops=chart_topology(p,t)
        if chi!=1 or loops!=1:
            raise AssertionError(f'Chart {idx} is not a disk (chi={chi}, loops={loops})')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('candidate',type=Path)
    args=parser.parse_args()
    baseline=args.baseline.resolve();candidate=args.candidate.resolve()
    for worker,suffix in ((baseline,'baseline'),(candidate,'candidate')):
        ver=subprocess.run([str(worker),'--version'],capture_output=True,text=True,timeout=10)
        if ver.stdout.strip()!=f'RotateUV_AutoSeam 3.8.4-stage3.2-{suffix}':
            raise AssertionError(f'Wrong {suffix} version: {ver.stdout!r}')
    results=[]
    physical_reference={}
    with tempfile.TemporaryDirectory(prefix='stage32_graph_') as td:
        td=Path(td)
        for n in SEGMENTS:
            reference=None
            for variant,kw in VARIANTS:
                obj=td/f'rounded_{n}_{variant}.obj'
                write_obj(obj,n,**kw)
                if variant=='face_shuffled':
                    lines=obj.read_text().splitlines()
                    vlines=[s for s in lines if s.startswith('v ')]
                    flines=[s for s in lines if s.startswith('f ')]
                    random.Random(55).shuffle(flines)
                    obj.write_text('\n'.join(vlines+flines)+'\n')
                before=td/'before.seams';after=td/'after.seams';after_repeat=td/'after_repeat.seams'
                cuts0=run(baseline,obj,before)
                cuts1=run(candidate,obj,after)
                cuts1again=run(candidate,obj,after_repeat)
                if cuts1!=cuts1again:raise AssertionError('Nondeterministic experimental output')
                v,f=read_obj(obj)
                assert_charts(v,f,cuts0,6)
                assert_charts(v,f,cuts1,4)
                assert_graph(cuts1)
                # Experimental net must REMOVE entire existing feature bands,
                # never add unrelated cuts or change the MAXScript protocol.
                if not cuts1.issubset(cuts0):
                    raise AssertionError(f'N={n} {variant}: experimental routing added unexpected seams')
                len0=seam_length(v,cuts0);len1=seam_length(v,cuts1)
                if len1/len0 >=0.90:
                    raise AssertionError(f'N={n} {variant}: insufficient seam reduction')
                if variant=='base':
                    reference=(cuts1,len1)
                    physical_reference[n]=(v,sample_seam_curve(v,cuts1))
                    q=grade(obj,after)
                    if q['non_disk'] or q['flips'] or q['unsolved'] or q['stretch']>1.80:
                        raise AssertionError(f'N={n} failed offline LSCM candidate: {q}')
                    print(f'CASE N={n:2} charts=4 cuts={len(cuts1)} length_ratio={len1/len0:.3f} '
                          f'LSCM_max_stretch={q["stretch"]:.3f} flips=0',flush=True)
                elif variant!='rectangular':
                    # Rigid, mirrored, scaled and triangulated variants should
                    # preserve *indices* and selected original geometric edges.
                    if cuts1!=reference[0]:
                        raise AssertionError(f'N={n} {variant}: candidate changes seam identities')
                results.append((n,variant,len1/len0))
        # Compare PHYSICAL seam curves across tessellation resolutions, not edge
        # counts or equivalent object-space index IDs (which vary by segment).
        ref=physical_reference[32][1]
        tree=cKDTree(ref)
        for n,(v,points) in physical_reference.items():
            d1=tree.query(points)[0]
            d2=cKDTree(points).query(ref)[0]
            normalized=float(np.quantile(np.concatenate([d1,d2]),0.95))/10.0
            limit=0.10 if n==1 else 0.05
            if normalized>limit:
                raise AssertionError(f'N={n}: experimental seam curves drift {normalized:.2%} > {limit:.2%}')
            print(f'SPATIAL N={n:2} q95_curve_distance/box_width={normalized:.3%}',flush=True)
    print(f'PASS Stage3.2 experimental A/B: {len(results)} procedural cases; '
          'four disk charts, deterministic, subset of unchanged Stage3.1 seams; '
          'no offline flips in base models',flush=True)
    return 0

if __name__=='__main__':sys.exit(main())

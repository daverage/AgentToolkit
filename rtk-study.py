#!/usr/bin/env python3
"""Paired direct-command RTK test. No AI sessions, no builds, no configuration changes."""
import argparse,csv,json,os,random,statistics,subprocess,tempfile,time,datetime,shutil
from pathlib import Path

def capture(cmd,cwd,timeout):
    start=time.monotonic()
    try:
        p=subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
        return p.returncode,p.stdout,time.monotonic()-start
    except subprocess.TimeoutExpired as e:
        return None,e.stdout or b'',time.monotonic()-start

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--repo',default='.'); p.add_argument('--reps',type=int,default=3); p.add_argument('--run',action='store_true'); p.add_argument('--out',type=Path); p.add_argument('--timeout',type=int,default=30); a=p.parse_args()
    if a.reps<1 or a.timeout<1: p.error('Positive reps and timeout required')
    for exe in ('git','rtk','rg','ls'):
        if not shutil.which(exe): p.error(exe+' missing')
    root=Path(subprocess.check_output(['git','-C',a.repo,'rev-parse','--show-toplevel'],text=True).strip()).resolve()
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    cases=[('status',['git','status','--short'],[], 'repo'),('history',['git','log','-10','--oneline'],[], 'repo'),('listing',['ls','-la','.'],[], 'repo'),('octave_search',['rg','-n','PX_PIT_POLYOCT_HQ','-g','*.c','-g','*.h','.'],['PX_PIT_POLYOCT_HQ'],'repo'),('no_match',['rg','-n','AGENT_STUDY_NO_MATCH_712934','.'],[],'fixture'),('diagnostics',['rg','-n','WARNING|ERROR|FAIL|METRIC','diagnostics.txt'],['WARNING: compiler conversion','ERROR: linker overflow','FAIL: octave tracking','METRIC: latency_ms=12.3','METRIC: callback_load_pct=23.0'],'fixture'),('invalid_option',['rg','--agent-study-invalid-option'],[],'fixture')]
    print(f'{len(cases)*a.reps*2} direct commands; no model usage; commit {commit}')
    if not a.run:
        for name,cmd,_,_ in cases: print(name,cmd,'vs',['rtk']+cmd)
        print('Preview only; add --run.'); return
    folder=(a.out or Path.home()/'rtk-study-results'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')).resolve()
    if folder==root or root in folder.parents: p.error('Output must be outside repository')
    os.umask(0o077); folder.mkdir(parents=True,exist_ok=False)
    (folder/'metadata.json').write_text(json.dumps({'repo':str(root),'commit':commit,'rtk_version':subprocess.check_output(['rtk','--version'],text=True).strip(),'reps':a.reps,'seed':42,'measurement':'bytes, not tokens; combined stdout/stderr'},indent=2))
    rows=[]; rng=random.Random(42)
    with tempfile.TemporaryDirectory() as tmp:
        fixture=Path(tmp); (fixture/'diagnostics.txt').write_text('\n'.join(['ordinary build output']*100+cases[-2][2])+'\n')
        for name,cmd,expected,where in cases:
            for rep in range(1,a.reps+1):
                arms=['raw','rtk']; rng.shuffle(arms); data={}
                for arm in arms:
                    actual=cmd if arm=='raw' else ['rtk']+cmd
                    rc,out,sec=capture(actual,root if where=='repo' else fixture,a.timeout); data[arm]=(rc,out,sec)
                    (folder/f'{name}-{rep}-{arm}.txt').write_bytes(out)
                x,y=data['raw'],data['rtk']; missing=[m for m in expected if m.encode() in x[1] and m.encode() not in y[1]]; absent=[m for m in expected if m.encode() not in x[1]]
                rows.append(dict(case=name,rep=rep,raw_rc=x[0],rtk_rc=y[0],exit_preserved=x[0] is not None and x[0]==y[0],raw_bytes=len(x[1]),rtk_bytes=len(y[1]),byte_reduction_pct=round(100*(1-len(y[1])/len(x[1])),2) if x[1] else '',raw_seconds=round(x[2],6),rtk_seconds=round(y[2],6),missing_markers='; '.join(missing),baseline_missing_markers='; '.join(absent),review='required' if not expected else 'marker check only'))
    with (folder/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    lines=['# RTK direct-command study','','Byte counts include stderr. Not model tokens or hook effectiveness. Inspect raw and filtered logs for semantic omissions; marker checks are not complete correctness tests. Synthetic diagnostics are search results, not actual compiler/test output.','', '| Case | Median byte reduction | Median raw ms | Median RTK ms | Exit parity | Missing markers / invalid baseline |','|---|---:|---:|---:|---|---|']
    for name,*_ in cases:
        rs=[r for r in rows if r['case']==name]; reductions=[r['byte_reduction_pct'] for r in rs if r['byte_reduction_pct']!='']; lines.append(f'| {name} | {str(round(statistics.median(reductions),1))+"%" if reductions else "n/a"} | {statistics.median(r["raw_seconds"] for r in rs)*1000:.1f} | {statistics.median(r["rtk_seconds"] for r in rs)*1000:.1f} | {sum(r["exit_preserved"] for r in rs)}/{len(rs)} | {sum(bool(r["missing_markers"] or r["baseline_missing_markers"]) for r in rs)} |')
    lines+=['','A failed exit or missing marker is a reason to investigate, not proof of a broken integration. Direct invocations bypass agent hooks; do not extrapolate to whole-session savings. No actual firmware build is executed. For actual build/test validation, select known commands and run in separate disposable worktrees with matching state.']
    (folder/'summary.md').write_text('\n'.join(lines)+'\n'); print('\n'.join(lines)); print('Results:',folder)
if __name__=='__main__': main()

#!/usr/bin/env python3
"""Two-condition evidence-efficient navigation study; never modifies agent config."""
import argparse, csv, datetime, json, os, pathlib, random, re, shutil, signal, statistics, subprocess, time
P=pathlib.Path
TASKS={
'T1':'Trace the HQ polyphonic octave effect from parameter handling to audio output. Identify implementation files, entry points, key processing stages and state. If absent, report that with evidence.',
'T2':'Trace the octave-down wet level parameter of the HQ polyphonic octave effect from its definition to DSP consumption. Report its name, default, range, scaling and runtime destination. If absent, explain what is missing; do not substitute a different parameter.',
'T3':'Find the host-side tests or benchmarks that exercise the HQ polyphonic octave effect. Identify exact test files, available commands, asserted behaviour and important coverage gaps. Do not execute tests or builds.'}
ARMS={'A':'Use ordinary targeted source navigation (native file reads, text searches and structural searches). Do not deliberately invoke Codebase Memory graph tools.',
'D':'Select the simplest reliable exploration method. Use targeted searches for local details and graph tools for complex relationships only when useful. Check graph freshness once per phase; switch after one or two unhelpful queries. Avoid semantically redundant investigations. Search hits locate evidence, not replace it. Read the relevant implementation and confirm each important claim and citation against its actual file and source range. Follow processing to its destination; inspect relevant core functions, state and build conditions. For tests, inspect actual assertions and invocation. Distinguish type defaults, presets and runtime values. Do not claim absence without sufficient evidence. Resolve contradictions or report uncertainty. Finish the requested investigation before exploring related features. Minimise exploration overhead, not verification depth.'}
FIELDS=['task','rep','arm','agent','model_requested','effort','commit','seconds','exit_code','status','input_tokens','cache_read_input_tokens','cache_write_input_tokens','output_tokens','reasoning_output_tokens','total_tokens','tool_calls_observed','cbm_calls_observed','rtk_mentions_observed','model_resolved','api_equivalent_cost_usd','duplicate_tool_calls_observed','thinking_tokens','quality_0_5','critical_failure','pass','notes','log','error_summary']
def call(args,cwd=None): return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.STDOUT).strip()
def events(path):
    out=[]
    for line in path.read_text(errors='replace').splitlines():
        try:
            e=json.loads(line)
            if isinstance(e,dict): out.append(e)
        except ValueError: pass
    return out
def parse(agent,ev):
    u={}; tools=[]; signatures=[]; answer=''; success=False; cost=None; resolved=set(); thinking=None
    if agent=='codex':
        for e in ev:
            if e.get('type')=='turn.completed': u=e.get('usage',{}); success=True
            if e.get('type') in ('turn.failed','error'): success=False
            if e.get('type')=='item.completed':
                i=e.get('item',{}); typ=i.get('type','')
                if typ=='agent_message': answer=i.get('text','')
                elif typ in ('command_execution','mcp_tool_call','web_search','file_change','collab_tool_call'):
                    tools.append(str(i.get('server',''))+' '+str(i.get('tool',''))+' '+str(i.get('command','')))
                    signatures.append(json.dumps([typ,i.get('server'),i.get('tool'),i.get('command'),i.get('arguments')],sort_keys=True) if typ in ('command_execution','mcp_tool_call') else str(i.get('id')))
        cache=u.get('cached_input_tokens'); write=u.get('cache_write_input_tokens'); inp=u.get('input_tokens'); out=u.get('output_tokens'); total=inp+out if isinstance(inp,int) and isinstance(out,int) else None
    else:
        ids=set()
        for e in ev:
            if e.get('type')=='assistant':
                for c in e.get('message',{}).get('content',[]):
                    if c.get('type')=='tool_use' and c.get('id') not in ids:
                        ids.add(c.get('id')); tools.append(str(c.get('name',''))+' '+str(c.get('input',{}).get('command','')))
                        signatures.append(json.dumps([c.get('name'),c.get('input')],sort_keys=True))
            if e.get('type')=='result':
                u=e.get('usage',{}); answer=e.get('result',''); success=not e.get('is_error',False) and e.get('subtype')=='success'
                cost=e.get('total_cost_usd'); resolved.update(e.get('modelUsage',{})); thinking=(u.get('output_tokens_details') or {}).get('thinking_tokens')
        inp=u.get('input_tokens'); out=u.get('output_tokens'); cache=u.get('cache_read_input_tokens'); write=u.get('cache_creation_input_tokens'); total=sum([inp,out,cache,write]) if all(isinstance(x,int) for x in (inp,out,cache,write)) else None
    return dict(model_resolved=",".join(sorted(resolved)),api_equivalent_cost_usd=cost,thinking_tokens=thinking,duplicate_tool_calls_observed=len(signatures)-len(set(signatures)),input_tokens=inp,cache_read_input_tokens=cache,cache_write_input_tokens=write,output_tokens=out,reasoning_output_tokens=u.get('reasoning_output_tokens'),total_tokens=total,tool_calls_observed=len(tools),cbm_calls_observed=sum(bool(re.search(r'codebase[-_ ]memory|\bcbm\b',x,re.I)) for x in tools),rtk_mentions_observed=sum(bool(re.search(r'\brtk\b',x)) for x in tools)),str(answer),success

def report(folder):
    rows=list(csv.DictReader((folder/'results.csv').open()))
    lines=['# Navigation study results','','Same installed configuration in both arms; A and D differ by task prompt, not installed rules. Not a clean toolkit-off baseline. Cached tokens are included in processed totals, not added again to Codex input. Thinking is a subset of output when reported.','', '| Arm | Completed | Pass | Graded | Mean seconds (completed) | Mean processed tokens | Cost per pass (all attempts) |','|---|---:|---:|---:|---:|---:|---:|']
    def nums(rs,k): return [float(r[k]) for r in rs if r.get(k) not in (None,'')]
    def mean(rs,k):
        v=nums(rs,k); return f'{statistics.mean(v):.2f}' if v else 'n/a'
    def is_pass(r):
        try: return r['status']=='completed' and r['pass']=='1' and r['critical_failure']=='0' and 4<=float(r['quality_0_5'])<=5
        except (ValueError,KeyError,TypeError): return False
    for arm in ARMS:
        rs=[r for r in rows if r['arm']==arm]; done=[r for r in rs if r['status']=='completed']; passed=sum(is_pass(r) for r in rs); graded=sum(r['pass'] in ('0','1') for r in rs); costs=nums(rs,'api_equivalent_cost_usd'); cost=f'${sum(costs)/passed:.4f}' if passed and graded==len(rs) and len(costs)==len(rs) else 'n/a'
        lines.append(f'| {arm} | {len(done)}/{len(rs)} | {passed} | {graded} | {mean(done,"seconds")} | {mean(done,"total_tokens")} | {cost} |')
    lines+=['','## Observed behaviour','', '| Arm | Mean graph calls | Mean tool calls | Mean duplicate calls | Mean quality |','|---|---:|---:|---:|---:|']
    for arm in ARMS:
        rs=[r for r in rows if r['arm']==arm]; lines.append('| '+' | '.join([arm]+[mean(rs,k) for k in ('cbm_calls_observed','tool_calls_observed','duplicate_tool_calls_observed','quality_0_5')])+' |')
    pairs={}
    for r in rows: pairs.setdefault((r['task'],r['rep']),{})[r['arm']]=r
    lines+=['','## Paired results','Positive reduction means the second arm uses less. Only completed, manually passed pairs with observed protocol adherence are included. D may legitimately use zero graph calls.','']
    for x,y in [('A','D')]:
        lines.append(f'### {x} → {y}')
        for k in ('seconds','total_tokens','api_equivalent_cost_usd'):
            values=[]
            for pair in pairs.values():
                if x not in pair or y not in pair: continue
                a,b=pair[x],pair[y]
                if any(not is_pass(r) or (r['arm']=='A' and int(r['cbm_calls_observed'] or 0)!=0) for r in (a,b)): continue
                if a.get('model_resolved') and b.get('model_resolved') and a['model_resolved']!=b['model_resolved']: continue
                try:
                    v,w=float(a[k]),float(b[k])
                    if v>0: values.append(100*(v-w)/v)
                except (ValueError,KeyError,TypeError): pass
            lines.append(f'- {k}: median {statistics.median(values):.1f}% (n={len(values)}, range {min(values):.1f}% to {max(values):.1f}%)' if values else f'- {k}: insufficient scored, compliant pairs')
        lines.append('')
    lines+=['Check raw logs for protocol deviations and incomplete tool event capture. Duplicate calls are identical observed tool signatures, not necessarily wasteful. Cost is provider-reported API-equivalent, not subscription billing.']
    lines+=['', 'Quality gates: pass requires completed, score 4–5, critical_failure=0 and pass=1. Unrun scheduled sessions are not attempts; consult metadata for the full schedule.']
    (folder/'summary.md').write_text('\n'.join(lines)+'\n'); print('\n'.join(lines))

def blind(folder):
    rows=list(csv.DictReader((folder/'results.csv').open()))
    dest=folder/'blind-review'; dest.mkdir(exist_ok=False)
    completed=[r for r in rows if r['status']=='completed']; random.SystemRandom().shuffle(completed)
    mapping=[]
    for i,r in enumerate(completed,1):
        ident=f'answer-{i:03d}'; name=f"{r['task']}-{r['rep']}-{r['arm']}"
        (dest/(ident+'.md')).write_text('Task: '+TASKS[r['task']]+'\n\n'+(folder/(name+'.answer.md')).read_text())
        mapping.append({'id':ident,'task':r['task'],'rep':r['rep'],'arm':r['arm']})
    (folder/'blind-key.json').write_text(json.dumps(mapping,indent=2))
    with (dest/'grades.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['id','quality_0_5','critical_failure','pass','notes']); w.writerows([[m['id'],'','','',''] for m in mapping])
    print('Give only blind-review/ and pinned source to the reviewer. Keep blind-key.json private. Answers may themselves reveal strategy.')
def import_grades(folder):
    mapping={m['id']:m for m in json.loads((folder/'blind-key.json').read_text())}
    grades=list(csv.DictReader((folder/'blind-review/grades.csv').open())); updates={}
    for g in grades:
        m=mapping[g['id']]; k=(m['task'],str(m['rep']),m['arm'])
        if k in updates: raise ValueError('Duplicate grade '+g['id'])
        score=int(g['quality_0_5']); critical=int(g['critical_failure'])
        if score not in range(6) or critical not in (0,1): raise ValueError('Invalid grade '+g['id'])
        updates[k]={'quality_0_5':score,'critical_failure':critical,'pass':int(score>=4 and critical==0),'notes':g['notes']}
    if len(updates)!=len(mapping): raise ValueError('Grade all exported answers before importing')
    path=folder/'results.csv'; rows=list(csv.DictReader(path.open()))
    for r in rows:
        k=(r['task'],r['rep'],r['arm'])
        if k in updates: r.update(updates[k])
    shutil.copy2(path,folder/'results-before-grading.csv')
    tmp=folder/'results.tmp'
    with tmp.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    tmp.replace(path); report(folder)
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--agent',choices=['claude','codex'],default='codex'); p.add_argument('--model'); p.add_argument('--effort',default='medium'); p.add_argument('--repo',default='.'); p.add_argument('--tasks',default='T1,T2,T3'); p.add_argument('--reps',type=int,default=1); p.add_argument('--arms',default='AD'); p.add_argument('--timeout',type=int,default=600); p.add_argument('--seed',type=int,default=42); p.add_argument('--run',action='store_true'); p.add_argument('--report',type=P); p.add_argument('--out',type=P); p.add_argument('--blind',type=P); p.add_argument('--import-grades',type=P); a=p.parse_args()
    if a.blind: blind(a.blind); return
    if a.import_grades: import_grades(a.import_grades); return
    if a.report: report(a.report); return
    if not a.model: p.error('--model required (use an exact model ID supported by your CLI)')
    if a.reps<1 or a.timeout<1: p.error('positive repetitions and timeout required')
    selected=a.tasks.split(',');
    if len(set(selected))!=len(selected) or any(t not in TASKS for t in selected): p.error('choose distinct T1,T2,T3')
    try:
        if not a.repo.strip(): p.error('--repo is empty; specify the study worktree path')
        root=P(call(['git','-C',str(P(a.repo).expanduser()),'rev-parse','--show-toplevel']))
        commit=call(['git','rev-parse','HEAD'],root); status=call(['git','status','--porcelain','--untracked-files=all'],root)
    except (OSError,subprocess.CalledProcessError) as e:
        p.error('Not a usable Git checkout. Supply --repo /path/to/openpocket-study. '+str(getattr(e,'output','') or e).strip())
    if status: p.error('Use a clean checkout of the pinned commit; do not discard your work.')
    exe=shutil.which(a.agent)
    if not exe: p.error('agent executable not found')
    if not a.arms or len(set(a.arms))!=len(a.arms) or any(x not in ARMS for x in a.arms): p.error('--arms must contain distinct letters A,D')
    rng=random.Random(a.seed); plan=[]
    for n in range(1,a.reps+1):
        for t in selected:
            order=list(a.arms); rng.shuffle(order)
            for arm in order: plan.append((t,n,arm))
    print(f'{len(plan)} fresh sessions; {a.agent} {a.model}, effort={a.effort}; commit {commit}\nWorkflow comparison, NOT a toolkit-off baseline. Existing hooks and rules apply to all arms.\nOrder: {plan}',flush=True)
    if not a.run: print('Preview only. Add --run to spend model usage.'); return
    folder=(a.out or P.home()/'agent-study-results'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')).resolve()
    if folder==root or root in folder.parents: p.error('results must be outside the repository')
    os.umask(0o077); folder.mkdir(parents=True,exist_ok=False)
    if os.getenv('ANTHROPIC_API_KEY') or os.getenv('OPENAI_API_KEY') or os.getenv('CODEX_API_KEY'): print('WARNING: API key detected; runs may incur API charges.',flush=True)
    meta=dict(agent=a.agent,version=call([exe,'--version']),model=a.model,effort=a.effort,commit=commit,repo=str(root),plan=plan,seed=a.seed,timeout=a.timeout,study='navigation-v3',arms=a.arms,api_key_present=bool(os.getenv('ANTHROPIC_API_KEY') or os.getenv('OPENAI_API_KEY') or os.getenv('CODEX_API_KEY')))
    (folder/'metadata.json').write_text(json.dumps(meta,indent=2)); print('Results:',folder,flush=True)
    def rtk_snapshot(name):
        if shutil.which('rtk'):
            try: (folder/name).write_text(call(['rtk','gain']))
            except (OSError,subprocess.CalledProcessError): pass
    # Offline preflight: do not spend a model request merely checking flags.
    help_args=[exe,'--help'] if a.agent=='claude' else [exe,'exec','--help']
    try:
        help_text=call(help_args)
        required=['--output-format','--disallowedTools','--permission-mode','--effort','--no-session-persistence'] if a.agent=='claude' else ['--json','--sandbox','--ephemeral','--model']
        missing=[flag for flag in required if flag not in help_text]
        if missing: p.error('CLI help does not expose required flags: '+', '.join(missing))
    except (OSError,subprocess.CalledProcessError) as e: p.error('CLI preflight failed: '+str(e))
    rtk_snapshot('rtk-before.txt')
    with (folder/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); f.flush()
        for t,n,arm in plan:
            name=f'{t}-{n}-{arm}'; log=folder/(name+'.jsonl'); err=folder/(name+'.stderr.txt'); prompt=TASKS[t]+'\n'+ARMS[arm]+'\nRead-only investigation. Do not edit files, write handoffs, execute builds/tests, delegate, change configuration, access network or use previous session findings. Use source file:line evidence. Report uncertainty. Keep final answer under 500 words.'
            (folder/(name+'.prompt.txt')).write_text(prompt)
            if a.agent=='codex': cmd=[exe,'-a','never','exec','--json','--sandbox','read-only','--ephemeral','--model',a.model,'-c',f'model_reasoning_effort={json.dumps(a.effort)}',prompt]
            else: cmd=[exe,'-p','--output-format','stream-json','--verbose','--no-session-persistence','--model',a.model,'--effort',a.effort,'--permission-mode','plan','--disallowedTools','Edit,Write,NotebookEdit,Agent,Task', "--",prompt]
            rtk_snapshot(name+'.rtk-before.txt'); print('Running',name,flush=True); start=time.monotonic(); timed=False
            with log.open('w') as o,err.open('w') as e:
                proc=subprocess.Popen(cmd,cwd=root,stdout=o,stderr=e,stdin=subprocess.DEVNULL,start_new_session=True)
                try: proc.wait(timeout=a.timeout)
                except subprocess.TimeoutExpired:
                    timed=True; os.killpg(proc.pid,signal.SIGTERM)
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired: os.killpg(proc.pid,signal.SIGKILL); proc.wait()
                except KeyboardInterrupt:
                    os.killpg(proc.pid,signal.SIGTERM); proc.wait(); raise
            sec=round(time.monotonic()-start,2); metrics,answer,ok=parse(a.agent,events(log)); (folder/(name+'.answer.md')).write_text(answer)
            changed=call(['git','status','--porcelain','--untracked-files=all'],root)!=status or call(['git','rev-parse','HEAD'],root)!=commit
            state='repo_changed' if changed else 'timeout' if timed else 'completed' if proc.returncode==0 and ok else 'failed'
            error_summary=''
            if state!='completed':
                error_summary=err.read_text(errors='replace').strip()[-2000:] or answer[-2000:] or 'No diagnostic returned; inspect JSONL.'
                print(error_summary,flush=True)
                if state=='failed' and not any(x.get('type') in ('assistant','turn.completed','item.completed','result') for x in events(log)):
                    state='startup_failed'
            w.writerow(dict(task=t,rep=n,arm=arm,agent=a.agent,model_requested=a.model,effort=a.effort,commit=commit,seconds=sec,exit_code=proc.returncode,status=state,log=log.name,error_summary=error_summary,**metrics)); f.flush(); print(state,sec,'seconds',metrics,flush=True)
            rtk_snapshot(name+'.rtk-after.txt')
            if changed: print('Repository changed; stopping without reverting.'); break
            if state!='completed': print('Study stopped after unsuccessful execution; inspect logs before retrying.'); break
    rtk_snapshot('rtk-after.txt'); report(folder)
if __name__=='__main__': main()

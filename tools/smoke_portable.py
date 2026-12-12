#!/usr/bin/env python3
"""Run the actual shipped interpreter with no Python on PATH in a Unicode path."""
from __future__ import annotations
import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path


def execute(args, cwd, env, stdin=None):
    p=subprocess.run(args,cwd=cwd,env=env,input=stdin,capture_output=True,text=True,encoding='utf-8',timeout=180)
    print(p.stdout,end='')
    if p.stderr:
        print(p.stderr,file=sys.stderr,end='')
    if p.returncode:
        raise RuntimeError(f'smoke command failed ({p.returncode}): {args}')
    return p.stdout


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target',required=True)
    p.add_argument('--dist',type=Path,default=Path('dist'))
    args=p.parse_args()
    archives=list(args.dist.glob('router-*-'+args.target+('.zip' if os.name=='nt' else '.tar.gz')))
    if len(archives)!=1:
        raise ValueError('expected exactly one platform archive')
    with tempfile.TemporaryDirectory(prefix='router-smoke-') as tmp:
        base=Path(tmp)/'中文 空格';base.mkdir()
        if os.name=='nt':
            with zipfile.ZipFile(archives[0]) as z:
                z.extractall(base)
        else:
            with tarfile.open(archives[0]) as t:
                t.extractall(base,filter='data')
        root=base/'codex-luna-subagent-router'
        if args.target.startswith('macos-'):
            notices=root/'runtime/licenses/python-build-standalone'
            assert (notices/'LICENSE.openssl-3.txt').is_file()
            assert (notices/'LICENSE.libffi.txt').is_file()
            assert len(json.loads((notices/'PROVENANCE.json').read_text())['files'])==20
        project=base/'工作 项目';project.mkdir()
        home=base/'home';home.mkdir()
        env=dict(os.environ,PATH='',PYTHONHOME='/does-not-exist',PYTHONPATH='/untrusted',
                 CODEX_HOME=str(home),CODEX_SKILLS_DIR=str(base/'installed skills'),CODEX_AGENTS_DIR=str(home/'agents'))
        env.pop('CODEX_ROUTER_PYTHON',None)
        # Never use an operator/CI secret or make a paid call from offline smoke.
        env.pop('OPENAI_API_KEY',None)
        env.pop('TYPESAFE_API_KEY',None)
        if os.name=='nt':
            powershell=str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe')
            def launcher(r):
                return [powershell,'-NoProfile','-File',str(r/'bin/router.ps1')]
        else:
            def launcher(r):
                return ['/bin/sh',str(r/'bin/router')]
        output=execute([*launcher(root),'doctor','--verify'],project,env)
        data=json.loads(output)
        assert data['mode']=='bundled' and data['python']=='3.13.15' and data['target']==args.target
        assert Path(data['executable']).resolve().is_relative_to(root.resolve())
        execute([*launcher(root),'inspect_guided_install','--json'],project,env)
        rpath=home/'codex-luna-subagent-router/routing.json';rpath.parent.mkdir()
        rpath.write_text(json.dumps({'schema_version':'2.0','routing_mode':'adaptive','token_accounting':'off'}))
        (home/'config.toml').write_text('[agents]\nmax_concurrent_threads_per_session = 2\n')
        plan=json.loads(execute([*launcher(root),'route_advisor','--project-root',str(project),'plan',str(root/'examples/work-plan.json'),
                                '--lead-model','gpt-6.3-astra','--lead-effort','high','--open-workers','0'],project,env))
        assert plan['effective_wave_limit']==2
        assert plan['lead_input_budget']==244800
        assert plan['model_input_budgets']['gpt-6.2-sol']==256000
        for billing, expected in [('chatgpt',450000),('api_key',256000)]:
            budgets=json.loads(execute([*launcher(root),'route_advisor','context','--billing',billing],project,env))
            assert not budgets['applied_to_host']
            assert budgets['models']['gpt-6.1-terra']['input_budget']==expected
            assert budgets['models']['gpt-6.3-astra']['api_standard_input']==272000
        # New lightweight metrics never infer actual Worker creation from a
        # ready planner response, and work even with Token accounting off.
        delegation=json.loads(execute([*launcher(root),'delegation_stats','--all-scopes','--json'],project,env))
        assert delegation['planning_observations'] >= 1
        assert delegation['linked_materialized_worker_attempts'] == 0
        # No shell Python/Bash on PATH; native entry performs initial install and upgrade.
        saved=rpath.read_bytes()
        (home/'hooks.json').write_text('{"hooks":{}}')
        ledger=home/'state/codex-luna-subagent-router/usage.jsonl';ledger.parent.mkdir(parents=True,exist_ok=True)
        ledger.write_text('historical-data-must-not-change\n')
        execute([*launcher(root),'install','--global','--install-mode','fresh'],project,env)
        execute([*launcher(root),'install','--global','--install-mode','upgrade'],project,env)
        installed=base/'installed skills/codex-luna-subagent-router'
        profiles={p.name:tomllib.loads(p.read_text(encoding='utf-8')) for p in (home/'agents').glob('*.toml')}
        assert len(profiles)==13
        for family,model in [('sol','gpt-6.2-sol'),('astra','gpt-6.3-astra')]:
            assert all(value['model']==model for name,value in profiles.items() if name.startswith(family+'-'))
        assert profiles['terra-max.toml']['model']=='gpt-6.1-terra'
        assert profiles['terra-max.toml']['model_reasoning_effort']=='max'
        assert not any(name in profiles for name in ('terra-medium.toml','terra-high.toml'))
        assert rpath.read_bytes()==saved and ledger.read_text()=='historical-data-must-not-change\n'
        assert (home/'hooks.json').read_text()=='{"hooks":{}}'
        execute([*launcher(installed),'doctor','--verify'],project,env)
        # v2.9.2 Q7: missing explicit decision choice requires a prompt, while
        # an explicit no is remembered. Reconfiguration never calls the API.
        before_q7=json.loads(execute([
            *launcher(installed),'inspect_guided_install','--install-mode','upgrade','--json'
        ],project,env))
        q7=next(row for row in before_q7['questions'] if row['number']==7)
        assert q7['needs_question'] and 7 in before_q7['pending_questions']
        execute([*launcher(installed),'configure_decision_engine','--scope','user',
                 '--provider','off','--disable','--json'],project,env)
        disabled_q7=json.loads(execute([
            *launcher(installed),'inspect_guided_install','--install-mode','upgrade','--json'
        ],project,env))
        assert 7 not in disabled_q7['pending_questions']
        execute([*launcher(installed),'configure_decision_engine','--scope','user',
                 '--provider','openai_decisions','--credential-source','env',
                 '--api-key-env','OPENAI_API_KEY','--json'],project,env)
        decision_request=base/'decision-smoke.json'
        decision_request.write_text(json.dumps({"state":{
            "task_family":"offline-compatibility-check",
            "active_task":"Verify shadow unavailable with no API credential.",
            "stage":"grounded",
        }}),encoding='utf-8')
        shadow=json.loads(execute([*launcher(installed),'decision_shadow',
                                   str(decision_request),'--global-scope'],project,env))
        assert shadow['status']=='unavailable' and shadow['production_effect']=='none'
        shadow_rows=(home/'state/codex-luna-subagent-router/decisions.jsonl').read_text()
        assert '"missing_credential"' in shadow_rows
        assert 'sk-proj-' not in shadow_rows
        # v2.9.4: exercise the actual installed planner -> isolated provider ->
        # correlated journals path with no key, hence no external API request.
        execute([*launcher(installed),'configure_decision_engine','--scope','user',
                 '--provider','openai_decisions','--automatic-checkpoints','on','--timeout-ms','30000',
                 '--total-timeout-ms','30000','--credential-timeout-ms','5000','--json'],project,env)
        preflight=json.loads(execute([*launcher(installed),'decision_check',
                        str(installed/'examples/work-plan-shadow.json'),'--global-scope'],project,env))
        assert preflight['status']=='valid' and preflight['context_status']=='valid'
        assert preflight['credential_status']=='not_checked' and preflight['api_called'] is False
        assert preflight['timeout_budgets']['total_timeout_ms']==30000
        automatic=json.loads(execute([
            *launcher(installed),'route_advisor','--global-scope','plan',
            str(installed/'examples/work-plan-shadow.json'),
            '--lead-model','gpt-6.3-astra','--lead-effort','high',
            '--open-workers','0','--runtime-health','healthy',
        ],project,env))
        observation=automatic['decision_observation']
        assert observation['status']=='unavailable' and observation['reason']=='missing_credential'
        assert observation['production_effect']=='none' and 'answers' not in observation
        assert observation['diagnostics']['last_phase']=='credential_lookup_started'
        assert 'transport_started' not in observation['diagnostics']['phase_elapsed_ms']
        journal=home/'state/codex-luna-subagent-router'
        plans=[json.loads(line) for line in (journal/'planning.jsonl').read_text().splitlines()]
        events=[json.loads(line) for line in (journal/'decision-events.jsonl').read_text().splitlines()]
        results=[json.loads(line) for line in (journal/'decisions.jsonl').read_text().splitlines()]
        assert any(row['plan_id']==automatic['plan_id'] for row in plans)
        assert [row['state'] for row in events if row['plan_id']==automatic['plan_id']]==['considered','attempted','unavailable']
        linked=[row for row in results if row.get('plan_id')==automatic['plan_id']]
        assert len(linked)==1 and linked[0]['checkpoint_id']==observation['checkpoint_id']
        assert linked[0]['origin']=='planner' and linked[0]['reason']=='missing_credential'
        diagnostics=json.loads(execute([*launcher(installed),'diagnostics','--project-root',str(project),'--json'],project,env))
        assert diagnostics['read_only'] is True and diagnostics['refresh_performed'] is False
        assert diagnostics['trust_changed'] is False and diagnostics['runtime']['status']=='ok'
        assert diagnostics['model_bindings']['read_only'] is True
        evidence=base/'binding-metadata.json'
        evidence.write_text(json.dumps(dict(schema_version=1,
            request=dict(call_id='smoke-call',parent_id='smoke-parent',turn_id='smoke-turn',model='gpt-5.6-luna',effort='high'),
            activity=dict(call_id='smoke-call',parent_id='smoke-parent',turn_id='smoke-turn',child_id='smoke-child',model='gpt-5.6-luna',effort='high'),
            context=dict(child_id='smoke-child',model='gpt-5.6-luna',effort='high'),
            configured=dict(model='gpt-6-luna',effort='high'))),encoding='utf-8')
        binding=json.loads(execute([*launcher(installed),'model_bindings','--evidence',str(evidence),'--json'],project,env))
        assert binding['requested_observed']=='matched' and binding['current_configured_vs_historical_request']=='different'
        assert binding['authoritative'] is False and binding['routing_unchanged'] is True
        benchmark=json.loads(execute([*launcher(installed),'benchmark_store','stats','--json'],project,env))
        assert benchmark['rows']==0 and benchmark['automatic_routing_change'] is False
        report_root=base/'reports'
        generated=json.loads(execute([*launcher(installed),'report','--project-root',str(project),'--output-dir',str(report_root),'--json'],project,env))
        assert Path(generated['brief']).is_file() and Path(generated['json']).is_file() and Path(generated['csv']).is_file()
        # Explicit opt-in only inside this disposable synthetic home.
        execute([*launcher(installed),'configure_token_accounting','--scope','user','--mode','on','--install-hooks','--hooks-supported'],project,env)
        definitions=json.loads((home/'hooks.json').read_text())['hooks']
        assert set(definitions)=={'UserPromptSubmit','Stop','SubagentStart','SubagentStop'}
        # Reproduce the real staged-upgrade preflight: the staging package is
        # running, while managed hooks point at a different installed bundled
        # root. Q5 must recognize all four installed handlers without requiring
        # the staging interpreter to satisfy the installed root's runtime affinity.
        staged_preflight=json.loads(execute([*launcher(root),'inspect_guided_install','--install-mode','upgrade','--json'],project,env))
        q5=next(item for item in staged_preflight['questions'] if item['number']==5)
        assert set(q5['current']['current_hook_events'])=={'UserPromptSubmit','Stop','SubagentStart','SubagentStop'}
        assert q5['needs_question'] is False and 5 not in staged_preflight['pending_questions']
        handler=definitions['Stop'][0]['hooks'][0]
        command=handler.get('commandWindows',handler['command']) if os.name=='nt' else shlex.split(handler['command'])
        assert 'runtime_dispatch.py' in handler['command']
        execute(command,project,env,stdin=json.dumps({'hook_event_name':'portable_smoke_noop'}))
        # v2.9.1 optional terminal hooks: use a disposable synthetic scope, never
        # the operator's live configuration or trust. No transcript is read here.
        saved_ledger = ledger.read_bytes()
        saved_host_config = (home/'config.toml').read_bytes()
        execute([*launcher(installed),'configure_token_accounting','--scope','user','--mode','on',
                 '--install-hooks','--hooks-supported','--lifecycle-hooks','on',
                 '--lifecycle-hooks-supported','--summary','silent'],project,env)
        definitions=json.loads((home/'hooks.json').read_text())['hooks']
        assert set(definitions)=={'UserPromptSubmit','Stop','SubagentStart','SubagentStop','Interrupt','SessionEnd'}
        for event in ('Interrupt','SessionEnd'):
            handler=definitions[event][0]['hooks'][0]
            assert handler['timeout']==3 and not handler.get('async',False)
            command=handler.get('commandWindows',handler['command']) if os.name=='nt' else shlex.split(handler['command'])
            payload={'hook_event_name':event,'session_id':'portable-terminal-session','cwd':str(project)}
            if event=='Interrupt':
                payload['turn_id']='portable-terminal-turn'
            else:
                payload['reason']='other'
            assert json.loads(execute(command,project,env,stdin=json.dumps(payload)))=={}
        assert ledger.read_bytes()==saved_ledger and (home/'config.toml').read_bytes()==saved_host_config
        staged=json.loads(execute([*launcher(root),'inspect_guided_install','--install-mode','upgrade','--json'],project,env))
        q5=next(item for item in staged['questions'] if item['number']==5)
        assert len(q5['current']['current_hook_events'])==6 and q5['needs_question'] is False
        # Native .cmd entry is an additional Windows contract, not a substitute for PowerShell testing.
        if os.name=='nt':
            execute([os.environ.get('COMSPEC',str(Path(os.environ['SystemRoot'])/'System32/cmd.exe')),'/d','/c',str(installed/'bin/router.cmd'),'doctor'],project,env)
        # Run all repository regressions using the shipped Python (normal PATH permits Git fixtures).
        python=installed/('runtime/python/python.exe' if os.name=='nt' else 'runtime/python/bin/python3')
        test_env=dict(os.environ,CODEX_HOME=str(base/'test-home'),PYTHONUTF8='1')
        test_env.pop('PYTHONHOME',None);test_env.pop('PYTHONPATH',None)
        execute([str(python),'-I','-S','-B','-X','utf8','-m','unittest','discover','-s','tests','-v'],installed,test_env)
        print(json.dumps({'target':args.target,'status':'passed','no_python_on_path':True,'unicode_space_path':True,
                          'install_upgrade':True,'staged_upgrade_preflight':True,'report_export':True,
                          'hook_dispatch':True,'real_bundled_python_tests':True},indent=2))


if __name__=='__main__':
    main()

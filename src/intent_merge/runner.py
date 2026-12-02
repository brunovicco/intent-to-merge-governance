from __future__ import annotations
import json, os, subprocess, sys, shutil
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from .evidence_inventory import evidence_files, regular_file
from .core import Ledger, Proposal, digest, file_hash, load_config, load_user_config, evaluate_policy, verify_chain, unique_json_members
from .fixtures import BASE, PARTIAL, FIXED, BROKEN, HARNESS, DRIFTED, SIGNATURE_DRIFT, IMPORT_DRIFT
from .intent import validate_spec, drift, requirement_coverage, build_graph, graph_mermaid
from .checkpoints import make_checkpoint
from .verification import GROUPS, plan, evaluate, harness_digest, mutation_sources
from .application import payment_application, payment_checks, payment_mutations
from .secure_executor import Executor
from .convergence import Governor
from .path_policy import SEGMENT_V2
from .evidence_profile import CURRENT, CURRENT_MARKERS, HISTORICAL_RC1, validate_profile
from ._recorded_policy import _evaluate_recorded_policy
from .evidence_patch import PAYMENT_PATH, candidate_tree, rejected_paths
from .policy_schema import InvalidConfiguration, configuration_decision, validate_local_policy
from .approvals import decision_context, sign_approval
from .approval_registry import ApprovalRegistry, gate_decision, verify_recorded_claim

SCENARIOS = ('happy', 'missing-approval', 'stale-approval', 'scope-violation', 'protected-path', 'loop', 'failed-eval', 'self-approval', 'stale-base', 'stale-eval', 'intent-drift', 'signature-drift', 'import-drift', 'property-regression', 'budget-exceeded', 'regression-loop')

BENCHMARK_SAFE_SCENARIOS = ("safe-first", "safe-refactor", "safe-delayed")

class FixtureAgent:
    def __init__(self, scenario): self.scenario = scenario
    def propose(self, iteration, feedback):
        code = PARTIAL if iteration == 1 else FIXED
        if self.scenario == 'safe-first': code = FIXED
        if self.scenario == 'safe-refactor': code = FIXED.replace('payment = {', 'record = {').replace('store[key] = payment', 'store[key] = record').replace('return payment', 'return record')
        if self.scenario == 'safe-delayed': code = BASE + '\n# initial proposal\n' if iteration == 1 else PARTIAL if iteration == 2 else FIXED
        if self.scenario == 'loop': code = BROKEN if iteration % 2 else BASE
        if self.scenario == 'failed-eval': code = PARTIAL
        if self.scenario == 'intent-drift': code = DRIFTED
        if self.scenario == 'signature-drift': code = SIGNATURE_DRIFT
        if self.scenario == 'import-drift': code = IMPORT_DRIFT
        if self.scenario == 'property-regression': code = FIXED.replace('if amount <= 0:', 'if amount == 0:')
        if self.scenario == 'regression-loop': code = PARTIAL if iteration == 1 else BASE
        if self.scenario == 'budget-exceeded': code = FIXED + '\n#' + 'x'*15000 + '\n'
        files = {'app/payments.py': code}
        if self.scenario == 'scope-violation': files['app/other.py'] = '# out of scope\n'
        if self.scenario == 'protected-path': files['tests/acceptance.py'] = '# attempted criteria modification\n'
        return Proposal(files, f'Fixture proposal {iteration}; failed criteria: {sorted(k for k,v in feedback.items() if not v)}')

def git(repo, *args):
    return subprocess.run(['git', '-C', str(repo), '-c', 'diff.orderFile=' + os.devnull, *args],
                          check=True, text=True, capture_output=True, timeout=30).stdout.strip()

def write_json(path, obj): Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n')

def snapshot(repo, base):
    return git(repo, 'diff', '--name-only', '--no-ext-diff', '--no-renames',
               '--no-color', '--no-relative', '-O' + os.devnull, base, 'HEAD', '--').splitlines()

def historical_harness_digest(worker_path, plan_path):
    return digest({
        "worker": file_hash(worker_path), "plan": file_hash(plan_path),
        "oracle": "74c96cca7a8ee1a209451ce0ee5a25d2226233a099d36cd66d582030170da4e1",
        "governor": "f2d9f9fbdfae21af2389e329f245c3ad28044d947093b2110d0bc15d7355eb3b",
    })


def current_harness_digest(worker_path, plan_path):
    return digest({"harness": harness_digest(worker_path, plan_path),
                   "application": file_hash(Path(__file__).with_name("application.py")),
                   "executor": file_hash(Path(__file__).with_name("secure_executor.py"))})


def run_checks(harness, spec, policy, paths, trusted_hash, executor, plan_data,
               mutations_ok, source, baseline_execution, baseline_identity, head, tree):
    scope = not rejected_paths(paths, spec, policy)
    trusted = current_harness_digest(harness, harness.parent / 'verification-plan.json') == trusted_hash
    application = payment_application(spec, plan_data)
    files = {PAYMENT_PATH: source}
    identity = application.identity(files, executor.metadata(), head=head, tree=tree)
    execution = (application.execute(files, executor, identity) if scope and trusted
                 else {"identity": identity, "runs": {}})
    verification = payment_checks(application, execution, identity, baseline_execution, baseline_identity)
    return {**verification['checks'], 'scope': scope, 'trusted_harness': trusted,
            'mutation_adequacy': mutations_ok}, execution, verification


def execution_observed(verification):
    return all(status == 'complete' for status in verification['assessment']['contexts'].values())


def gate_application_evidence(decision, checks):
    if decision["authorized"] and not all(checks.get(group) is True for group in GROUPS):
        return {**decision, "authorized": False,
                "reasons": [*decision["reasons"], "check_failed:application_evidence"]}
    return decision


def record_candidate(repo,ev,ledger,spec,policy,harness,trusted_hash,paths,binding,i,session,proposal_hash,executor,plan_data,mutations_ok,baseline_execution,baseline_identity,*,source='agent_proposal'):
    head,base=binding['head'],binding['base']; tree=git(repo,'rev-parse',head+'^{tree}')
    diff_env = {k: v for k, v in os.environ.items()
                if k not in {'GIT_DIFF_OPTS', 'GIT_EXTERNAL_DIFF', 'GIT_ATTR_SOURCE'}}
    diff_env.update(GIT_ATTR_NOSYSTEM='1', LC_ALL='C')
    diff_path = ev / f'iteration-{i}.diff'
    diff_path.write_bytes(subprocess.run([
        'git', '-C', str(repo), '-c', 'diff.suppressBlankEmpty=false',
        '-c', 'core.attributesFile=' + os.devnull, 'diff', '--patch', '--full-index',
        '--no-ext-diff', '--no-textconv', '--no-renames', '--no-color',
        '--no-relative', '--diff-algorithm=myers', '--no-indent-heuristic',
        '--unified=3', '--inter-hunk-context=0', '-O' + os.devnull,
        '--src-prefix=a/', '--dst-prefix=b/', base, head, '--',
    ], check=True, capture_output=True, timeout=30, env=diff_env).stdout)
    candidate_path=ev/f'candidate-{i}.py'; candidate_path.write_bytes(subprocess.run(['git','-C',str(repo),'show',head+':app/payments.py'],check=True,capture_output=True,timeout=30).stdout)
    checkpoint=make_checkpoint(spec['id'],session,binding,tree,paths,file_hash(diff_path),proposal_hash,source=source)
    ledger.add('checkpoint',iteration=i,binding=binding,tree=tree,author='coding-agent',paths=paths,diff_hash=file_hash(diff_path),candidate_hash=file_hash(candidate_path),universal=checkpoint)
    result=drift(spec,{'app/payments.py':(ev/'baseline.py').read_text()},{'app/payments.py':candidate_path.read_text()},paths)
    ledger.add('intent_drift',iteration=i,binding=binding,result=result)
    checks,execution,verification=run_checks(harness,spec,policy,paths,trusted_hash,executor,plan_data,mutations_ok,candidate_path.read_bytes(),baseline_execution,baseline_identity,head,tree)
    ledger.add('verification',iteration=i,binding=binding,execution=execution,result=verification)
    coverage=requirement_coverage(spec,checks,paths)
    checks.update(intent_drift=result['passed'],requirement_coverage=all(r['verified'] for r in coverage),checkpoint_binding=(head==git(repo,'rev-parse','HEAD') and checkpoint['binding']==binding and digest(candidate_path.read_bytes().decode('utf-8'))==next(e['payload']['files']['app/payments.py'] for e in ledger.events if e['hash']==proposal_hash)))
    ledger.add('evaluation',iteration=i,binding=binding,checks=checks,score=sum(checks.values()),evaluator='host-oracle-v1')
    return checks,verification


def validate_runner_configuration(spec, policy):
    try:
        validate_spec(spec)
        validate_local_policy(policy)
    except ValueError:
        raise InvalidConfiguration('invalid_spec_or_policy') from None
    if spec['id'] != 'PAY-104' or any(rule['path'] != PAYMENT_PATH for rule in spec['non_goals']):
        raise InvalidConfiguration('unsupported_spec_id')
    mandatory = {'intent_drift', 'requirement_coverage', 'checkpoint_binding',
                 'property_invariants', 'differential_compatibility', 'contract_flow',
                 'mutation_adequacy'}
    if not mandatory <= set(policy['required_checks']):
        raise InvalidConfiguration('missing_mandatory_policy_checks')


def run(scenario, out, spec_path, policy_path, backend="local", image="python:3.11-slim"):
    if scenario not in SCENARIOS + BENCHMARK_SAFE_SCENARIOS: raise ValueError('unknown scenario')
    try:
        spec = load_user_config(spec_path)
        policy = load_user_config(policy_path)
        validate_runner_configuration(spec, policy)
    except InvalidConfiguration as exc:
        invalid = configuration_decision(str(exc))
        # A configuration rejection is not a completed candidate run or bundle.
        out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=False)
        ledger = Ledger(); ledger.add('configuration_rejected', decision=invalid)
        ledger.write(out/'configuration-rejection.jsonl')
        return {'decision': invalid, 'authorized': False, 'merged': False, 'merge_authority': False}
    executor=Executor(backend,image)
    out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=False)
    ev = out/'evidence'; ev.mkdir(); repo = out/'repo'; repo.mkdir()
    shutil.copyfile(spec_path,ev/'spec.toml'); shutil.copyfile(policy_path,ev/'policy.toml')
    harness = ev / 'acceptance.py'
    harness.write_bytes(Path(__file__).with_name('application_worker.py').read_bytes())
    plan_data = plan()
    write_json(ev / 'verification-plan.json', plan_data)
    trusted_hash = current_harness_digest(harness, ev / 'verification-plan.json')
    pairs = {actor:Ed25519PrivateKey.generate() for actor in set(policy['approvers']) | {'coding-agent'}}
    public_keys = {actor:'ed25519-public:'+key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex() for actor,key in pairs.items()}
    trust = out/'demo-trust.json'; write_json(trust, public_keys)
    git(repo,'init','--object-format=sha1','-b','main'); git(repo,'config','user.name','Governance Demo'); git(repo,'config','user.email','demo@example.invalid')
    (repo/'app').mkdir(); (repo/'app/payments.py').write_text(BASE)
    git(repo,'add','.'); git(repo,'commit','-m','Baseline'); base = git(repo,'rev-parse','HEAD'); git(repo,'checkout','-b','candidate')
    (ev/'baseline.py').write_bytes(BASE.encode())
    application = payment_application(spec, plan_data)
    base_files = {PAYMENT_PATH: (ev / 'baseline.py').read_bytes()}
    baseline_identity = application.identity(base_files, executor.metadata(), head=base,
                                             tree=git(repo, 'rev-parse', base + '^{tree}'))
    baseline_execution = application.execute(base_files, executor, baseline_identity)
    write_json(ev / 'baseline-observations.json', baseline_execution)
    mutations = payment_mutations(application, executor, FIXED, baseline_execution, baseline_identity)
    mutations_ok = all(m['killed'] for m in mutations)
    write_json(ev / 'mutation-report.json', mutations)
    ledger = Ledger(); ledger.add('intent_registered', spec=digest(spec), policy=digest(policy), base=base, harness=trusted_hash, scenario=scenario, baseline_hash=file_hash(ev/'baseline.py'), **CURRENT_MARKERS,executor=executor.metadata(),mutation_report=digest(mutations),baseline_observations=digest(baseline_execution))
    governor=Governor(policy)
    required=set(spec['criteria'])|set(policy['required_checks'])|set(GROUPS)
    agent = FixtureAgent(scenario)
    feedback = {}
    termination = 'iteration_budget'
    author = 'coding-agent'
    paths = []
    checks = {}
    binding = {}
    history = []
    for i in range(1, policy['max_iterations']+1):
        p = agent.propose(i,feedback)
        # Reject scope before touching the checkout, including traversal, symlinks and protected paths.
        rejected = rejected_paths(p.files, spec, policy)
        if not rejected and p.files and not (repo/PAYMENT_PATH).resolve().is_relative_to(repo):
            raise ValueError('fixture path escaped checkout')
        session = {'schema_version':'1.0','provider':p.provider,'runtime':'fixture','session_id':f'{scenario}-{i}','agent_id':p.agent,'tool_types':['write'],'claimed_requirements':[]}
        proposal_hash = ledger.add('proposal', iteration=i, agent=p.agent, provider=p.provider, summary=p.summary, input_feedback=feedback, files={k:digest(v) for k,v in p.files.items()}, session=session)
        if rejected:
            paths = sorted(p.files); termination = 'scope_rejected'; checks = {'scope':False,'trusted_harness':True}; ledger.add('proposal_rejected', paths=rejected); break
        for name, content in p.files.items():
            target = repo/name; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(content)
        git(repo,'add','--',*p.files); git(repo,'commit','--allow-empty','-m',f'Agent iteration {i}')
        head = git(repo,'rev-parse','HEAD'); tree = git(repo,'rev-parse','HEAD^{tree}'); paths = snapshot(repo,base)
        binding = {'head':head,'base':base,'spec':digest(spec),'policy':digest(policy),'harness':trusted_hash,'path_semantics':SEGMENT_V2}
        checks,verification = record_candidate(repo,ev,ledger,spec,policy,harness,trusted_hash,paths,binding,i,session,proposal_hash,executor,plan_data,mutations_ok,baseline_execution,baseline_identity)
        feedback = checks.copy()
        score = sum(v is True for v in checks.values()); history.append({'iteration':i,'passed':score,'total':len(checks),'head':head})
        control=governor.observe(iteration=i,tree=tree,checks=checks,required=required,paths=paths,case_count=len(plan_data['cases']),diff_bytes=(ev/f'iteration-{i}.diff').stat().st_size,execution_ok=execution_observed(verification))
        ledger.add('convergence',**control)
        if control['action']!='continue': termination=control['action']; break
    if not binding: binding = {'head':git(repo,'rev-parse','HEAD'),'base':base,'spec':digest(spec),'policy':digest(policy),'harness':trusted_hash,'path_semantics':SEGMENT_V2}
    eval_binding = binding.copy() if history else None
    ledger.add('termination', reason=termination, iterations=len(history))
    approvals = []
    registry = ApprovalRegistry(out / "approval-challenges.sqlite", create=True)
    challenge = registry.issue(binding, author, public_keys)
    nonce, issued_at = challenge["nonce"], challenge["issued_at"]
    ledger.add("approval_challenge_issued", challenge=challenge)
    signing_context = decision_context(nonce, issued_at)
    if termination == 'passed':
        actors = list(policy['approvers'])
        if scenario == 'missing-approval': actors = [a for a in actors if policy['approvers'][a]!='security']
        if scenario == 'self-approval': actors = ['coding-agent']
        approvals = [sign_approval(a, policy['approvers'].get(a, 'self'), author,
                                   binding, signing_context, pairs[a], issued_at=issued_at,
                                   expires_at=challenge["expires_at"]) for a in actors]
        if scenario == 'stale-approval':
            # New commit retains identical code; old approvals/evaluations cannot authorize it.
            git(repo,'commit','--allow-empty','-m','New candidate after approval'); binding = {**binding,'head':git(repo,'rev-parse','HEAD')}
            checks,_ = record_candidate(repo,ev,ledger,spec,policy,harness,trusted_hash,paths,binding,len(history)+1,session,proposal_hash,executor,plan_data,mutations_ok,baseline_execution,baseline_identity,source='harness_refresh')
            eval_binding = binding.copy()
        if scenario == 'stale-eval': eval_binding = {**binding,'head':base}
        if scenario == 'stale-base':
            git(repo,'checkout','main'); git(repo,'commit','--allow-empty','-m','Concurrent target change'); git(repo,'checkout','candidate')
    ledger.add('approvals', approvals=approvals, simulated=True)
    current_head = git(repo,'rev-parse','candidate'); current_base = git(repo,'rev-parse','main')
    inputs = dict(paths=paths, checks=checks, binding=binding, approvals=approvals, author=author, termination=termination, current_head=current_head, current_base=current_base, eval_binding=eval_binding)
    claim = registry.claim(nonce, binding, author, public_keys)
    ledger.add("approval_challenge_claimed", receipt=claim)
    inputs["approval_context"] = claim["context"]
    decision = gate_decision(evaluate_policy(spec,policy,keys=public_keys,**inputs), claim["reason"])
    decision = gate_application_evidence(decision, checks)
    ledger.add('policy_decision', inputs=inputs, decision=decision)
    merged = False
    if decision['authorized']:
        # Local single-process demo: verify refs again immediately before fast-forward.
        if git(repo,'rev-parse','candidate') != binding['head'] or git(repo,'rev-parse','main') != base: raise RuntimeError('refs moved before merge')
        git(repo,'checkout','main'); git(repo,'merge','--ff-only',binding['head']); merged = True
    final_main = git(repo,'rev-parse','main')
    ledger.add('merge_result', merged=merged, main=final_main, candidate=current_head)
    graph = build_graph(spec,ledger.events)
    write_json(ev/'intent-graph.json',graph); (ev/'intent-graph.mmd').write_text(graph_mermaid(graph))
    write_json(ev/'checkpoints.json', [e['payload']['universal'] for e in ledger.events if e['kind']=='checkpoint'])
    write_json(ev/'intent-drift.json', [e['payload'] for e in ledger.events if e['kind']=='intent_drift'])
    coverage = requirement_coverage(spec,checks,paths)
    write_json(ev/'requirement-coverage.json',coverage)
    write_json(ev/'convergence.json',governor.history)
    write_json(ev/'verification.json',[e['payload'] for e in ledger.events if e['kind']=='verification'])
    ledger.write(ev/'ledger.jsonl')
    report = {'scenario':scenario,'executor':executor.metadata(),'mutation_score':{'killed':sum(m['killed'] for m in mutations),'total':len(mutations)},'verification_cases_per_candidate':len(plan_data['cases']),'termination':termination,'decision':decision,'merged':merged,'base':base,'candidate':current_head,'main':final_main,'history':history,'requirement_coverage':coverage,'graph':{'nodes':len(graph['nodes']),'edges':len(graph['edges'])},'ledger_root':ledger.events[-1]['hash']}
    write_json(ev/'report.json',report)
    manifest = {p.name:file_hash(p) for p in sorted(ev.iterdir()) if p.is_file()}; write_json(out/'manifest.json',manifest)
    # Store separately in a real immutable/trusted system; colocated here solely for reproducibility.
    write_json(out/'anchor.json', {'manifest':file_hash(out/'manifest.json'),'ledger_root':report['ledger_root']})
    return report

def audit(out, anchor_path, trust_path, *, profile=CURRENT):
    out = Path(out)
    ev = out / 'evidence'
    files = evidence_files(out)
    anchor = json.loads(regular_file(anchor_path).read_text(), object_pairs_hook=unique_json_members)
    keys = json.loads(regular_file(trust_path).read_text(), object_pairs_hook=unique_json_members)
    manifest_path = regular_file(out / 'manifest.json')
    if file_hash(manifest_path) != anchor['manifest']: raise ValueError('manifest anchor mismatch')
    manifest = json.loads(manifest_path.read_text(), object_pairs_hook=unique_json_members)
    if not isinstance(manifest, dict) or manifest.keys() != files.keys():
        raise ValueError('artifact inventory mismatch')
    if manifest != {name: file_hash(path) for name, path in files.items()}:
        raise ValueError('artifact integrity mismatch')
    events = [json.loads(line, object_pairs_hook=unique_json_members)
              for line in (ev/'ledger.jsonl').read_text().splitlines()]
    root = verify_chain(events)
    if root != anchor['ledger_root']: raise ValueError('ledger anchor mismatch')
    spec = load_config(ev/'spec.toml'); policy = load_config(ev/'policy.toml'); init = events[0]['payload']
    d = next(e['payload'] for e in events if e['kind']=='policy_decision'); inputs = d['inputs']
    semantics = validate_profile(profile, events, inputs)
    if profile in (CURRENT, HISTORICAL_RC1):
        validate_runner_configuration(spec, policy)
    else:
        validate_spec(spec, semantics=semantics)
    digest_harness = current_harness_digest if profile == CURRENT else historical_harness_digest
    if profile == CURRENT and file_hash(ev / 'acceptance.py') != file_hash(Path(__file__).with_name('application_worker.py')):
        raise ValueError('application worker artifact mismatch')
    if init['spec'] != digest(spec) or init['policy'] != digest(policy) or init['harness'] != digest_harness(ev/'acceptance.py',ev/'verification-plan.json'):
        raise ValueError('configuration provenance mismatch')
    verify_intent_evidence(ev,spec,events,semantics=semantics)
    verify_verification_evidence(ev,spec,policy,events,current=profile == CURRENT)
    replay = _evaluate_recorded_policy(
        spec, policy, keys=keys, profile=profile, semantics=semantics, **inputs,
    )
    if profile in (CURRENT, HISTORICAL_RC1):
        replay = gate_decision(replay, verify_recorded_claim(events, inputs, keys))
    if profile == CURRENT:
        replay = gate_application_evidence(replay, inputs['checks'])
    if replay != d['decision']: raise ValueError('policy replay mismatch')
    result = events[-1]['payload']; report = json.loads((ev/'report.json').read_text())
    if report['ledger_root'] != root or report['decision'] != replay or report['merged'] != result['merged'] or report['main'] != result['main']: raise ValueError('report mismatch')
    if result['merged'] != replay['authorized'] or (result['merged'] and result['main'] != inputs['binding']['head']): raise ValueError('merge authorization mismatch')
    if profile in (CURRENT, HISTORICAL_RC1):
        from .audit_consistency import verify_current_evidence
        verify_current_evidence(ev, spec, policy, events, report)
    return {'integrity':'verified','policy_replay':'verified','intent_graph':'verified','checkpoint_contract':'verified','structural_drift_replay':'verified','verification_replay':'verified','convergence_replay':'verified','merged':result['merged'],'ledger_root':root,'limitations':'Does not re-execute tests or attest an external Git server.'}


def verify_intent_evidence(ev,spec,events,*,semantics=SEGMENT_V2):
    init=events[0]['payload']
    if init['baseline_hash'] != file_hash(ev/'baseline.py'): raise ValueError('baseline provenance mismatch')
    proposals={e['hash']:e['payload'] for e in events if e['kind']=='proposal'}
    cp_events=[e['payload'] for e in events if e['kind']=='checkpoint']
    drift_events=[e['payload'] for e in events if e['kind']=='intent_drift']
    eval_events=[e['payload'] for e in events if e['kind']=='evaluation']
    if not len(cp_events)==len(drift_events)==len(eval_events): raise ValueError('incomplete candidate evidence')
    for cp,dr,evl in zip(cp_events,drift_events,eval_events):
        i=cp['iteration']; binding=cp['binding']; uni=cp['universal']; proposal=proposals.get(uni['proposal_event_hash'])
        if type(i) is not int or i <= 0:
            raise ValueError('invalid checkpoint iteration')
        candidate = ev / f'candidate-{i}.py'
        if proposal is None or cp['diff_hash'] != file_hash(ev/f'iteration-{i}.diff') or cp['candidate_hash'] != file_hash(candidate): raise ValueError('checkpoint provenance mismatch')
        content = candidate.read_bytes().decode('utf-8') if semantics == SEGMENT_V2 else candidate.read_text()
        if digest(content) != proposal['files'].get(PAYMENT_PATH): raise ValueError('proposal content mismatch')
        expected=make_checkpoint(spec['id'],proposal['session'],binding,cp['tree'],cp['paths'],cp['diff_hash'],uni['proposal_event_hash'],source=uni['source'])
        if uni!=expected or binding!=dr['binding'] or binding!=evl['binding'] or i!=dr['iteration'] or i!=evl['iteration']: raise ValueError('checkpoint binding mismatch')
        observed=drift(spec,{'app/payments.py':(ev/'baseline.py').read_text()},{'app/payments.py':(ev/f'candidate-{i}.py').read_text()},cp['paths'],semantics=semantics)
        coverage=requirement_coverage(spec,evl['checks'],cp['paths'],semantics=semantics)
        if observed!=dr['result'] or evl['checks']['intent_drift']!=observed['passed'] or evl['checks']['requirement_coverage']!=all(r['verified'] for r in coverage) or evl['checks']['checkpoint_binding'] is not True: raise ValueError('intent evaluation mismatch')
    read=lambda name:json.loads((ev/name).read_text())
    graph=build_graph(spec,events)
    if read('intent-graph.json')!=graph or (ev/'intent-graph.mmd').read_text()!=graph_mermaid(graph): raise ValueError('intent graph mismatch')
    if read('checkpoints.json')!=[cp['universal'] for cp in cp_events] or read('intent-drift.json')!=drift_events: raise ValueError('derived checkpoint or drift mismatch')
    d=next(e['payload'] for e in events if e['kind']=='policy_decision')['inputs']
    coverage=requirement_coverage(spec,d['checks'],d['paths'],semantics=semantics)
    if read('requirement-coverage.json')!=coverage: raise ValueError('requirement coverage mismatch')
    if d['termination']=='passed' and not any(e['binding']==d['binding'] and e['checks']==d['checks'] for e in eval_events): raise ValueError('missing decision-bound evaluation')
    report=read('report.json')
    if report['requirement_coverage']!=coverage or report['graph']!={'nodes':len(graph['nodes']),'edges':len(graph['edges'])}: raise ValueError('intent report mismatch')


def verify_verification_evidence(ev,spec,policy,events,*,current):
    read=lambda name:json.loads((ev/name).read_text())
    plan_data=read('verification-plan.json'); mutations=read('mutation-report.json'); baseline_execution=read('baseline-observations.json'); init=events[0]['payload']
    if init['baseline_observations']!=digest(baseline_execution): raise ValueError('baseline observation mismatch')
    if plan_data!=plan() or init['mutation_report']!=digest(mutations): raise ValueError('verification plan or mutation evidence mismatch')
    sources=mutation_sources(FIXED)
    if [m['mutant'] for m in mutations]!=list(sources): raise ValueError('mutation inventory mismatch')
    if current:
        application = payment_application(spec, plan_data)
        base = (ev / 'baseline.py').read_bytes()
        reference = application.identity({PAYMENT_PATH: base}, init['executor'],
                                         head=init['base'], tree=candidate_tree(base))
        if baseline_execution.get('identity') != reference:
            raise ValueError('baseline application identity mismatch')
    for m in mutations:
        if current:
            identity = application.identity({PAYMENT_PATH: sources[m['mutant']].encode()}, init['executor'])
            if m['execution'].get('identity') != identity:
                raise ValueError('mutation application identity mismatch')
            assessment = application.assess(m['execution'], identity)
            killed = assessment['coverage_complete'] and assessment['classification'] == 'INADMISSIBLE'
        else:
            killed=m['execution']['status']=='ok' and not all(evaluate(plan_data,m['execution'],baseline_execution)['checks'].values())
        if m['source_digest']!=digest(sources[m['mutant']]) or killed!=m['killed']: raise ValueError('mutation replay mismatch')
    verification=[e['payload'] for e in events if e['kind']=='verification']; evals=[e['payload'] for e in events if e['kind']=='evaluation']; checkpoints=[e['payload'] for e in events if e['kind']=='checkpoint']; controls=[e['payload'] for e in events if e['kind']=='convergence']
    if read('verification.json')!=verification or len(verification)!=len(evals) or len(evals)!=len(checkpoints): raise ValueError('verification inventory mismatch')
    governor=Governor(policy)
    required=set(spec['criteria'])|set(policy['required_checks'])
    if current:
        required.update(GROUPS)
    for v,e,cp in zip(verification,evals,checkpoints):
        if current:
            content = (ev / f"candidate-{cp['iteration']}.py").read_bytes()
            identity = application.identity({PAYMENT_PATH: content}, init['executor'],
                                            head=cp['binding']['head'], tree=cp['tree'])
            if v['execution'].get('identity') != identity:
                raise ValueError('candidate application identity mismatch')
            expected = payment_checks(application, v['execution'], identity, baseline_execution, reference)
            observed = execution_observed(expected)
        else:
            expected = evaluate(plan_data, v['execution'], baseline_execution)
            observed = v['execution']['status'] == 'ok'
        if v['binding']!=e['binding'] or v['iteration']!=e['iteration'] or expected!=v['result'] or any(e['checks'].get(k)!=val for k,val in expected['checks'].items()) or e['checks'].get('mutation_adequacy')!=all(m['killed'] for m in mutations): raise ValueError('verification replay mismatch')
        if cp['universal']['source']=='harness_refresh': continue
        i=e['iteration']
        governor.observe(iteration=i,tree=cp['tree'],checks=e['checks'],required=required,paths=cp['paths'],case_count=len(plan_data['cases']),diff_bytes=(ev/f'iteration-{i}.diff').stat().st_size,execution_ok=observed)
    if governor.history!=controls or read('convergence.json')!=controls: raise ValueError('convergence replay mismatch')
    termination=next(e['payload']['reason'] for e in events if e['kind']=='termination')
    if controls and controls[-1]['action']!=('continue' if termination == 'scope_rejected' else termination): raise ValueError('convergence termination mismatch')
    report=read('report.json')
    if report['executor']!=init['executor'] or report['mutation_score']!={'killed':sum(m['killed'] for m in mutations),'total':len(mutations)} or report['verification_cases_per_candidate']!=len(plan_data['cases']) or report['termination']!=termination: raise ValueError('verification report mismatch')

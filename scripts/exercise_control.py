#!/usr/bin/env python3
"""Deterministic exercise state/evidence control. Stdlib only.

Sole intended writer of .exercise/state.json and evidence/proof renders.
Gate approvals are user permission-prompt actions; the OpenCode guard
converts exact gate commands to ask only in the correct phase. This is tamper-evident workflow control, not an OS boundary.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, uuid
from datetime import datetime, timezone
from pathlib import Path

PHASES=["research","gate1_pending","building","verify","gate2_pending","approved","approved_unproven"]
LEGAL={("research","gate1_pending"),("gate1_pending","building"),("gate1_pending","research"),
("building","verify"),("building","research"),("verify","gate2_pending"),("verify","building"),("verify","research"),
("gate2_pending","building"),("gate2_pending","research"),
("gate2_pending","approved"),("gate2_pending","approved_unproven"),
("approved","building"),("approved","research"),("approved_unproven","building"),("approved_unproven","research")}
REQUIRED=["EXERCISE-SPEC.md","RESEARCH.md","PLAN.md","exercise.json","INSTRUCTOR.md"]
TREE_FILES=["EXERCISE-SPEC.md","RESEARCH.md","PLAN.md","exercise.json","INSTRUCTOR.md"]
TREE_DIRS=["src","detection","tests","variants","ground-truth","data","instructor"]
SECRET_PATTERNS=[(r"AKIA[0-9A-Z]{16}","AWS access key"),(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----","private key"),
(r"(?i)(password|passwd|secret|api[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}['\"]","hardcoded credential"),
(r"gh[pousr]_[A-Za-z0-9]{30,}","GitHub token"),(r"sk-[A-Za-z0-9_-]{20,}","API key")]
TEST_CATEGORIES={
 "clean_start":["clean_start","clean start"], "telemetry":["telemetry","fixture","detector_matches"],
 "detection":["detect","alert"], "benign_fp":["benign","false_positive","no_alert"],
 "scoring_perfect":["perfect"], "scoring_partial":["partial"], "scoring_none":["no_detection","none"],
 "reset_cleanup":["reset","cleanup"], "idempotent_second_run":["idempotent","second"],
 "variant":["variant","held_out","held-out"]}

def now(): return datetime.now(timezone.utc).isoformat()
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def root_of(args): return Path(getattr(args,"root",".") or ".").resolve()
def state_path(root): return root/".exercise/state.json"
def load_state(root,create=False):
    p=state_path(root)
    if not p.exists():
        if create: return new_state(root)
        raise SystemExit("FAIL no .exercise/state.json; run install/init first")
    try: s=json.loads(p.read_text())
    except Exception as e: raise SystemExit(f"FAIL invalid state JSON: {e}")
    if s.get("schema")!=2:
        # Migrate legacy state in memory; next transition writes schema 2.
        s={"schema":2,"exercise_id":str(uuid.uuid4()),"exercise":s.get("exercise",""),
           "phase":s.get("phase","research"),"pack":{},"hashes":{},"gate1":None,"gate2":None,
           "verify":None,"history":[],"legacy":s}
    if s.get("phase") not in PHASES: raise SystemExit(f"FAIL invalid phase {s.get('phase')!r}")
    return s
def new_state(root):
    return {"schema":2,"exercise_id":str(uuid.uuid4()),"exercise":"","phase":"research",
      "pack":{"version":read_text(root/"PACK-VERSION").strip(),"manifest_hash":sha_file(root/"PACK-MANIFEST.sha256") if (root/"PACK-MANIFEST.sha256").exists() else None},
      "hashes":{},"gate1":None,"gate2":None,"verify":None,"history":[]}
def read_text(p): return Path(p).read_text(errors="ignore") if Path(p).exists() else ""
def save_state(root,s):
    p=state_path(root); p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(".tmp"); tmp.write_text(json.dumps(s,indent=2)+"\n"); tmp.replace(p)
def transition(root,s,to,actor,reason=""):
    frm=s["phase"]
    if (frm,to) not in LEGAL: raise SystemExit(f"FAIL illegal transition {frm} -> {to}")
    prev=sha_bytes(canonical(s))
    s["phase"]=to
    s.setdefault("history",[]).append({"from":frm,"to":to,"at":now(),"actor":actor,"reason":reason,"prev_state_hash":prev})
    save_state(root,s); print(f"STATE {frm} -> {to}")
def tree_files(root):
    files=[]
    for name in TREE_FILES:
        if (root/name).is_file(): files.append(root/name)
    if (root/"scripts/reset.py").is_file(): files.append(root/"scripts/reset.py")
    for d in TREE_DIRS:
        base=root/d
        if base.exists():
            for p in sorted(base.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts: files.append(p)
    return sorted(set(files),key=lambda p:str(p.relative_to(root)))
def tree_hash(root):
    h=hashlib.sha256(); entries=[]
    for p in tree_files(root):
        rel=str(p.relative_to(root)); digest=sha_file(p); entries.append({"path":rel,"sha256":digest})
        h.update(rel.encode()+b"\0"+digest.encode()+b"\n")
    return h.hexdigest(),entries
def file_hashes(root,names):
    return {n:(sha_file(root/n) if (root/n).is_file() else None) for n in names}
def evidence_write(root,kind,obj):
    d=root/".exercise/evidence"; d.mkdir(parents=True,exist_ok=True)
    nums=[]
    for p in d.glob("*.json"):
        m=re.match(r"(\d+)-",p.name)
        if m: nums.append(int(m.group(1)))
    n=max(nums,default=0)+1; p=d/f"{n:04d}-{kind}.json"
    obj={"kind":kind,"recorded_at":now(),**obj}; p.write_text(json.dumps(obj,indent=2)+"\n")
    return p,sha_file(p),obj
def latest_evidence(root,kind):
    d=root/".exercise/evidence"
    if not d.exists(): return None,None,None
    cand=sorted(d.glob(f"*-{kind}.json"))
    if not cand: return None,None,None
    p=cand[-1]
    try: return p,sha_file(p),json.loads(p.read_text())
    except Exception: return p,sha_file(p),None

def parse_research(root):
    text=read_text(root/"RESEARCH.md"); claims=[]; errors=[]
    for i,line in enumerate(text.splitlines(),1):
        if not line.strip().startswith("|"): continue
        cells=[c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells)<7 or cells[0].lower() in ("id","claim id") or set(cells[0])<=set("-: "): continue
        # id | claim | load-bearing | URL | accessed | section/excerpt | label | assumption
        if not re.search(r"https?://",cells[3] if len(cells)>3 else ""): continue
        label=cells[6].lower() if len(cells)>6 else ""
        claims.append({"line":i,"id":cells[0],"claim":cells[1],"load_bearing":cells[2].lower() in ("yes","true","load-bearing","y"),
          "url":cells[3],"accessed":cells[4],"section":cells[5],"label":label,"assumption":cells[7] if len(cells)>7 else ""})
        if label not in ("verified","inferred","unproven"): errors.append(f"RESEARCH.md:{i} bad label {label!r}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",cells[4]): errors.append(f"RESEARCH.md:{i} accessed must be YYYY-MM-DD")
        if len(cells)<8 or not cells[5] or not cells[7]: errors.append(f"RESEARCH.md:{i} missing section/assumption")
    if not claims: errors.append("RESEARCH.md has no parseable claim table rows with URLs")
    if claims and not any(c["load_bearing"] for c in claims): errors.append("RESEARCH.md has no load-bearing claim")
    return claims,errors

def validate_research_ready(root):
    errors=[]
    for name in ["EXERCISE-SPEC.md","RESEARCH.md","PLAN.md","exercise.json"]:
        if not (root/name).is_file(): errors.append(f"missing {name}")
    spec=read_text(root/"EXERCISE-SPEC.md")
    if "<name>" in spec or "[DESCRIBE" in spec: errors.append("EXERCISE-SPEC.md still has template placeholders")
    if not re.search(r"(?i)allowlist",spec): errors.append("spec missing allowlist")
    if not re.search(r"(?i)out of scope|must not|synthetic",spec): errors.append("spec missing out-of-scope/synthetic boundary")
    claims,cerr=parse_research(root); errors+=cerr
    plan=read_text(root/"PLAN.md")
    for word in ["detect","score","reset","test","instructor"]:
        if word not in plan.lower(): errors.append(f"PLAN.md missing {word}")
    contract=load_contract(root,errors)
    return errors,claims,contract

def load_contract(root,errors=None):
    p=root/"exercise.json"
    if not p.exists(): return None
    try: c=json.loads(p.read_text())
    except Exception as e:
        if errors is not None: errors.append(f"exercise.json invalid JSON: {e}")
        return None
    if errors is not None:
        for k in ["scope_allowlist","out_of_scope","stages","commands","ground_truth_path"]:
            if k not in c: errors.append(f"exercise.json missing {k}")
        if not c.get("scope_allowlist"): errors.append("exercise.json scope_allowlist empty")
        cmds=c.get("commands",{})
        for k in ["test","reset","cleanup_check"]:
            if k not in cmds: errors.append(f"exercise.json commands missing {k}")
            elif not isinstance(cmds[k],list): errors.append(f"exercise.json commands.{k} must be argv array")
        gt=c.get("ground_truth_path")
        # Ground truth is built in building phase; static verify checks existence.
    return c

def validate_reports(root,require_categories=True):
    errors=[]; th,_=tree_hash(root)
    tp,thash,tester=latest_evidence(root,"tester")
    if not tester: errors.append("missing structured tester report (.exercise/evidence/*-tester.json)")
    else:
        if tester.get("tree_hash")!=th: errors.append("tester report stale (tree hash mismatch)")
        if tester.get("exit_code")!=0: errors.append("tester report exit_code != 0")
        cats=set(tester.get("categories",[]))
        if require_categories:
            missing=[c for c in TEST_CATEGORIES if c not in cats]
            if missing: errors.append("tester report missing categories: "+", ".join(missing))
    rp=root/"reports/review.json"; reviewer=None
    if not rp.is_file(): errors.append("missing reports/review.json")
    else:
        try: reviewer=json.loads(rp.read_text())
        except Exception as e: errors.append(f"reports/review.json invalid JSON: {e}")
    if reviewer:
        if reviewer.get("tree_hash")!=th: errors.append("reviewer report stale (tree hash mismatch)")
        findings=reviewer.get("findings")
        if not isinstance(findings,list): errors.append("reviewer findings must be a list")
        else:
            blocking=[f for f in findings if str(f.get("severity","")).lower() in ("critical","high","blocking") and str(f.get("status","open")).lower()=="open"]
            if blocking: errors.append(f"reviewer has {len(blocking)} open blocking findings")
            if reviewer.get("blocking_open",len(blocking))!=len(blocking): errors.append("reviewer blocking_open inconsistent")
        claims,_=parse_research(root)
        checked={str(x.get("claim_id")) for x in reviewer.get("citations_checked",[]) if isinstance(x,dict)}
        missing=[c["id"] for c in claims if c["load_bearing"] and c["id"] not in checked]
        if missing: errors.append("reviewer did not check load-bearing citations: "+", ".join(missing))
    return errors,{"tree_hash":th,"tester_path":str(tp) if tp else None,"tester_hash":thash,"reviewer":reviewer}

def static_checks(root,phase=None):
    checks=[]
    def check(cond,msg): checks.append({"status":"pass" if cond else "fail","detail":msg}); return cond
    for name in REQUIRED: check((root/name).is_file(),f"{name} exists")
    errors,claims,contract=validate_research_ready(root)
    # INSTRUCTOR is not required at research-complete, but is for verify.
    research_errors=[e for e in errors if not e.startswith("missing INSTRUCTOR")]
    check(not research_errors,"research/spec/plan/contract valid"+("" if not research_errors else ": "+"; ".join(research_errors)))
    check(bool(list((root/"src").glob("*.py"))) if (root/"src").exists() else False,"src/*.py exists")
    check(bool(list((root/"tests").glob("test_*.py"))) if (root/"tests").exists() else False,"tests/test_*.py exists")
    check((root/"scripts/reset.py").is_file(),"scripts/reset.py exists")
    if (root/"scripts/reset.py").is_file():
        t=read_text(root/"scripts/reset.py")
        check(bool(re.search(r"(?i)allowlist|scope|confirm|refuse|outside",t)),"reset has scope/confirm guard")
    symlinks=[str(p.relative_to(root)) for p in root.rglob("*") if p.is_symlink() and ".git" not in p.parts]
    check(not symlinks,"no symlinks"+("" if not symlinks else ": "+", ".join(symlinks)))
    hits=[]
    for p in root.rglob("*"):
        if not p.is_file() or {".git","node_modules","__pycache__",".pytest_cache"} & set(p.parts): continue
        if p.suffix.lower() in {".png",".jpg",".jpeg",".gif",".pdf",".zip",".dll",".exe",".pyc"}: continue
        text=read_text(p)
        for pat,label in SECRET_PATTERNS:
            if re.search(pat,text): hits.append(f"{p.relative_to(root)}: {label}")
    check(not hits,"no secret-looking strings"+("" if not hits else ": "+"; ".join(hits)))
    # Pack manifest integrity if present.
    manifest=root/"PACK-MANIFEST.sha256"
    if manifest.exists():
        bad=[]
        for line in manifest.read_text().splitlines():
            if not line.strip(): continue
            digest,rel=line.split(None,1); rel=rel.strip().lstrip("*")
            if not (root/rel).is_file() or sha_file(root/rel)!=digest: bad.append(rel)
        check(not bad,"pack manifest integrity"+("" if not bad else ": "+", ".join(bad)))
    else:
        check(False,"PACK-MANIFEST.sha256 exists")
    return checks

def render_proof(root,s,verify_obj):
    th,_=tree_hash(root)
    lines=["# Proof bundle","",f"- Phase: `{s['phase']}`",f"- Tree hash: `{th}`",
      f"- Verify mode: **{verify_obj.get('mode','unknown').upper()}**",
      f"- Static checks: {sum(c['status']=='pass' for c in verify_obj.get('checks',[]))} pass / {sum(c['status']=='fail' for c in verify_obj.get('checks',[]))} fail",
      "- Gate 2 requires the instructor to click Allow once on the OpenCode permission prompt. Unproven work can only become `approved_unproven`, never `approved`.",""]
    if verify_obj.get("mode")=="unproven":
        lines += ["## UNPROVEN",verify_obj.get("unproven",{}).get("reason","VM proof unavailable."),"","Exact commands:"]+[f"- `{c}`" for c in verify_obj.get("unproven",{}).get("exact_commands",[])]+[""]
    (root/"PROOF.md").write_text("\n".join(lines))
    vlines=["# Verify report","",f"Mode: **{verify_obj.get('mode','unknown').upper()}**",f"Tree hash: `{th}`",""]
    for c in verify_obj.get("checks",[]): vlines.append(f"- {c['status'].upper()} {c['detail']}")
    if verify_obj.get("mode")=="unproven":
        vlines += ["","## UNPROVEN",verify_obj.get("unproven",{}).get("reason",""),""]+[f"- `{c}`" for c in verify_obj.get("unproven",{}).get("exact_commands",[])]
    (root/"VERIFY-REPORT.md").write_text("\n".join(vlines)+"\n")

def cmd_init(args):
    root=root_of(args); p=state_path(root)
    if p.exists() and not args.force: print("state exists; use --force to reinitialise"); return 0
    s=new_state(root); save_state(root,s); print(f"initialised {p} phase=research"); return 0
def cmd_status(args):
    root=root_of(args); s=load_state(root); th,_=tree_hash(root)
    health=root/".exercise/guard-health.json"
    print(json.dumps({"phase":s["phase"],"exercise_id":s.get("exercise_id"),"tree_hash":th,
      "guard_health_present":health.exists(),"gate1":s.get("gate1"),"gate2":s.get("gate2"),
      "verify":s.get("verify"),"history":s.get("history",[])[-5:]},indent=2))
    return 0
def cmd_doctor(args):
    root=root_of(args); ok=True
    for rel in ["opencode.jsonc","AGENTS.md",".opencode/plugins/exercise-guard/index.ts",".opencode/commands/exercise-status.md",".opencode/skills/vm-verify/SKILL.md","scripts/exercise_control.py","scripts/exercise_verify.py",".exercise/state.json","PACK-MANIFEST.sha256"]:
        exists=(root/rel).exists(); ok=ok and exists; print(f"{'PASS' if exists else 'FAIL'} {rel}")
    health=root/".exercise/guard-health.json"
    print(f"{'PASS' if health.exists() else 'WARN'} guard health marker {health} (absent until OpenCode loads plugin)")
    if health.exists(): print(health.read_text())
    return 0 if ok else 1
def cmd_research_complete(args):
    root=root_of(args); s=load_state(root)
    if s["phase"]!="research": raise SystemExit("FAIL research-complete only from research")
    errors,claims,contract=validate_research_ready(root)
    if errors: raise SystemExit("FAIL research not ready:\n- "+"\n- ".join(errors))
    s["hashes"]=file_hashes(root,["EXERCISE-SPEC.md","RESEARCH.md","PLAN.md","exercise.json"])
    s["exercise"]=contract.get("name","") if contract else ""
    evidence_write(root,"research",{"hashes":s["hashes"],"claims":claims})
    transition(root,s,"gate1_pending","agent","research-complete")
    print("Instructor: review RESEARCH.md/PLAN.md, then click Allow once on the Gate 1 permission prompt (manual fallback: python3 scripts/exercise_control.py gate1-approve)")
    return 0
def cmd_gate1(args):
    root=root_of(args); s=load_state(root)
    if s["phase"]!="gate1_pending": raise SystemExit("FAIL Gate 1 only from gate1_pending")
    current=file_hashes(root,["EXERCISE-SPEC.md","RESEARCH.md","PLAN.md","exercise.json"])
    if current!=s.get("hashes"): raise SystemExit(f"FAIL Gate 1 artefacts changed since research-complete\napproved-candidate={s.get('hashes')}\ncurrent={current}")
    if args.action=="gate1-reject":
        transition(root,s,"research","user-permission",args.reason or "Gate 1 rejected"); return 0
    s["gate1"]={"approved_at":now(),"hashes":current}
    transition(root,s,"building","user-permission","Gate 1 approved"); return 0
def find_pytest_python(root):
    for cand in [root/".venv/bin/python",Path("/tmp/opencode/venv/bin/python"),Path(sys.executable)]:
        if cand.exists():
            r=subprocess.run([str(cand),"-m","pytest","--version"],capture_output=True,text=True,timeout=20)
            if r.returncode==0: return str(cand)
    return None
def cmd_run_tests(args):
    root=root_of(args); s=load_state(root)
    if s["phase"] not in ("building","verify"): raise SystemExit("FAIL run-tests only in building/verify")
    py=find_pytest_python(root)
    if not py: raise SystemExit("FAIL pytest not available; instructor installs it in .venv or VM")
    th,entries=tree_hash(root)
    with tempfile.TemporaryDirectory(prefix="exercise-test-") as td:
        work=Path(td)/"repo"; work.mkdir()
        for p in tree_files(root):
            dest=work/p.relative_to(root); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dest)
        # Tests may read data/ and ground-truth/; already copied via tree dirs.
        env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTEST_DISABLE_PLUGIN_AUTOLOAD":"1"}
        r=subprocess.run([py,"-m","pytest","-q","-p","no:cacheprovider"],cwd=work,capture_output=True,text=True,timeout=180,env=env)
    out=(r.stdout+"\n"+r.stderr).strip()
    test_names=[]
    for p in (root/"tests").glob("test_*.py"):
        test_names += re.findall(r"^def (test_\w+)",read_text(p),re.M)
    cats=[]
    joined=" ".join(test_names).lower()
    for cat,keys in TEST_CATEGORIES.items():
        if any(k in joined for k in keys): cats.append(cat)
    obj={"tree_hash":th,"command":[py,"-m","pytest","-q","-p","no:cacheprovider"],"exit_code":r.returncode,
      "output_tail":out[-4000:],"output_hash":sha_bytes(out.encode()),"test_names":test_names,"categories":cats,
      "isolated_copy":True}
    p,digest,_=evidence_write(root,"tester",obj)
    print(out[-2000:]); print(f"tester report {p} sha256={digest} categories={cats}")
    return r.returncode
def cmd_build_complete(args):
    root=root_of(args); s=load_state(root)
    if s["phase"]!="building": raise SystemExit("FAIL build-complete only from building")
    errors,info=validate_reports(root)
    if errors: raise SystemExit("FAIL build not complete:\n- "+"\n- ".join(errors))
    evidence_write(root,"build-complete",info)
    transition(root,s,"verify","agent","tester+reviewer current"); return 0
def cmd_verify(args):
    root=root_of(args); s=load_state(root)
    if s["phase"]!="verify": raise SystemExit("FAIL verify only from verify")
    checks=static_checks(root,s["phase"])
    report_errors,info=validate_reports(root)
    for e in report_errors: checks.append({"status":"fail","detail":e})
    failed=[c for c in checks if c["status"]=="fail"]
    th,_=tree_hash(root)
    if args.vm_evidence:
        evp=root/args.vm_evidence
        if not evp.is_file(): raise SystemExit("FAIL VM evidence file missing")
        try: vm=json.loads(evp.read_text())
        except Exception as e: raise SystemExit(f"FAIL VM evidence invalid JSON: {e}")
        if vm.get("tree_hash")!=th: raise SystemExit("FAIL VM evidence stale (tree hash mismatch)")
        for k in ["snapshot_id","commands","stage_evidence","detection","benign","scoring_runs","reset","second_run"]:
            if k not in vm: raise SystemExit(f"FAIL VM evidence missing {k}")
        mode="proven"; verify={"mode":mode,"tree_hash":th,"checks":checks,"vm":vm,"vm_evidence_hash":sha_file(evp)}
    else:
        mode="unproven"
        verify={"mode":mode,"tree_hash":th,"checks":checks,
          "unproven":{"reason":args.reason or "Snapshot VM proof unavailable in this run.",
            "exact_commands":args.command or ["python3 scripts/exercise_control.py run-tests","python3 scripts/exercise_verify.py .","Run setup/telemetry/detection/scoring/reset/second-run on a clean snapshot VM and record log evidence."]}}
    p,digest,_=evidence_write(root,"verify",verify)
    s["verify"]={"mode":mode,"tree_hash":th,"evidence":str(p.relative_to(root)),"evidence_hash":digest,"recorded_at":now()}
    render_proof(root,s,verify)
    if failed:
        save_state(root,s)
        print("\n".join(f"FAIL {c['detail']}" for c in failed)); print(f"verify evidence {p} mode={mode}")
        return 1
    transition(root,s,"gate2_pending","agent",f"verify {mode}")
    print(f"verify PASS static/reports; mode={mode}; evidence={p}")
    print("Instructor: click Allow once on the Gate 2 permission prompt (manual fallback: python3 scripts/exercise_control.py "+("gate2-approve" if mode=="proven" else "gate2-approve-unproven --acknowledge-unproven")+")")
    return 0
def cmd_gate2(args):
    root=root_of(args); s=load_state(root)
    if s["phase"]!="gate2_pending": raise SystemExit("FAIL Gate 2 only from gate2_pending")
    th,_=tree_hash(root); verify=s.get("verify") or {}
    if verify.get("tree_hash")!=th: raise SystemExit("FAIL verification stale (tree changed)")
    mode=verify.get("mode")
    if args.action=="gate2-approve":
        if mode!="proven": raise SystemExit("FAIL cannot approve unproven exercise as approved; use gate2-approve-unproven --acknowledge-unproven")
        s["gate2"]={"approved_at":now(),"mode":mode,"tree_hash":th}; transition(root,s,"approved","user-permission","Gate 2 approved")
    else:
        if not args.acknowledge_unproven: raise SystemExit("FAIL pass --acknowledge-unproven")
        if mode!="unproven": raise SystemExit("FAIL gate2-approve-unproven only for unproven verify")
        s["gate2"]={"approved_at":now(),"mode":mode,"tree_hash":th,"acknowledged_unproven":True}
        transition(root,s,"approved_unproven","user-permission","Gate 2 approved as UNPROVEN")
    return 0
def cmd_reopen(args):
    root=root_of(args); s=load_state(root)
    if s["phase"] not in ("verify","gate2_pending"): raise SystemExit("FAIL reopen only from verify/gate2_pending")
    s["verify"]=None; s["gate2"]=None; transition(root,s,"building","user-terminal",args.reason or "reopened"); return 0
def cmd_iterate(args):
    """Follow-up build prompt that does not need new research.

    The user's new prompt is the authorisation to leave a frozen/verified
    state. Gate 1 and the approved research/plan remain in force; prior
    verification and Gate 2 are cleared because the tree is about to change.
    """
    root=root_of(args); s=load_state(root)
    if s["phase"]=="building":
        print("already building; continue with the follow-up prompt"); return 0
    if s["phase"] not in ("verify","gate2_pending","approved","approved_unproven"):
        raise SystemExit("FAIL iterate only from building/verify/gate2_pending/approved states; research or Gate 1 must finish first")
    if not s.get("gate1"):
        raise SystemExit("FAIL iterate requires an approved Gate 1; use re-research/research-complete first")
    s["verify"]=None; s["gate2"]=None
    transition(root,s,"building","user-prompt",args.reason or "follow-up build prompt; no new research required")
    return 0
def cmd_re_research(args):
    """Follow-up prompt that changes load-bearing facts or design.

    Clears Gate 1/Gate 2/verification so the revised exercise must pass
    research-complete and a fresh instructor Gate 1 before building.
    """
    root=root_of(args); s=load_state(root)
    if s["phase"]=="research":
        print("already research; continue with the revised prompt"); return 0
    s["hashes"]={}; s["gate1"]=None; s["gate2"]=None; s["verify"]=None
    transition(root,s,"research","user-prompt",args.reason or "follow-up prompt requires new research")
    return 0
def cmd_reset_exercise(args):
    root=root_of(args); s=load_state(root)
    if s["phase"] not in ("approved","approved_unproven"): raise SystemExit("FAIL reset-exercise only from approved states")
    archive=root/".exercise/archive"/s.get("exercise_id","unknown"); archive.mkdir(parents=True,exist_ok=True)
    shutil.copy2(state_path(root),archive/"state.json")
    ns=new_state(root); save_state(root,ns); print(f"archived to {archive}; new exercise {ns['exercise_id']} phase=research"); return 0
def cmd_hash_tree(args):
    root=root_of(args); th,entries=tree_hash(root); print(json.dumps({"tree_hash":th,"files":entries},indent=2)); return 0
def cmd_static(args):
    root=root_of(args); checks=static_checks(root)
    for c in checks: print(f"{c['status'].upper()} {c['detail']}")
    failed=[c for c in checks if c["status"]=="fail"]
    print(f"{'ALL STATIC CHECKS PASS' if not failed else str(len(failed))+' FAILURE(S)'} — static only; VM proof separate")
    return 1 if failed else 0

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",default=".")
    sub=ap.add_subparsers(dest="action",required=True)
    for name in ["init","status","doctor","research-complete","gate1-approve","gate1-reject","run-tests","build-complete","verify","gate2-approve","gate2-approve-unproven","reopen","iterate","re-research","reset-exercise","hash-tree","static"]:
        p=sub.add_parser(name); p.add_argument("--root",default=argparse.SUPPRESS)
        if name=="init": p.add_argument("--force",action="store_true")
        if name in ("gate1-reject","reopen","iterate","re-research"): p.add_argument("--reason",default="")
        if name=="verify":
            p.add_argument("--unproven",action="store_true"); p.add_argument("--reason",default="")
            p.add_argument("--command",action="append",default=[]); p.add_argument("--vm-evidence",default="")
        if name=="gate2-approve-unproven": p.add_argument("--acknowledge-unproven",action="store_true")
    args=ap.parse_args()
    dispatch={"init":cmd_init,"status":cmd_status,"doctor":cmd_doctor,"research-complete":cmd_research_complete,
      "gate1-approve":cmd_gate1,"gate1-reject":cmd_gate1,"run-tests":cmd_run_tests,"build-complete":cmd_build_complete,
      "verify":cmd_verify,"gate2-approve":cmd_gate2,"gate2-approve-unproven":cmd_gate2,"reopen":cmd_reopen,"iterate":cmd_iterate,"re-research":cmd_re_research,
      "reset-exercise":cmd_reset_exercise,"hash-tree":cmd_hash_tree,"static":cmd_static}
    return dispatch[args.action](args)
if __name__=="__main__": sys.exit(main())

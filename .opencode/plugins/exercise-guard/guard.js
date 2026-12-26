// Pure phase-guard logic. No OpenCode imports; unit-test with node --test.
// Accident prevention + tamper evidence, not an OS security boundary.
export const PHASES = ["research","gate1_pending","building","verify","gate2_pending","approved","approved_unproven"]
const PROTECTED_EXACT = new Set(["opencode.jsonc","agents.md","pack-manifest.sha256","pack-version","install.md","proof.md","verify-report.md","scripts/exercise_control.py","scripts/exercise_verify.py","scripts/install.py"])
const PROTECTED_PREFIXES = [".opencode/",".exercise/"]
const RESEARCH_PATHS = new Set(["exercise-spec.md","research.md","plan.md","exercise.json"])
const BUILDING_PREFIXES = ["src/","detection/","instructor/","tests/","variants/","ground-truth/","data/","runtime/"]
const BUILDING_EXACT = new Set(["instructor.md","exercise.json","scripts/reset.py","reports/review.json"])
const GATE_CONTROL = new Set(["gate1-approve","gate1-reject","gate2-approve","gate2-approve-unproven"])
const USER_ONLY_CONTROL = new Set(["reopen","reset-exercise"])
const AGENT_CONTROL = new Set(["status","doctor","init","research-complete","run-tests","build-complete","verify","hash-tree","iterate","re-research"])
function normalize(resource, root) {
  if (typeof resource !== "string" || resource.trim() === "") return null
  let p = resource.replaceAll("\\","/").trim()
  if (root) { const r=String(root).replaceAll("\\","/").replace(/\/$/,""); if(p===r) return ""; if(p.startsWith(r+"/")) p=p.slice(r.length+1) }
  if (/^[a-z]:\//i.test(p) || p.startsWith("/")) return "__outside__/"+p
  const parts=[]
  for (const part of p.split("/")) {
    if (part===""||part===".") continue
    if (part==="..") { if(!parts.length) return "__outside__/"+p; parts.pop() }
    else { if(part.includes(":")||/[. ]$/.test(part)) return "__invalid__/"+p; parts.push(part) }
  }
  return parts.join("/")
}
function isProtected(path){const p=path.toLowerCase();return PROTECTED_EXACT.has(p)||PROTECTED_PREFIXES.some(x=>p.startsWith(x))||/(^|\/)\.env(\.|$)/.test(p)||/\.(pem|key)$/.test(p)}
function editAllowed(phase,path){const p=path.toLowerCase();if(phase==="research"||phase==="gate1_pending")return RESEARCH_PATHS.has(p);if(phase==="building")return BUILDING_EXACT.has(p)||BUILDING_PREFIXES.some(x=>p.startsWith(x));return false}
function shellVerdict(phase,command){
  const cmd=String(command||"").trim()
  if(!cmd)return{effect:"deny",message:"Empty shell command denied by exercise-guard."}
  if(/[;&|><`$\n\r]/.test(cmd)||/^[A-Za-z_][A-Za-z0-9_]*=/.test(cmd))return{effect:"deny",message:"Shell chaining, redirection, substitution and env prefixes are denied by exercise-guard. Run one allowlisted command."}
  const argv=cmd.split(/\s+/),[bin,sub]=argv
  if(bin==="pwd"&&argv.length===1)return null
  if(bin==="ls"&&argv.every(a=>!a.startsWith("-")||/^-[a-zA-Z]+$/.test(a)))return null
  if(["cat","head","tail","wc"].includes(bin))return null
  if(bin==="git"&&["status","diff","log"].includes(sub)){if(argv.some(a=>a==="-c"||a.startsWith("--output")||a.startsWith("--ext-diff")))return{effect:"deny",message:"Unsafe git option denied by exercise-guard."};return null}
  if(bin==="rg"){if(argv.some(a=>a.startsWith("--pre")))return{effect:"deny",message:"rg --pre is denied by exercise-guard."};return null}
  if((bin==="python3"||bin==="python")&&argv[1]==="scripts/exercise_verify.py")return phase==="research"||phase==="gate1_pending"?{effect:"deny",message:"Verification is not available before Gate 1."}:null
  if((bin==="python3"||bin==="python")&&argv[1]==="scripts/exercise_control.py"){
    const action=argv[2]
    if(USER_ONLY_CONTROL.has(action))return{effect:"deny",message:`Reset action '${action}' must be run by the instructor in their own terminal, not by an agent.`}
    if(GATE_CONTROL.has(action)){
      const gate1=action.startsWith("gate1-")
      const requiredPhase=gate1?"gate1_pending":"gate2_pending"
      if(phase!==requiredPhase)return{effect:"deny",message:`${gate1?"Gate 1":"Gate 2"} approval is only available in ${requiredPhase}; current phase is ${phase}.`}
      if(action==="gate2-approve-unproven"&&cmd!=="python3 scripts/exercise_control.py gate2-approve-unproven --acknowledge-unproven")return{effect:"deny",message:"Unproven Gate 2 requires the exact --acknowledge-unproven command."}
      if(["gate1-approve","gate2-approve"].includes(action)&&argv.length!==3)return{effect:"deny",message:"Gate approval command must be exact, with no extra arguments."}
      return{effect:"ask",message:`${gate1?"Gate 1":"Gate 2"} decision: click Allow once to ${action.includes("reject")?"reject":"approve"}, or Reject to stop. Do not use Allow always.`}
    }
    if(!AGENT_CONTROL.has(action))return{effect:"deny",message:`Unknown exercise_control action '${action||""}' denied.`}
    if(action==="run-tests"&&!["building","verify"].includes(phase))return{effect:"deny",message:"Tests may run only in building/verify phases."}
    if(action==="build-complete"&&phase!=="building")return{effect:"deny",message:"build-complete is legal only from building."}
    if(action==="verify"&&phase!=="verify")return{effect:"deny",message:"verify is legal only from verify phase."}
    if(action==="research-complete"&&phase!=="research")return{effect:"deny",message:"research-complete is legal only from research."}
    if(action==="iterate"&&!["building","verify","gate2_pending","approved","approved_unproven"].includes(phase))return{effect:"deny",message:"iterate is legal only after Gate 1 has put the exercise in building or a later phase."}
    if(action==="re-research"&&phase==="research")return null
    return null
  }
  return{effect:"deny",message:"Shell command is not on the exercise allowlist. Use edit/write tools for files, python3 scripts/exercise_control.py for state/tests/verify, or ask the instructor to run it in their terminal."}
}
export function decide(state,event,options={}){
  const phase=PHASES.includes(state?.phase)?state.phase:"research"
  const resources=event?.resources??[]
  if(!event?.action)return{effect:"deny",message:"Unknown permission action denied by exercise-guard."}
  if(event.action==="shell")return shellVerdict(phase,resources.join(" "))
  if(event.action==="external_directory")return{effect:"deny",message:"External directories are denied in exercise repos."}
  if(event.action!=="edit")return null
  if(!Array.isArray(resources)||resources.length===0)return{effect:"deny",message:"Edit with no resources denied by exercise-guard."}
  const paths=resources.map(r=>normalize(r,options.root))
  if(paths.some(p=>!p||p.startsWith("__outside__/")||p.startsWith("__invalid__/")))return{effect:"deny",message:"Edit path escapes the exercise repo or uses an unsafe alias."}
  if(paths.some(isProtected))return{effect:"deny",message:"Protected pack/state/evidence file. Agents may not edit guard, commands, config, verifier, state, proof, or secrets. Use scripts/exercise_control.py; instructor changes pack files outside the agent session."}
  if(paths.every(p=>editAllowed(phase,p)))return null
  return{effect:"deny",message:phase==="research"||phase==="gate1_pending"?"Gate 1 not approved: only EXERCISE-SPEC.md, RESEARCH.md, PLAN.md and exercise.json may be edited.":phase==="building"?"Path is outside the building-phase editable roots. Research/plan/spec changes require reopening Gate 1.":`Exercise is in ${phase}: edits are frozen. For a follow-up prompt, run exercise_control.py iterate (no new research) or re-research (load-bearing change) before editing.`}
}

import { test } from "node:test"
import assert from "node:assert/strict"
import { decide } from "./guard.js"
const edit=(phase,...resources)=>decide({phase},{action:"edit",resources})
const shell=(phase,cmd)=>decide({phase},{action:"shell",resources:[cmd]})
test("research exact paths only",()=>{
 assert.equal(edit("research","src/x.py").effect,"deny")
 assert.equal(edit("research","RESEARCH.md"),null)
 assert.equal(edit("research","src/RESEARCH.md").effect,"deny")
 assert.equal(edit("research","./PLAN.md"),null)
 assert.equal(edit("research").effect,"deny")
})
test("protected files denied every phase",()=>{
 for(const phase of ["research","building","verify","approved"])
  for(const p of [".exercise/state.json",".opencode/plugins/exercise-guard/guard.js","scripts/exercise_verify.py","opencode.jsonc","PROOF.md",".env"])
   assert.equal(edit(phase,p).effect,"deny",`${phase} ${p}`)
})
test("building roots and freeze",()=>{
 assert.equal(edit("building","src/detect.py"),null)
 assert.equal(edit("building","tests/test_x.py"),null)
 assert.equal(edit("building","RESEARCH.md").effect,"deny")
 assert.equal(edit("verify","src/detect.py").effect,"deny")
 assert.equal(edit("approved_unproven","src/detect.py").effect,"deny")
})
test("path escapes and mixed edits denied",()=>{
 assert.equal(edit("building","../x.py").effect,"deny")
 assert.equal(edit("building","/tmp/x.py").effect,"deny")
 assert.equal(edit("research",".exercise/state.json","src/x.py").effect,"deny")
 assert.equal(decide({phase:"building"},{action:"edit",resources:["/repo/src/x.py"]},{root:"/repo"}),null)
})
test("shell allowlist blocks writes/chaining/gates",()=>{
 assert.equal(shell("research","python3 -c open").effect,"deny")
 assert.equal(shell("building","pytest -q; echo x").effect,"deny")
 assert.equal(shell("building","python3 -m pytest -q").effect,"deny")
 assert.equal(shell("building","python3 scripts/exercise_control.py run-tests"),null)
 assert.equal(shell("building","python3 scripts/exercise_control.py gate1-approve").effect,"deny")
 assert.equal(shell("verify","python3 scripts/exercise_control.py verify --unproven"),null)
 assert.equal(shell("research","git status"),null)
 assert.equal(shell("building","rg --pre cat x").effect,"deny")
})
test("follow-up iterate and re-research routes",()=>{
 assert.equal(shell("approved","python3 scripts/exercise_control.py iterate --reason scoring tweak"),null)
 assert.equal(shell("gate2_pending","python3 scripts/exercise_control.py iterate"),null)
 assert.equal(shell("research","python3 scripts/exercise_control.py iterate").effect,"deny")
 assert.equal(shell("gate1_pending","python3 scripts/exercise_control.py iterate").effect,"deny")
 assert.equal(shell("approved_unproven","python3 scripts/exercise_control.py re-research --reason new telemetry"),null)
 assert.equal(shell("building","python3 scripts/exercise_control.py re-research"),null)
 assert.equal(shell("approved","python3 scripts/exercise_control.py gate2-approve").effect,"deny")
})

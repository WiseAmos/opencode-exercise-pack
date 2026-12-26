import json, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CONTROL=ROOT/'scripts/exercise_control.py'
class IterationTests(unittest.TestCase):
    def run_control(self, root, *args):
        return subprocess.run([sys.executable,str(CONTROL),'--root',str(root),*args],capture_output=True,text=True)
    def make_state(self, root, phase):
        (root/'.exercise').mkdir(parents=True)
        state={'schema':2,'exercise_id':'test','exercise':'x','phase':phase,'pack':{},'hashes':{'RESEARCH.md':'abc'},
               'gate1':{'approved_at':'t','hashes':{}},'gate2':{'approved_at':'t'},'verify':{'mode':'unproven'},'history':[]}
        (root/'.exercise/state.json').write_text(json.dumps(state))
        return state
    def load(self,root): return json.loads((root/'.exercise/state.json').read_text())
    def test_iterate_from_approved_preserves_gate1_clears_verify(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); self.make_state(root,'approved_unproven')
            r=self.run_control(root,'iterate','--reason','scoring tweak')
            self.assertEqual(r.returncode,0,r.stdout+r.stderr)
            s=self.load(root); self.assertEqual(s['phase'],'building'); self.assertIsNotNone(s['gate1'])
            self.assertIsNone(s['gate2']); self.assertIsNone(s['verify'])
    def test_iterate_blocked_before_gate1(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); self.make_state(root,'gate1_pending')
            r=self.run_control(root,'iterate')
            self.assertNotEqual(r.returncode,0)
    def test_re_research_clears_gates(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); self.make_state(root,'approved')
            r=self.run_control(root,'re-research','--reason','new telemetry source')
            self.assertEqual(r.returncode,0,r.stdout+r.stderr)
            s=self.load(root); self.assertEqual(s['phase'],'research'); self.assertIsNone(s['gate1'])
            self.assertIsNone(s['gate2']); self.assertIsNone(s['verify']); self.assertEqual(s['hashes'],{})
if __name__=='__main__': unittest.main()

import sys, tempfile, unittest
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from learncore.ai_roadmap import Roadmap, PHASES, TOPICS, QUESTIONS, sm2_next

class T(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory(); self.r=Roadmap(Path(self.d.name)/"r.json")
    def tearDown(self): self.d.cleanup()
    def test_curriculum_shape(self):
        self.assertEqual(len(PHASES),8); self.assertGreaterEqual(len(TOPICS),20)
        self.assertTrue(all(t["artifact"] and t["build"] for t in TOPICS.values()))
    def test_checkin_schedules_review(self):
        r=self.r.checkin("chunk",today=date(2026,12,23))
        self.assertEqual(r["review_due"],"2026-12-24")
    def test_checkin_unknown(self):
        with self.assertRaises(ValueError): self.r.checkin("nope")
    def test_answer_choice(self):
        self.assertTrue(self.r.answer("q1","B")["ok"]); self.assertFalse(self.r.answer("q1","A")["ok"])
    def test_answer_fill(self):
        self.assertTrue(self.r.answer("q3","FN")["ok"]); self.assertTrue(self.r.answer("q3","fn")["ok"])
    def test_quiz_no_answer_leak(self):
        for q in self.r.quiz(): self.assertNotIn("answer",q)
        self.assertTrue(self.r.quiz("chunk"))
    def test_sm2_growth_and_reset(self):
        e,i,reps=sm2_next(2.5,1,0,5); self.assertEqual(i,1)
        e,i,reps=sm2_next(e,i,reps,5); self.assertEqual(i,6)
        e2,i2,reps2=sm2_next(e,i,reps,1); self.assertEqual((i2,reps2),(1,0))
    def test_review_flow(self):
        self.r.checkin("embed",today=date(2026,12,23))
        r=self.r.review("embed",5,today=date(2026,12,24)); self.assertEqual(r["due"],"2026-12-25")
    def test_due_reviews(self):
        self.r.checkin("chunk",today=date(2026,12,20))
        self.assertEqual(len(self.r.due_reviews(today=date(2026,12,23))),1)
        self.assertEqual(len(self.r.due_reviews(today=date(2026,12,20))),0)
    def test_report(self):
        self.r.checkin("py-env"); self.r.answer("q1","A")
        rep=self.r.report(); self.assertEqual(rep["done"],1); self.assertGreater(rep["percent"],0)
        self.assertEqual(rep["next_topic"]["id"],"git"); self.assertTrue(rep["weak_topics"])
    def test_persistence(self):
        self.r.checkin("git")
        r2=Roadmap(Path(self.d.name)/"r.json"); self.assertIn("git",r2.state["done"])
    def test_uncheck(self):
        self.r.checkin("git"); self.r.uncheck("git")
        self.assertNotIn("git",self.r.state["done"]); self.assertNotIn("git",self.r.state["reviews"])
    def test_questions_cover_topics(self):
        self.assertTrue(all(q[1] in TOPICS for q in QUESTIONS)); self.assertGreaterEqual(len(QUESTIONS),15)
if __name__=="__main__": unittest.main()

import datetime
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from learncore.core import (COURSES, LearnStore, get_course, judge_choice,
                            judge_code, run_code)


class TestCourses(unittest.TestCase):
    def test_three_courses_multi_lesson(self):
        self.assertEqual([c["id"] for c in COURSES], ["python", "web", "data"])
        for c in COURSES:
            self.assertGreaterEqual(len(c["lessons"]), 5)
            for lesson in c["lessons"]:
                self.assertTrue(lesson["lecture"])
                self.assertGreaterEqual(len(lesson["exercises"]), 2)
                for ex in lesson["exercises"]:
                    self.assertIn(ex["type"], ("choice", "code"))
                    if ex["type"] == "choice":
                        self.assertTrue(0 <= ex["answer"] < len(ex["options"]))

    def test_all_code_answers_reachable(self):
        # 每道代码题的期望输出非空（自写题自检）
        for c in COURSES:
            for lesson in c["lessons"]:
                for ex in lesson["exercises"]:
                    if ex["type"] == "code":
                        self.assertTrue(ex["expected_output"].strip())


class TestJudge(unittest.TestCase):
    def setUp(self):
        self.choice = get_course("python")["lessons"][0]["exercises"][0]
        self.code = get_course("python")["lessons"][0]["exercises"][1]

    def test_choice_right_wrong_letter(self):
        self.assertTrue(judge_choice(self.choice, "B")["ok"])
        self.assertTrue(judge_choice(self.choice, 1)["ok"])
        r = judge_choice(self.choice, "A")
        self.assertFalse(r["ok"]); self.assertEqual(r["verdict"], "wrong")

    def test_code_right_wrong(self):
        self.assertTrue(judge_code(self.code, 'pet = "小狗"\nprint(pet)')["ok"])
        r = judge_code(self.code, 'print("小猫")')
        self.assertFalse(r["ok"]); self.assertEqual(r["verdict"], "wrong")

    def test_code_timeout_killed(self):
        r = judge_code(self.code, "while True:\n    pass", timeout=1.0)
        self.assertFalse(r["ok"]); self.assertEqual(r["verdict"], "timeout")

    def test_code_error(self):
        r = judge_code(self.code, "print(undefined_name)")
        self.assertFalse(r["ok"]); self.assertEqual(r["verdict"], "error")

    def test_code_write_file_blocked(self):
        verdict, out, err = run_code("open('evil.txt', 'w')", timeout=2)
        self.assertIn(verdict, ("blocked", "error"))
        verdict2, _, _ = run_code("import os\nos.system('echo hi')", timeout=2)
        self.assertIn(verdict2, ("blocked", "error"))
        verdict3, out3, _ = run_code("import math\nprint(math.floor(2.7))", timeout=2)
        self.assertEqual(verdict3, "ran"); self.assertEqual(out3.strip(), "2")


class TestProgress(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.store = LearnStore(home=self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def test_unlock_sequential_and_skip(self):
        s = self.store
        self.assertTrue(s.is_unlocked("python", "py1"))
        self.assertFalse(s.is_unlocked("python", "py2"))
        r = s.submit("python", "py2", 0, answer="B")
        self.assertEqual(r["verdict"], "locked")
        s.skip_lesson("python", "py1")
        self.assertTrue(s.is_unlocked("python", "py2"))
        # 跳过不算完成
        self.assertEqual(s.course_progress("python")["done"], 0)

    def test_complete_lesson_unlocks_next_and_wrong_book(self):
        s = self.store
        s.submit("python", "py1", 0, answer="A")  # 错
        self.assertEqual(len(s.wrong_book()), 1)
        self.assertEqual(s.wrong_book()[0]["count"], 1)
        s.submit("python", "py1", 0, answer="A")  # 再错，计数+1 不重复建条
        self.assertEqual(len(s.wrong_book()), 1)
        self.assertEqual(s.wrong_book()[0]["count"], 2)
        s.submit("python", "py1", 0, answer="B")  # 改对，错题解决
        self.assertEqual(len(s.wrong_book()), 0)
        self.assertEqual(len(s.wrong_book(include_resolved=True)), 1)
        r = s.submit("python", "py1", 1, code='pet = "小狗"\nprint(pet)')
        self.assertTrue(r.get("lesson_completed"))
        self.assertTrue(s.is_unlocked("python", "py2"))
        self.assertEqual(s.course_progress("python")["done"], 1)

    def test_progress_persist_and_streak(self):
        s = self.store
        d = datetime.date(2026, 12, 20)
        s.submit("python", "py1", 0, answer="B", today=d)
        s.submit("python", "py1", 1, code='print("小狗")', today=d + datetime.timedelta(days=1))
        # 重新加载
        s2 = LearnStore(home=self.td.name)
        self.assertEqual(s2.course_progress("python")["done"], 1)
        self.assertEqual(s2.streak(today=d + datetime.timedelta(days=1)), 2)
        self.assertEqual(s2.streak(today=d + datetime.timedelta(days=2)), 2)  # 今天没学不断
        self.assertEqual(s2.streak(today=d + datetime.timedelta(days=5)), 0)
        data = json.loads((Path(self.td.name) / "progress.json").read_text(encoding="utf-8"))
        self.assertIn("py1", data["completed"]["python"])

    def _finish_course(self, course_id):
        course = get_course(course_id)
        for lesson in course["lessons"]:
            for i, ex in enumerate(lesson["exercises"]):
                if ex["type"] == "choice":
                    r = self.store.submit(course_id, lesson["id"], i, answer=ex["answer"])
                else:
                    r = self.store.submit(course_id, lesson["id"], i,
                                          code=f"print({ex['expected_output']!r})")
                self.assertTrue(r["ok"], f"{lesson['id']} 练习{i}: {r}")

    def test_certificate_requires_finish_and_exports(self):
        s = self.store
        with self.assertRaises(ValueError):
            s.make_certificate("data")
        self._finish_course("data")
        self.assertEqual(s.course_progress("data")["percent"], 100)
        record = s.make_certificate("data", name="小明<测试>")
        self.assertEqual(record["course_title"], "数据思维")
        out = Path(self.td.name) / "cert.html"
        _, path = s.export_certificate("data", out, name="小明<测试>")
        html_text = path.read_text(encoding="utf-8")
        self.assertIn("数据思维", html_text)
        self.assertIn("&lt;测试&gt;", html_text)  # 转义
        self.assertIn("无任何权威机构认证", html_text)
        txt = Path(self.td.name) / "cert.txt"
        s.export_certificate("data", txt, name="小明")
        self.assertIn("结业证书", txt.read_text(encoding="utf-8"))
        # 证书记录持久化
        s2 = LearnStore(home=self.td.name)
        self.assertGreaterEqual(len(s2.data["certificates"]), 1)

    def test_bad_course(self):
        with self.assertRaises(ValueError):
            self.store.course_progress("nope")


if __name__ == "__main__":
    unittest.main()

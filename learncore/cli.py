"""CLI：courses / study / progress / demo（另加 wrong / cert）。无参数开 GUI。"""
import argparse
import json
import sys
import tempfile

from .core import COURSES, LearnStore, get_course, get_lesson, SANDBOX_NOTE, CERT_NOTE


def _show_lesson(store, course_id, lesson_id):
    idx, lesson = get_lesson(course_id, lesson_id)
    course = get_course(course_id)
    locked = not store.is_unlocked(course_id, lesson_id)
    print(f"《{course['title']}》第 {idx + 1}/{len(course['lessons'])} 关：{lesson['title']}"
          + ("（未解锁）" if locked else ""))
    print(lesson["lecture"])
    for i, ex in enumerate(lesson["exercises"]):
        print(f"\n练习 {i + 1}（{ex['type']}）：{ex['question']}")
        if ex["type"] == "choice":
            for j, opt in enumerate(ex["options"]):
                print(f"  {chr(65 + j)}. {opt}")
        else:
            print(f"  起始代码：\n{ex['starter']}")
    if locked:
        print("\n提示：先完成上一关，或 study 时加 --skip 跳过上一关解锁。")
    return lesson


def main(argv=None):
    p = argparse.ArgumentParser(prog="puppy-learn", description="小狗学习平台（无广告/无会员，本地学习）")
    sub = p.add_subparsers(dest="cmd")
    c = sub.add_parser("courses", help="列出课程与进度"); c.add_argument("--json", action="store_true")
    s = sub.add_parser("study", help="学一关 / 答题")
    s.add_argument("course"); s.add_argument("lesson", nargs="?")
    s.add_argument("--exercise", type=int, default=0, help="练习序号，从 0 开始")
    s.add_argument("--choice", help="选择题答案：A/B/C/D 或下标")
    s.add_argument("--code", help="代码题答案（代码字符串）")
    s.add_argument("--code-file", help="代码题答案文件")
    s.add_argument("--skip", action="store_true", help="跳过这一关（解锁下一关，不算完成）")
    s.add_argument("--hint", action="store_true", help="看提示")
    pr = sub.add_parser("progress", help="进度/连续天数"); pr.add_argument("--json", action="store_true")
    sub.add_parser("demo", help="临时数据自检演示（不碰你的真实进度）")
    w = sub.add_parser("wrong", help="错题本"); w.add_argument("--all", action="store_true")
    ct = sub.add_parser("cert", help="生成/导出证书（需整门完成）")
    ct.add_argument("course"); ct.add_argument("--name", default="学习者")
    ct.add_argument("--out", help="导出路径 .txt/.html")
    args = p.parse_args(argv)

    if args.cmd is None:
        from .gui import run_gui
        run_gui()
        return 0

    if args.cmd == "demo":
        return demo()

    store = LearnStore()
    try:
        if args.cmd == "courses":
            rows = [{**store.course_progress(c["id"]), "desc": c["desc"], "level": c["level"],
                     "lessons": [{"id": l["id"], "title": l["title"],
                                  "unlocked": store.is_unlocked(c["id"], l["id"])}
                                 for l in c["lessons"]]} for c in COURSES]
            if args.json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                for r in rows:
                    print(f"{r['course']:<8} 《{r['title']}》 {r['done']}/{r['total']} 关 ({r['percent']}%) — {r['desc']}")
                    for l in r["lessons"]:
                        print(f"    {l['id']:<8} {l['title']}{'  [未解锁]' if not l['unlocked'] else ''}")
            return 0
        if args.cmd == "study":
            course = get_course(args.course)
            lesson_id = args.lesson or next(
                (l["id"] for l in course["lessons"]
                 if l["id"] not in store.data["completed"].get(args.course, [])
                 and store.is_unlocked(args.course, l["id"])),
                course["lessons"][0]["id"])
            if args.skip:
                print(store.skip_lesson(args.course, lesson_id)); return 0
            lesson = _show_lesson(store, args.course, lesson_id)
            ex = lesson["exercises"][args.exercise]
            if args.hint:
                print(f"\n提示：{ex['hint']}"); return 0
            code = args.code
            if args.code_file:
                code = open(args.code_file, encoding="utf-8").read()
            if args.choice is None and code is None:
                if sys.stdin.isatty():
                    return _interactive(store, args.course, lesson_id)
                print("\n答题：选择题加 --choice A，代码题加 --code '...' 或 --code-file 文件")
                return 0
            r = store.submit(args.course, lesson_id, args.exercise,
                             answer=args.choice, code=code)
            print("\n" + r["message"])
            if r.get("lesson_completed"):
                print("本关完成，下一关已解锁！")
            if r.get("course_completed"):
                print(f"整门完成！可用 cert {args.course} 生成证书。{CERT_NOTE}")
            return 0 if r["ok"] else 1
        if args.cmd == "progress":
            prog = store.progress()
            if args.json:
                print(json.dumps(prog, ensure_ascii=False, indent=2))
            else:
                for c in prog["courses"]:
                    print(f"《{c['title']}》 {c['done']}/{c['total']} 关 ({c['percent']}%)")
                print(f"总进度 {prog['done']}/{prog['total']} ({prog['percent']}%) · "
                      f"连续学习 {prog['streak_days']} 天 · 累计答题 {prog['attempts']} 次 · "
                      f"未解决错题 {prog['wrong_open']} 道 · 证书 {len(prog['certificates'])} 张")
            return 0
        if args.cmd == "wrong":
            rows = store.wrong_book(include_resolved=args.all)
            if not rows:
                print("错题本是空的，继续保持！")
            for w_ in rows:
                print(f"[{'已解决' if w_['resolved'] else '未解决'}] {w_['key']} 练习{w_['exercise'] + 1} "
                      f"错 {w_['count']} 次：{w_['question']}\n  解析：{w_['explain']}")
            return 0
        if args.cmd == "cert":
            if args.out:
                record, out = store.export_certificate(args.course, args.out, name=args.name)
                print(f"证书已导出：{out}（编号 {record['id']}）")
            else:
                record = store.make_certificate(args.course, name=args.name)
                print(store.certificate_text(record))
            print(CERT_NOTE)
            return 0
    except ValueError as e:
        print(f"错误：{e}", file=sys.stderr)
        return 2
    return 0


def _interactive(store, course_id, lesson_id):
    _, lesson = get_lesson(course_id, lesson_id)
    for i, ex in enumerate(lesson["exercises"]):
        print(f"\n练习 {i + 1}：{ex['question']}")
        if ex["type"] == "choice":
            for j, opt in enumerate(ex["options"]):
                print(f"  {chr(65 + j)}. {opt}")
            ans = input("输入选项字母（回车跳过）：").strip()
            if not ans:
                continue
            r = store.submit(course_id, lesson_id, i, answer=ans)
        else:
            print(ex["starter"])
            print("输入代码，单独一行 END 结束：")
            lines = []
            while True:
                line = input()
                if line.strip() == "END":
                    break
                lines.append(line)
            r = store.submit(course_id, lesson_id, i, code="\n".join(lines))
        print(r["message"])
    return 0


def demo():
    print("小狗学习平台 demo（临时目录，不碰真实进度）")
    print(SANDBOX_NOTE)
    with tempfile.TemporaryDirectory() as td:
        store = LearnStore(home=td)
        print("课程：", "、".join(f"《{c['title']}》{len(c['lessons'])}关" for c in COURSES))
        r = store.submit("python", "py1", 0, answer="A")
        print("故意答错选择题：", r["message"][:40], "… 错题本", len(store.wrong_book()), "道")
        r = store.submit("python", "py1", 0, answer="B")
        print("改对选择题：", r["message"], "错题本未解决", len(store.wrong_book()), "道")
        r = store.submit("python", "py1", 1, code='pet = "小狗"\nprint(pet)')
        print("代码题：", r["message"], "本关完成" if r.get("lesson_completed") else "")
        r = store.submit("python", "py3", 0, answer="B")
        print("跳关答题被拦：", r["message"])
        print("跳过 py2：", store.skip_lesson("python", "py2"))
        print("进度：", json.dumps(store.progress(), ensure_ascii=False))
    return 0

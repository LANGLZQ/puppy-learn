"""小狗学习平台核心：自写课程、判题、进度、错题本、证书。

课程内容全部为本项目自写（讲解、题目、期望输出），未复制任何
freeCodeCamp/Khan Academy/Codecademy/Exercism/LeetCode 的题库或文案；
只借鉴其公开的学习模式（小步关卡、即时反馈、掌握度/连续天数等）。
纯标准库，无广告、无会员、无账号，数据全在本机 JSON。
"""
import datetime
import hashlib
import html
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

__version__ = "1.0.0"

SANDBOX_NOTE = (
    "代码判题在受限子进程中运行：超时会被杀掉，内置 open/eval/exec 等被移除，"
    "只允许导入 math/statistics/collections/itertools/string/random/datetime，"
    "并用审计钩子拦截写文件、起子进程、联网等操作，工作目录是临时目录。"
    "但这不是强隔离沙箱（没有容器/虚拟机/系统级权限隔离），"
    "恶意代码理论上仍可能绕过；请只运行你自己写的练习代码，不要粘贴来路不明的代码。"
)
CERT_NOTE = "本地证书仅为本机学习记录，无任何权威机构认证效力，不能当作学历/职业资格证明。"


def _choice(q, options, answer, explain, hint=""):
    return {"type": "choice", "question": q, "options": options,
            "answer": answer, "explain": explain, "hint": hint or explain}


def _code(q, starter, expected, explain, hint=""):
    return {"type": "code", "question": q, "starter": starter,
            "expected_output": expected, "explain": explain, "hint": hint or explain}


def _lesson(lid, title, lecture, exercises):
    return {"id": lid, "title": title, "lecture": lecture, "exercises": exercises}


COURSES = [
    {
        "id": "python", "title": "Python 入门", "level": "零基础",
        "desc": "从打印一句话开始，学变量、条件、循环、列表和函数，每关动手写代码。",
        "lessons": [
            _lesson("py1", "打印与变量",
                    "print(...) 把内容显示出来，文字要用引号包住。变量像贴了标签的盒子："
                    "name = \"小狗\" 之后，print(name) 显示盒子里的内容。等号是赋值，不是数学里的相等。",
                    [_choice("下面哪行能正确显示文字 你好？",
                             ["print 你好", "print(\"你好\")", "echo(\"你好\")", "print[\"你好\"]"], 1,
                             "print 是函数，文字要用引号包住并放进括号。"),
                     _code("写代码：先把变量 pet 设为 \"小狗\"，再打印 pet。",
                           "pet = \"\"\n# 在下面打印 pet\n", "小狗",
                           "pet = \"小狗\" 后 print(pet)。", "赋值用等号，打印变量不用引号。")]),
            _lesson("py2", "数字与运算",
                    "+ - * / 是四则运算，// 是整除（只留整数部分），% 是取余数。"
                    "例如 7 // 2 得 3，7 % 2 得 1。括号先算，和数学一样。",
                    [_choice("17 % 5 的结果是？", ["3", "2", "3.4", "85"], 1,
                             "17 除以 5 商 3 余 2，% 取余数。"),
                     _code("写代码：打印 6 乘以 7 再加上 1 的结果。",
                           "# print(...)\n", "43", "print(6 * 7 + 1)。先乘后加。")]),
            _lesson("py3", "条件判断 if",
                    "if 条件: 后面缩进的代码只在条件成立时运行；else 是否则。"
                    "比较用 ==（两个等号），>= 是大于等于。缩进通常 4 个空格，必须整齐。",
                    [_choice("x = 10 时，if x > 5: 里的代码会怎样？",
                             ["不运行", "运行", "报错", "运行两次"], 1,
                             "10 > 5 成立，所以运行。"),
                     _code("score = 85。若 score >= 60 打印 及格，否则打印 不及格。",
                           "score = 85\n# 写 if / else\n", "及格",
                           "if score >= 60: print(\"及格\") else: print(\"不及格\")。注意缩进。")]),
            _lesson("py4", "循环 for",
                    "for i in range(3): 会让 i 依次取 0、1、2，循环体运行 3 次。"
                    "range(1, 4) 是 1、2、3（不含 4）。循环适合重复做同样的事。",
                    [_choice("range(2, 5) 依次产生哪些数？",
                             ["2,3,4,5", "2,3,4", "0,1,2", "3,4,5"], 1,
                             "range 起点包含、终点不包含。"),
                     _code("用 for 循环依次打印 1、2、3（每行一个）。",
                           "# for i in range(...):\n", "1\n2\n3",
                           "for i in range(1, 4): print(i)。")]),
            _lesson("py5", "列表",
                    "列表用方括号装多个值：fruits = [\"苹果\", \"香蕉\"]。下标从 0 开始，"
                    "fruits[0] 是第一个。len(列表) 是元素个数，append 往末尾加一个。",
                    [_choice("nums = [10, 20, 30]，nums[1] 是？", ["10", "20", "30", "报错"], 1,
                             "下标从 0 开始，nums[1] 是第二个元素 20。"),
                     _code("nums = [3, 5, 8]，打印这三个数的和（可用 sum 或逐个相加）。",
                           "nums = [3, 5, 8]\n# 打印和\n", "16", "print(sum(nums)) 或 print(nums[0]+nums[1]+nums[2])。")]),
            _lesson("py6", "函数",
                    "def 名字(参数): 定义函数，return 把结果交回去。"
                    "函数把一段逻辑打包，之后用 名字(值) 反复调用，不用复制粘贴。",
                    [_choice("函数里 return 的作用是？",
                             ["打印结果", "把结果交回调用处", "结束程序", "定义变量"], 1,
                             "return 交回结果；print 只是显示。"),
                     _code("定义函数 double(n) 返回 n 的两倍，然后打印 double(21)。",
                           "def double(n):\n    pass  # 改成返回两倍\n# 打印 double(21)\n", "42",
                           "def double(n): return n * 2，再 print(double(21))。")]),
        ],
    },
    {
        "id": "web", "title": "网页基础", "level": "零基础",
        "desc": "认识 HTML 标签、链接图片、CSS 颜色与布局、表单语义，理解网页由什么组成。",
        "lessons": [
            _lesson("web1", "HTML 是什么",
                    "HTML 用标签描述网页结构，标签成对出现：<p>一段话</p>，前面是开始标签、"
                    "后面带斜杠是结束标签。浏览器读标签，把内容排版显示。",
                    [_choice("哪一个是正确的段落写法？",
                             ["<p>你好<p>", "<p>你好</p>", "p>你好</p", "[p]你好[/p]"], 1,
                             "开始标签 <p>，结束标签 </p>。"),
                     _code("用 Python 打印一行 HTML：一级标题，内容是 我的主页。",
                           "# print(\"<h1>...</h1>\")\n", "<h1>我的主页</h1>",
                           "print(\"<h1>我的主页</h1>\")。")]),
            _lesson("web2", "标题与列表",
                    "h1 到 h6 是六级标题，数字越小字越大，一页通常只有一个 h1。"
                    "ul 是无序列表，里面每项用 li 包住；ol 是有序（带序号）列表。",
                    [_choice("做一个带序号的步骤列表，应该用？",
                             ["ul + li", "ol + li", "h1 + p", "div + span"], 1,
                             "ol 是有序列表，li 是每一项。"),
                     _code("用 Python 分两行打印：第一行 <ul>，第二行 <li>苹果</li>。",
                           "# 两行 print\n", "<ul>\n<li>苹果</li>",
                           "print(\"<ul>\") 然后 print(\"<li>苹果</li>\")。")]),
            _lesson("web3", "链接与图片",
                    "链接用 a 标签，href 属性写地址：<a href=\"https://example.com\">点我</a>。"
                    "图片用 img，src 写图片地址，alt 写替代文字（图片加载失败/读屏时用）。",
                    [_choice("给链接指定要跳转的地址，用哪个属性？",
                             ["src", "alt", "href", "class"], 2,
                             "a 标签用 href；src 是 img 的。"),
                     _code("用 Python 打印一个链接标签：地址 https://example.com，文字 示例。",
                           "# print(...)\n", "<a href=\"https://example.com\">示例</a>",
                           "注意引号嵌套：外层单引号、内层双引号。")]),
            _lesson("web4", "CSS 颜色与字号",
                    "CSS 管样式：选择器 { 属性: 值; }。p { color: red; font-size: 16px; } "
                    "让所有段落变红、字号 16 像素。结构（HTML）和样式（CSS）分开，改样式不用动内容。",
                    [_choice("p { color: blue; } 里 color 是？",
                             ["选择器", "属性", "标签", "值"], 1,
                             "p 是选择器，color 是属性，blue 是值。"),
                     _code("用 Python 打印一行 CSS：让 h1 的颜色为 green（格式 h1 { color: green; }）。",
                           "# print(...)\n", "h1 { color: green; }",
                           "照格式原样打印即可。")]),
            _lesson("web5", "盒子与布局",
                    "每个元素都是一个盒子：内容 + padding（内边距）+ border（边框）+ margin（外边距）。"
                    "flex 布局用 display: flex 让子元素横排并可对齐，是现代网页排版主力。",
                    [_choice("padding 指的是？",
                             ["盒子外的空白", "内容与边框之间的空白", "边框粗细", "文字大小"], 1,
                             "padding 在边框内侧，margin 在外侧。"),
                     _choice("想让一排卡片横向排列，容器常用哪种 display？",
                             ["block", "flex", "none", "inline"], 1,
                             "display: flex 让子元素横排。")]),
            _lesson("web6", "表单与语义",
                    "表单 form 收集输入：input 是输入框，button 是按钮，label 说明这个框填什么。"
                    "语义标签 header/nav/main/footer 让结构对人和读屏软件都清楚，比全用 div 好。",
                    [_choice("页面主要内容区域最合适的语义标签是？",
                             ["div", "main", "span", "br"], 1,
                             "main 表示主要内容。"),
                     _code("用 Python 打印一个按钮标签，文字是 提交。",
                           "# print(...)\n", "<button>提交</button>",
                           "print(\"<button>提交</button>\")。")]),
        ],
    },
    {
        "id": "data", "title": "数据思维", "level": "零基础",
        "desc": "平均与中位数、百分比、读图表、相关不等于因果、抽样偏差——看懂数字背后的故事。",
        "lessons": [
            _lesson("data1", "平均数",
                    "平均数 = 总和 ÷ 个数。它把一组数压成一个代表值，但会被极端值拉偏："
                    "班里多一个亿万富翁，平均收入立刻失真。看平均时要问：分布长什么样？",
                    [_choice("2、4、9 三个数的平均数是？", ["4", "5", "15", "4.5"], 1,
                             "(2+4+9) ÷ 3 = 5。"),
                     _code("scores = [80, 90, 100]，打印平均分（结果应为 90.0 或 90 均可？本关要求打印整数 90）。",
                           "scores = [80, 90, 100]\n# 打印平均分整数\n", "90",
                           "print(sum(scores) // len(scores))。")]),
            _lesson("data2", "中位数",
                    "中位数是排好序后正中间的数，一半比它大、一半比它小。"
                    "它不受极端值影响，所以谈收入、房价时中位数往往比平均数更诚实。",
                    [_choice("1、3、100 的中位数是？", ["34.7", "3", "100", "1"], 1,
                             "排序后中间是 3；平均数约 34.7 被 100 拉高。"),
                     _code("nums = [5, 1, 9]，排序后打印中位数（中间那个）。",
                           "nums = [5, 1, 9]\n# 排序后取中间\n", "5",
                           "nums.sort() 后 print(nums[1])。")]),
            _lesson("data3", "百分比与基数",
                    "百分比必须带基数才有意义：增长 50% 是从 2 到 3，还是从 200 万到 300 万？"
                    "还要分清百分点和百分比：利率从 2% 到 3% 是涨了 1 个百分点、相对涨了 50%。",
                    [_choice("价格从 80 元涨到 100 元，涨了百分之几？",
                             ["20%", "25%", "80%", "125%"], 1,
                             "(100-80) ÷ 80 = 25%，基数是原价 80。"),
                     _code("打印 200 的 15% 是多少（整数）。",
                           "# print(...)\n", "30", "print(200 * 15 // 100)。")]),
            _lesson("data4", "读图表",
                    "读图先看坐标轴：纵轴从 0 开始吗？截断的纵轴会把小差异画得像天壤之别。"
                    "再看单位、时间范围、样本是谁。柱状图比大小，折线图看趋势，饼图份额别太多块。",
                    [_choice("柱状图纵轴从 90 开始画 92 和 100，会造成什么错觉？",
                             ["没影响", "差异被夸大", "差异被缩小", "看不懂"], 1,
                             "截断纵轴夸大差异，应从 0 开始或明确标注。"),
                     _choice("看一年里每月销量的变化趋势，最适合？",
                             ["饼图", "折线图", "散点图", "词云"], 1,
                             "折线图看随时间的变化趋势。")]),
            _lesson("data5", "相关不等于因果",
                    "冰淇淋销量和溺水人数一起涨，不是因为吃冰淇淋导致溺水，而是夏天这个共同原因。"
                    "看到两个事一起变，先问：有没有第三个因素？谁影响谁？还是纯巧合？",
                    [_choice("雨伞销量和感冒人数同涨，最合理的解释是？",
                             ["雨伞导致感冒", "感冒导致买伞", "下雨天冷是共同原因", "数据错了"], 2,
                             "共同原因（天气）同时影响两者。"),
                     _choice("要证明新教学法有效，最好怎么做？",
                             ["看用过的学生分数", "随机分两组对比", "问老师感觉", "看广告"], 1,
                             "随机对照能排除其他因素干扰。")]),
            _lesson("data6", "抽样偏差",
                    "只问健身房里的人『你常运动吗』，结论必然偏高——样本不代表全体。"
                    "幸存者偏差同理：只看到成功者的方法，看不到用同样方法失败的人。先问：谁没被算进来？",
                    [_choice("在机场调查『大家多久坐一次飞机』，主要问题是？",
                             ["问题太难", "样本偏向常坐飞机的人", "人太少", "没问题"], 1,
                             "机场里的人本就更常坐飞机，样本有偏。"),
                     _code("调查 40 人里 30 人说喜欢，打印喜欢的百分比整数（带 % 号，如 75%）。",
                           "# print(...)\n", "75%", "print(str(30 * 100 // 40) + \"%\")。")]),
        ],
    },
]

COURSE_MAP = {c["id"]: c for c in COURSES}


def get_course(course_id):
    if course_id not in COURSE_MAP:
        raise ValueError(f"没有这门课：{course_id}（可选：{', '.join(COURSE_MAP)}）")
    return COURSE_MAP[course_id]


def get_lesson(course_id, lesson_id):
    course = get_course(course_id)
    for i, lesson in enumerate(course["lessons"]):
        if lesson["id"] == lesson_id:
            return i, lesson
    raise ValueError(f"课程 {course_id} 没有关卡 {lesson_id}")


# ---------- 代码判题（受限子进程） ----------

_RUNNER = r'''
import sys, builtins
ALLOWED = {"math", "statistics", "collections", "itertools", "string", "random", "datetime"}
real_import = builtins.__import__
def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
    if name.split(".")[0] not in ALLOWED:
        raise ImportError(f"练习里不允许导入 {name}（只允许 {sorted(ALLOWED)}）")
    return real_import(name, globals, locals, fromlist, level)
def hook(event, args):
    if event == "open":
        path, mode = args[0], (args[1] if len(args) > 1 else None)
        if mode and any(c in str(mode) for c in "wax+"):
            raise PermissionError("练习代码不允许写文件")
    elif event in ("os.system", "subprocess.Popen", "socket.connect",
                   "socket.getaddrinfo", "os.remove", "os.rename", "os.mkdir"):
        raise PermissionError(f"练习代码不允许 {event}")
sys.addaudithook(hook)
try:
    import resource
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
except Exception:
    pass
code = open(sys.argv[1], encoding="utf-8").read()
safe = {k: getattr(builtins, k) for k in dir(builtins)
        if k not in ("open", "eval", "exec", "compile", "input", "__import__",
                     "globals", "locals", "vars", "breakpoint", "help", "exit", "quit")}
safe["__import__"] = guarded_import
g = {"__builtins__": safe, "__name__": "__main__"}
exec(compile(code, "<练习>", "exec"), g)
'''


def _normalize(text):
    return "\n".join(line.rstrip() for line in (text or "").strip().splitlines())


def run_code(code, timeout=3.0):
    """在受限子进程跑用户代码，返回 (verdict, stdout, stderr)。"""
    with tempfile.TemporaryDirectory(prefix="puppy-learn-") as td:
        runner = Path(td) / "_runner.py"
        user = Path(td) / "answer.py"
        runner.write_text(_RUNNER, encoding="utf-8")
        user.write_text(code or "", encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONUTF8": "1",
               "PYTHONDONTWRITEBYTECODE": "1", "HOME": td, "TMPDIR": td}
        try:
            p = subprocess.run([sys.executable, "-I", str(runner), str(user)],
                               cwd=td, env=env, stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            return "timeout", out[:10000], f"运行超过 {timeout} 秒，已杀掉。检查是不是死循环。"
        out, err = (p.stdout or "")[:10000], (p.stderr or "")[-2000:]
        if p.returncode != 0:
            verdict = "blocked" if ("不允许" in err or "PermissionError" in err) else "error"
            return verdict, out, err
        return "ran", out, err


def judge_choice(exercise, answer):
    """answer: 选项下标 int 或字母 A/B/C/D。"""
    if exercise["type"] != "choice":
        raise ValueError("这不是选择题")
    if isinstance(answer, str) and answer.strip().isalpha() and len(answer.strip()) == 1:
        idx = ord(answer.strip().upper()) - ord("A")
    else:
        idx = int(answer)
    ok = idx == exercise["answer"]
    return {"ok": ok, "verdict": "accepted" if ok else "wrong",
            "your_answer": idx, "correct_answer": exercise["answer"],
            "explain": exercise["explain"],
            "message": "答对了！" if ok else f"不对。正确答案是 {chr(65 + exercise['answer'])}. {exercise['options'][exercise['answer']]}。{exercise['explain']}"}


def judge_code(exercise, code, timeout=3.0):
    if exercise["type"] != "code":
        raise ValueError("这不是代码题")
    verdict, out, err = run_code(code, timeout=timeout)
    expected = exercise["expected_output"]
    if verdict == "timeout":
        return {"ok": False, "verdict": "timeout", "output": out, "expected": expected,
                "stderr": err, "explain": exercise["explain"], "message": err}
    if verdict in ("error", "blocked"):
        return {"ok": False, "verdict": verdict, "output": out, "expected": expected,
                "stderr": err, "explain": exercise["explain"],
                "message": ("被沙箱拦截：" if verdict == "blocked" else "运行出错：") + err.strip().splitlines()[-1] if err.strip() else "运行出错"}
    ok = _normalize(out) == _normalize(expected)
    return {"ok": ok, "verdict": "accepted" if ok else "wrong", "output": out,
            "expected": expected, "stderr": err, "explain": exercise["explain"],
            "message": "输出正确，通过！" if ok else f"输出不对。期望：{expected!r}，实际：{_normalize(out)!r}。{exercise['explain']}"}


# ---------- 进度 / 错题本 / 证书 ----------

def default_home():
    return Path(os.environ.get("PUPPY_LEARN_HOME", Path.home() / ".puppy-learn"))


class LearnStore:
    def __init__(self, home=None):
        self.home = Path(home) if home else default_home()
        self.home.mkdir(parents=True, exist_ok=True)
        self.path = self.home / "progress.json"
        self.data = self._load()

    def _load(self):
        base = {"completed": {}, "exercise_done": {}, "skipped": {},
                "wrong": [], "study_dates": [], "certificates": [], "attempts": 0}
        if self.path.exists():
            try:
                saved = json.loads(self.path.read_text(encoding="utf-8"))
                base.update({k: v for k, v in saved.items() if k in base})
            except (ValueError, OSError):
                pass  # 坏文件不崩溃，从零开始（原文件会被下次保存覆盖）
        return base

    def save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    # 解锁：第一关总是开；后续关需上一关完成或已跳过
    def is_unlocked(self, course_id, lesson_id):
        idx, _ = get_lesson(course_id, lesson_id)
        if idx == 0:
            return True
        prev = get_course(course_id)["lessons"][idx - 1]["id"]
        return prev in self.data["completed"].get(course_id, []) or \
            prev in self.data["skipped"].get(course_id, [])

    def skip_lesson(self, course_id, lesson_id):
        get_lesson(course_id, lesson_id)
        skipped = self.data["skipped"].setdefault(course_id, [])
        if lesson_id not in skipped:
            skipped.append(lesson_id)
        self._touch()
        self.save()
        return "已跳过这一关，下一关解锁。跳过的关卡不算完成，拿证书前要回来补完。"

    def _touch(self, today=None):
        day = (today or datetime.date.today()).isoformat()
        if day not in self.data["study_dates"]:
            self.data["study_dates"].append(day)
            self.data["study_dates"].sort()

    def streak(self, today=None):
        """连续学习天数：从今天（或昨天，若今天还没学）往前数。"""
        days = {datetime.date.fromisoformat(d) for d in self.data["study_dates"]}
        cur = today or datetime.date.today()
        if cur not in days:
            cur -= datetime.timedelta(days=1)
            if cur not in days:
                return 0
        n = 0
        while cur in days:
            n += 1
            cur -= datetime.timedelta(days=1)
        return n

    def submit(self, course_id, lesson_id, exercise_idx, answer=None, code=None,
               timeout=3.0, today=None, force=False):
        """判一题并记录进度/错题。未解锁且未 force 时拒绝并提示可跳过上一关。"""
        _, lesson = get_lesson(course_id, lesson_id)
        if not (0 <= exercise_idx < len(lesson["exercises"])):
            raise ValueError("练习题序号不对")
        if not force and not self.is_unlocked(course_id, lesson_id):
            return {"ok": False, "verdict": "locked",
                    "message": "这一关还没解锁：先完成上一关，或用跳过功能跳过上一关再来。"}
        ex = lesson["exercises"][exercise_idx]
        result = judge_choice(ex, answer) if ex["type"] == "choice" else \
            judge_code(ex, code or "", timeout=timeout)
        self.data["attempts"] += 1
        self._touch(today)
        key = f"{course_id}/{lesson_id}"
        if result["ok"]:
            done = self.data["exercise_done"].setdefault(key, [])
            if exercise_idx not in done:
                done.append(exercise_idx)
            for w in self.data["wrong"]:
                if w["key"] == key and w["exercise"] == exercise_idx:
                    w["resolved"] = True
            if len(done) >= len(lesson["exercises"]):
                comp = self.data["completed"].setdefault(course_id, [])
                if lesson_id not in comp:
                    comp.append(lesson_id)
                result["lesson_completed"] = True
                result["course_completed"] = self.course_progress(course_id)["percent"] == 100
        else:
            your = str(answer) if ex["type"] == "choice" else (code or "")[:500]
            entry = next((w for w in self.data["wrong"]
                          if w["key"] == key and w["exercise"] == exercise_idx), None)
            if entry is None:
                entry = {"key": key, "course": course_id, "lesson": lesson_id,
                         "lesson_title": lesson["title"], "exercise": exercise_idx,
                         "question": ex["question"], "count": 0, "resolved": False}
                self.data["wrong"].append(entry)
            entry.update({"count": entry["count"] + 1, "resolved": False,
                          "your_answer": your, "explain": ex["explain"],
                          "last_wrong": (today or datetime.date.today()).isoformat()})
        self.save()
        return result

    def course_progress(self, course_id):
        course = get_course(course_id)
        total = len(course["lessons"])
        done = len([l for l in course["lessons"]
                    if l["id"] in self.data["completed"].get(course_id, [])])
        return {"course": course_id, "title": course["title"], "done": done,
                "total": total, "percent": round(done * 100 / total) if total else 0}

    def progress(self, today=None):
        courses = [self.course_progress(c["id"]) for c in COURSES]
        total = sum(c["total"] for c in courses)
        done = sum(c["done"] for c in courses)
        return {"courses": courses, "done": done, "total": total,
                "percent": round(done * 100 / total) if total else 0,
                "streak_days": self.streak(today), "attempts": self.data["attempts"],
                "wrong_open": len([w for w in self.data["wrong"] if not w["resolved"]]),
                "certificates": self.data["certificates"]}

    def wrong_book(self, include_resolved=False):
        return [w for w in self.data["wrong"] if include_resolved or not w["resolved"]]

    def make_certificate(self, course_id, name="学习者", today=None):
        course = get_course(course_id)
        prog = self.course_progress(course_id)
        if prog["percent"] != 100:
            raise ValueError(f"《{course['title']}》还没学完（{prog['done']}/{prog['total']} 关），"
                             "全部完成（含跳过的关卡补完）后才能生成证书。")
        day = (today or datetime.date.today()).isoformat()
        cert_id = hashlib.sha256(f"{course_id}|{name}|{day}".encode()).hexdigest()[:12].upper()
        record = {"id": cert_id, "course": course_id, "course_title": course["title"],
                  "name": name, "date": day, "lessons": prog["total"]}
        if not any(c["id"] == cert_id for c in self.data["certificates"]):
            self.data["certificates"].append(record)
            self.save()
        return record

    @staticmethod
    def certificate_text(record):
        return (f"小狗学习平台 · 结业证书（本地记录）\n"
                f"{'=' * 36}\n"
                f"兹证明 {record['name']} 已完成《{record['course_title']}》全部 {record['lessons']} 关学习。\n"
                f"完成日期：{record['date']}\n证书编号（本地）：{record['id']}\n"
                f"{CERT_NOTE}\n")

    @staticmethod
    def certificate_html(record):
        e = html.escape
        return ("<!DOCTYPE html>\n<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
                f"<title>结业证书 - {e(record['course_title'])}</title></head>"
                "<body style=\"font-family:sans-serif;text-align:center;padding:48px\">"
                "<div style=\"border:3px solid #b8860b;border-radius:12px;padding:40px;max-width:640px;margin:auto\">"
                "<h1>小狗学习平台 · 结业证书</h1>"
                f"<p>兹证明 <b>{e(record['name'])}</b> 已完成《{e(record['course_title'])}》"
                f"全部 {record['lessons']} 关学习。</p>"
                f"<p>完成日期：{e(record['date'])}<br>证书编号（本地）：{e(record['id'])}</p>"
                f"<p style=\"color:#888;font-size:13px\">{e(CERT_NOTE)}</p>"
                "</div></body></html>\n")

    def export_certificate(self, course_id, out_path, name="学习者", today=None):
        record = self.make_certificate(course_id, name=name, today=today)
        out = Path(out_path)
        content = self.certificate_html(record) if out.suffix.lower() in (".html", ".htm") \
            else self.certificate_text(record)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")
        return record, out

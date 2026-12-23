"""AI 工程学习路线（v1.1 新增，助手五C组独立模块）。

对标 AI Engineering From Scratch（20 阶段/每课 概念→手写→框架→
交付物）与 Anki 间隔复习（SM-2 思路）——只学结构与机制，课程
课题与练习题全部自写，未复制其课文/题库。
功能：8 阶段课题清单（目标/手写任务/交付物/预计小时）、进度打卡
（本地 JSON）、练习题库与判分（选择题+填空，解析）、间隔复习
（SM-2 简化：答对间隔拉长、答错重置，逾期提醒）、学习报告
（完成率/阶段进度/复习到期/薄弱课题）。
诚实标注：这是路线+自测工具，不是完整课程讲义；深度远不及原
课程数百课，课题需配合公开资料自学。
用法: python -m learncore.ai_roadmap --help
"""
from __future__ import annotations
import argparse, json, os, sys, time
from datetime import date, timedelta
from pathlib import Path

# 阶段/课题：(id, 标题, 目标, 手写任务, 交付物, 小时)
PHASES = [
 ("setup", "阶段0 工具与Python工程", [
   ("py-env", "Python环境与包管理", "会建虚拟环境、装包、写 requirements", "手写一个 CLI 小工具并打包入口", "可运行的 CLI 项目", 4),
   ("git", "Git与GitHub协作", "分支/提交/PR/冲突处理", "给自己的项目开分支改功能再合并", "有提交历史的仓库", 4),
   ("api-call", "调用大模型API", "理解请求/响应、温度、token 计费", "不用 SDK 用标准库发一次聊天请求", "调用脚本+费用估算表", 3)]),
 ("math-ml", "阶段1 数学与机器学习基础", [
   ("linear", "向量矩阵与梯度直觉", "点积/矩阵乘/梯度下降在干什么", "纯 Python 手写线性回归梯度下降", "手写回归+误差曲线数据", 6),
   ("ml-basics", "分类/回归/过拟合", "训练集验证集、偏差方差", "手写 kNN 并做交叉验证", "kNN 实验报告", 6),
   ("metrics", "评估指标", "准确率/召回/F1/混淆矩阵", "手算并用代码验证一组指标", "指标速查表", 3)]),
 ("dl", "阶段2 深度学习与Transformer", [
   ("nn", "神经网络与反向传播", "前向/损失/反向传播链式法则", "纯 Python 手写两层 MLP 训练 XOR", "手写 MLP", 8),
   ("attention", "注意力机制", "Q/K/V、缩放点积、多头", "手写单头自注意力并验证形状", "注意力实现+形状注释", 6),
   ("transformer", "Transformer全貌", "位置编码/残差/层归一化/解码生成", "拼一个迷你 GPT 前向", "迷你 GPT 前向代码", 10)]),
 ("llm-eng", "阶段3 LLM应用工程", [
   ("prompt", "提示词工程", "角色/示例/结构化输出/思维链边界", "为同一任务写三版提示词对比", "提示词对比记录", 4),
   ("structured", "结构化输出与校验", "JSON schema、解析失败重试", "写带校验与重试的抽取器", "抽取器+失败用例", 4),
   ("eval", "LLM评估", "离线评估集、人工标注、回归测试", "给自己的应用建 20 条评估集", "评估集+打分脚本", 6)]),
 ("rag", "阶段4 RAG检索增强", [
   ("chunk", "文档切块", "块大小/重叠/按结构切的取舍", "实现段落优先切块器", "切块器+对比数据", 4),
   ("embed", "向量与混合检索", "embedding/BM25/RRF 融合", "手写 BM25+TF-IDF 混合检索", "混合检索实现", 6),
   ("rag-eval", "RAG评估与引用", "召回率/MRR/引用溯源/拒答", "建评估集测 recall@k", "评估报告", 5)]),
 ("agent", "阶段5 Agent与工具", [
   ("tool-use", "工具调用", "函数签名/参数校验/错误回传", "手写工具注册表+调用循环", "工具调用循环", 6),
   ("agent-loop", "Agent循环与规划", "ReAct/计划-执行/步数上限", "实现带步数上限的 agent loop", "agent 循环+轨迹日志", 8),
   ("memory", "Agent记忆", "短期上下文/长期记忆/遗忘", "实现分类记忆+衰减召回", "记忆模块", 5),
   ("mcp", "MCP与协议", "工具协议、客户端/服务端分工", "写一个最小 MCP 风格工具服务", "工具服务示例", 6)]),
 ("prod", "阶段6 生产与部署", [
   ("serving", "推理服务与成本", "流式输出/并发/缓存/限流", "给应用加流式+缓存+限流", "服务化版本", 6),
   ("observability", "日志与可观测", "轨迹追踪/失败分类/告警", "结构化日志+失败统计", "日志规范", 4),
   ("safety", "安全与护栏", "提示注入/权限/隐私删除", "给工具加权限确认与注入测试", "安全测试清单", 5)]),
 ("capstone", "阶段7 毕业项目", [
   ("capstone-1", "端到端AI产品", "选题/范围/评估/交付", "独立完成一个可演示的 AI 应用", "可运行成品+README", 20),
   ("capstone-2", "复盘与作品集", "写清取舍/不足/数据", "写复盘并整理作品集", "复盘文档", 4)]),
]
TOPICS = {t[0]: {"id": t[0], "title": t[1], "goal": t[2], "build": t[3],
                 "artifact": t[4], "hours": t[5], "phase": pid, "phase_title": ptitle}
          for pid, ptitle, ts in PHASES for t in ts}

# 自写练习题：(id, 课题, 题型 choice/fill, 题干, 选项, 答案, 解析)
QUESTIONS = [
 ("q1", "api-call", "choice", "temperature 调高通常会让输出？", ["更确定", "更随机多样", "更短", "更便宜"], "B", "温度越高采样越随机。"),
 ("q2", "linear", "choice", "梯度下降每一步沿什么方向更新参数？", ["梯度方向", "梯度反方向", "随机方向", "参数本身方向"], "B", "沿负梯度降低损失。"),
 ("q3", "metrics", "fill", "召回率 = TP / (TP + __)", [], "FN", "漏检 FN 在分母。"),
 ("q4", "attention", "choice", "自注意力中 Q、K、V 分别来自？", ["三个不同模型", "同一输入的三种线性变换", "人工标注", "词典"], "B", "同一输入经不同权重矩阵。"),
 ("q5", "chunk", "choice", "切块加 overlap 的主要目的是？", ["减小文件", "避免关键信息被切断在边界", "加快训练", "省内存"], "B", "重叠保留跨界上下文。"),
 ("q6", "embed", "choice", "BM25 主要擅长什么？", ["语义近义匹配", "关键词精确匹配", "图像理解", "生成文本"], "B", "词面匹配强，语义弱，故常与向量混合。"),
 ("q7", "rag-eval", "fill", "recall@k 表示前 k 个结果召回了多少比例的__文档", [], "相关", "相关文档召回比例。"),
 ("q8", "tool-use", "choice", "工具调用参数校验失败时较好的做法？", ["直接崩溃", "把错误回传模型让其修正", "默默忽略", "随机填参数"], "B", "错误回传是 agent 自愈关键。"),
 ("q9", "agent-loop", "choice", "为什么 agent 循环要设步数上限？", ["省电", "防无限循环与成本失控", "让回答更长", "提高温度"], "B", "防死循环烧 token。"),
 ("q10", "memory", "choice", "长期记忆遗忘衰减的作用？", ["删光记忆", "让久远低重要记忆权重下降", "加密", "压缩图片"], "B", "衰减+复习强化。"),
 ("q11", "eval", "choice", "改提示词后最该做什么？", ["直接上线", "跑离线评估集看回归", "换模型", "加大温度"], "B", "评估集防改好一处坏一处。"),
 ("q12", "safety", "choice", "提示注入防御的基本原则？", ["相信文档内容", "把外部内容当数据不当指令", "关闭日志", "给最高权限"], "B", "外部内容是数据不是指令。"),
 ("q13", "transformer", "fill", "Transformer 用__编码给模型位置信息", [], "位置", "位置编码。"),
 ("q14", "nn", "choice", "反向传播本质是？", ["随机搜索", "链式法则求梯度", "查表", "排序"], "B", "链式法则。"),
 ("q15", "structured", "choice", "结构化输出解析失败时？", ["假装成功", "校验+重试/修复", "删除用户数据", "换语言"], "B", "校验重试保可靠性。"),
 ("q16", "serving", "fill", "流式输出能改善用户感知的__延迟", [], "首字", "首字延迟 TTFT。"),
]
QMAP = {q[0]: q for q in QUESTIONS}


def sm2_next(ease: float, interval: int, reps: int, quality: int):
    """SM-2 简化（公开算法思路自写）：quality 0-5，<3 重置。"""
    quality = max(0, min(5, int(quality)))
    if quality < 3:
        return round(max(1.3, ease - 0.2), 2), 1, 0
    reps += 1
    interval = 1 if reps == 1 else 6 if reps == 2 else max(1, round(interval * ease))
    ease = max(1.3, ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
    return round(ease, 2), interval, reps


class Roadmap:
    def __init__(self, path=None):
        self.path = Path(path or os.environ.get("PUPPY_LEARN_ROADMAP",
                        Path.home() / ".puppy-learn" / "ai_roadmap.json"))
        self.state = {"done": {}, "reviews": {}, "answers": []}
        if self.path.exists():
            try:
                d = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(d, dict):
                    self.state.update({k: d.get(k, v) for k, v in self.state.items()})
            except (ValueError, OSError):
                pass

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)

    def checkin(self, topic_id, today=None):
        if topic_id not in TOPICS:
            raise ValueError(f"未知课题 {topic_id}，可用: {', '.join(TOPICS)}")
        today = today or date.today()
        first = topic_id not in self.state["done"]
        self.state["done"][topic_id] = today.isoformat()
        if first:  # 打卡后排第一次复习（明天）
            self.state["reviews"][topic_id] = {"ease": 2.5, "interval": 1, "reps": 0,
                                               "due": (today + timedelta(days=1)).isoformat()}
        self.save()
        return {"topic": topic_id, "title": TOPICS[topic_id]["title"], "first": first,
                "review_due": self.state["reviews"][topic_id]["due"]}

    def uncheck(self, topic_id):
        self.state["done"].pop(topic_id, None); self.state["reviews"].pop(topic_id, None); self.save()
        return {"topic": topic_id, "removed": True}

    def answer(self, qid, given, today=None):
        if qid not in QMAP:
            raise ValueError(f"未知题目 {qid}")
        _, topic, kind, stem, options, ans, why = QMAP[qid]
        given = str(given).strip()
        if kind == "choice":
            ok = given.upper() == ans or (options and given == options[ord(ans) - 65])
        else:
            ok = given.lower() == ans.lower()
        self.state["answers"].append({"qid": qid, "topic": topic, "ok": ok,
                                       "at": (today or date.today()).isoformat()})
        self.save()
        return {"qid": qid, "ok": ok, "answer": ans, "explain": why, "topic": topic}

    def quiz(self, topic=None):
        qs = [q for q in QUESTIONS if topic is None or q[1] == topic]
        return [{"id": q[0], "topic": q[1], "kind": q[2], "stem": q[3], "options": q[4]} for q in qs]

    def review(self, topic_id, quality, today=None):
        if topic_id not in self.state["reviews"]:
            raise ValueError("该课题未打卡，先 checkin 再复习")
        today = today or date.today()
        r = self.state["reviews"][topic_id]
        r["ease"], r["interval"], r["reps"] = sm2_next(r["ease"], r["interval"], r["reps"], quality)
        r["due"] = (today + timedelta(days=r["interval"])).isoformat()
        self.save()
        return {"topic": topic_id, **r}

    def due_reviews(self, today=None):
        today = today or date.today()
        return [{"topic": t, "title": TOPICS[t]["title"], **r}
                for t, r in sorted(self.state["reviews"].items(), key=lambda kv: kv[1]["due"])
                if r["due"] <= today.isoformat()]

    def report(self, today=None):
        today = today or date.today()
        total, done = len(TOPICS), len(self.state["done"])
        phases = []
        for pid, ptitle, ts in PHASES:
            d = sum(1 for t in ts if t[0] in self.state["done"])
            phases.append({"phase": pid, "title": ptitle, "done": d, "total": len(ts),
                           "hours_left": sum(t[5] for t in ts if t[0] not in self.state["done"])})
        ans = self.state["answers"]
        by_topic = {}
        for a in ans:
            b = by_topic.setdefault(a["topic"], [0, 0]); b[1] += 1; b[0] += a["ok"]
        weak = sorted(({"topic": t, "title": TOPICS[t]["title"], "correct": c, "total": n,
                        "rate": round(c / n, 2)} for t, (c, n) in by_topic.items() if n >= 1),
                      key=lambda x: x["rate"])[:5]
        nxt = next((t for pid, _, ts in PHASES for t in ts if t[0] not in self.state["done"]), None)
        return {"done": done, "total": total, "percent": round(100 * done / total, 1) if total else 0,
                "phases": phases, "due_reviews": self.due_reviews(today),
                "answered": len(ans), "correct": sum(a["ok"] for a in ans),
                "weak_topics": weak,
                "next_topic": ({"id": nxt[0], "title": nxt[1]} if nxt else None),
                "note": "路线+自测工具，非完整讲义；课题请配合公开资料自学"}


def launch_gui(rm=None):
    import tkinter as tk
    from tkinter import ttk
    rm = rm or Roadmap()
    root = tk.Tk(); root.title("小狗学习 · AI工程路线"); root.geometry("720x520")
    out = tk.Text(root, wrap="word"); out.pack(fill="both", expand=True, padx=8, pady=8)
    def show(s): out.delete("1.0", "end"); out.insert("end", s)
    bar = ttk.Frame(root, padding=8); bar.pack(fill="x")
    ttk.Button(bar, text="路线清单", command=lambda: show("\n".join(
        f"{pt}\n" + "\n".join(f"  {'✓' if t[0] in rm.state['done'] else '○'} {t[0]} {t[1]}（{t[5]}h）→{t[4]}" for t in ts)
        for _, pt, ts in PHASES))).pack(side="left")
    ttk.Button(bar, text="学习报告", command=lambda: show(json.dumps(rm.report(), ensure_ascii=False, indent=1))).pack(side="left", padx=4)
    ttk.Button(bar, text="到期复习", command=lambda: show(json.dumps(rm.due_reviews(), ensure_ascii=False, indent=1) or "无")).pack(side="left")
    show("8 阶段 AI 工程路线：打卡→练习判分→间隔复习→报告。CLI: python -m learncore.ai_roadmap --help")
    root.mainloop()


def main(argv=None):
    p = argparse.ArgumentParser(prog="learncore.ai_roadmap", description="AI工程学习路线")
    p.add_argument("--db", help="进度 JSON 路径")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="阶段/课题清单")
    c = sub.add_parser("checkin", help="课题打卡"); c.add_argument("topic")
    u = sub.add_parser("uncheck", help="取消打卡"); u.add_argument("topic")
    q = sub.add_parser("quiz", help="练习题（不含答案）"); q.add_argument("--topic")
    a = sub.add_parser("answer", help="判分"); a.add_argument("qid"); a.add_argument("given")
    r = sub.add_parser("review", help="复习评分 0-5"); r.add_argument("topic"); r.add_argument("quality", type=int)
    sub.add_parser("due", help="到期复习提醒")
    sub.add_parser("report", help="学习报告")
    sub.add_parser("gui", help="图形界面")
    args = p.parse_args(argv)
    rm = Roadmap(args.db)
    try:
        if args.cmd == "list":
            for _, pt, ts in PHASES:
                print(pt)
                for t in ts:
                    print(f"  {'✓' if t[0] in rm.state['done'] else '○'} {t[0]:12} {t[1]}（约{t[5]}h）目标:{t[2]} 手写:{t[3]} 交付:{t[4]}")
        elif args.cmd == "checkin": print(json.dumps(rm.checkin(args.topic), ensure_ascii=False))
        elif args.cmd == "uncheck": print(json.dumps(rm.uncheck(args.topic), ensure_ascii=False))
        elif args.cmd == "quiz":
            for q in rm.quiz(args.topic):
                print(q["id"], f"[{q['topic']}]", q["stem"], " ".join(f"{chr(65+i)}.{o}" for i, o in enumerate(q["options"])))
        elif args.cmd == "answer":
            r = rm.answer(args.qid, args.given)
            print(("✓ 答对" if r["ok"] else f"✗ 答错，正确答案 {r['answer']}"), "解析:", r["explain"])
        elif args.cmd == "review": print(json.dumps(rm.review(args.topic, args.quality), ensure_ascii=False))
        elif args.cmd == "due":
            due = rm.due_reviews()
            print("\n".join(f"{d['topic']} {d['title']} 到期 {d['due']}" for d in due) or "暂无到期复习")
        elif args.cmd == "report": print(json.dumps(rm.report(), ensure_ascii=False, indent=1))
        elif args.cmd == "gui": launch_gui(rm)
    except ValueError as e:
        print(f"错误：{e}", file=sys.stderr); return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

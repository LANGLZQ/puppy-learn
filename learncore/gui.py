"""tkinter GUI：分组工具栏（课程/学习/进度/外观），深浅一致。"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from .core import COURSES, LearnStore, SANDBOX_NOTE, CERT_NOTE


def run_gui(store=None, smoke=False):
    store = store or LearnStore()
    root = tk.Tk()
    root.title("小狗学习平台 v1.0.0")
    root.geometry("1160x700")
    dark = {"on": False}
    themed = []
    state = {"course": COURSES[0]["id"], "lesson": COURSES[0]["lessons"][0]["id"],
             "exercise": 0}

    def group(parent, title):
        f = ttk.LabelFrame(parent, text=title)
        f.pack(side="left", padx=4, pady=4, fill="y")
        return f

    bar = ttk.Frame(root); bar.pack(fill="x", padx=8, pady=4)
    g_course = group(bar, "课程")
    course_var = tk.StringVar(value=COURSES[0]["title"])
    ttk.Combobox(g_course, textvariable=course_var, state="readonly", width=16,
                 values=[c["title"] for c in COURSES]).pack(side="left", padx=4, pady=6)
    g_study = group(bar, "学习")
    ttk.Button(g_study, text="提交答案", command=lambda: submit()).pack(side="left", padx=2, pady=6)
    ttk.Button(g_study, text="提示", command=lambda: hint()).pack(side="left", padx=2)
    ttk.Button(g_study, text="跳过本关", command=lambda: skip()).pack(side="left", padx=2)
    g_prog = group(bar, "进度")
    ttk.Button(g_prog, text="错题本", command=lambda: show_wrong()).pack(side="left", padx=2, pady=6)
    ttk.Button(g_prog, text="导出证书", command=lambda: export_cert()).pack(side="left", padx=2)
    g_view = group(bar, "外观")
    ttk.Button(g_view, text="深/浅色", command=lambda: toggle()).pack(side="left", padx=2, pady=6)

    status = tk.StringVar(value="")
    ttk.Label(root, textvariable=status).pack(fill="x", padx=12)
    body = ttk.Frame(root); body.pack(fill="both", expand=True, padx=8, pady=4)
    lst = tk.Listbox(body, width=34); lst.pack(side="left", fill="y"); themed.append(lst)
    right = ttk.Frame(body); right.pack(side="left", fill="both", expand=True, padx=8)
    lecture = tk.Text(right, height=9, wrap="word"); lecture.pack(fill="x", pady=4)
    themed.append(lecture)
    q_var = tk.StringVar(value="")
    ttk.Label(right, textvariable=q_var, wraplength=760).pack(fill="x", pady=2)
    choice_frame = ttk.Frame(right); choice_frame.pack(fill="x")
    choice_var = tk.IntVar(value=-1)
    code = tk.Text(right, height=10, wrap="none"); code.pack(fill="both", expand=True, pady=4)
    themed.append(code)
    result = tk.StringVar(value="")
    ttk.Label(right, textvariable=result, wraplength=760).pack(fill="x", pady=2)
    ttk.Label(root, text=SANDBOX_NOTE, wraplength=1120, foreground="#888888").pack(fill="x", padx=12, pady=4)

    def course():
        return next(c for c in COURSES if c["title"] == course_var.get())

    def lesson():
        return next(l for l in course()["lessons"] if l["id"] == state["lesson"])

    def refresh_status():
        p = store.progress()
        status.set(f"总进度 {p['done']}/{p['total']} 关 ({p['percent']}%) · "
                   f"连续学习 {p['streak_days']} 天 · 未解决错题 {p['wrong_open']} 道 · "
                   f"证书 {len(p['certificates'])} 张")

    def refresh_lessons():
        lst.delete(0, "end")
        done = store.data["completed"].get(course()["id"], [])
        skipped = store.data["skipped"].get(course()["id"], [])
        for i, l in enumerate(course()["lessons"]):
            mark = "✓" if l["id"] in done else ("↷" if l["id"] in skipped else
                   ("🔒" if not store.is_unlocked(course()["id"], l["id"]) else "○"))
            lst.insert("end", f"{mark} 第{i + 1}关 {l['title']}")
        refresh_status()

    def show_lesson():
        l = lesson()
        lecture.delete("1.0", "end"); lecture.insert("1.0", l["lecture"])
        # 选第一道未做完的练习
        done = store.data["exercise_done"].get(f"{course()['id']}/{l['id']}", [])
        state["exercise"] = next((i for i in range(len(l["exercises"])) if i not in done), 0)
        show_exercise()

    def show_exercise():
        ex = lesson()["exercises"][state["exercise"]]
        q_var.set(f"练习 {state['exercise'] + 1}/{len(lesson()['exercises'])}：{ex['question']}")
        for w in choice_frame.winfo_children():
            w.destroy()
        choice_var.set(-1)
        if ex["type"] == "choice":
            code.pack_forget()
            for j, opt in enumerate(ex["options"]):
                ttk.Radiobutton(choice_frame, text=f"{chr(65 + j)}. {opt}",
                                variable=choice_var, value=j).pack(anchor="w")
        else:
            code.pack(fill="both", expand=True, pady=4)
            code.delete("1.0", "end"); code.insert("1.0", ex["starter"])

    def on_course(*_):
        state["course"] = course()["id"]
        state["lesson"] = course()["lessons"][0]["id"]
        refresh_lessons(); show_lesson()

    def on_select(_=None):
        if not lst.curselection():
            return
        l = course()["lessons"][lst.curselection()[0]]
        state["lesson"] = l["id"]
        if not store.is_unlocked(course()["id"], l["id"]):
            result.set("这一关还没解锁：先完成上一关，或选中上一关用「跳过本关」跳过。")
        show_lesson()

    def submit():
        ex = lesson()["exercises"][state["exercise"]]
        try:
            if ex["type"] == "choice":
                if choice_var.get() < 0:
                    messagebox.showinfo("小狗学习平台", "先选一个选项"); return
                r = store.submit(course()["id"], state["lesson"], state["exercise"],
                                 answer=choice_var.get())
            else:
                r = store.submit(course()["id"], state["lesson"], state["exercise"],
                                 code=code.get("1.0", "end"))
        except Exception as e:
            messagebox.showerror("判题失败", str(e)); return
        result.set(r["message"] + (" 本关完成，下一关已解锁！" if r.get("lesson_completed") else "")
                   + (f" 整门完成，可导出证书。{CERT_NOTE}" if r.get("course_completed") else ""))
        refresh_lessons()
        if r["ok"]:
            show_lesson()

    def hint():
        result.set("提示：" + lesson()["exercises"][state["exercise"]]["hint"])

    def skip():
        if messagebox.askyesno("跳过本关", "跳过后下一关解锁，但本关不算完成，拿证书前要补完。确定跳过？"):
            result.set(store.skip_lesson(course()["id"], state["lesson"]))
            refresh_lessons()

    def show_text(title, content):
        win = tk.Toplevel(root); win.title(title); win.geometry("720x480")
        t = tk.Text(win, wrap="word"); t.pack(fill="both", expand=True)
        t.insert("1.0", content); themed.append(t); apply_theme()

    def show_wrong():
        rows = store.wrong_book()
        content = "\n\n".join(
            f"{w['lesson_title']} 练习{w['exercise'] + 1}（错 {w['count']} 次）\n{w['question']}\n解析：{w['explain']}"
            for w in rows) or "错题本是空的，继续保持！"
        show_text("错题本", content)

    def export_cert():
        path = filedialog.asksaveasfilename(
            title="导出证书", defaultextension=".html",
            filetypes=[("HTML 证书", "*.html"), ("文本证书", "*.txt")])
        if not path:
            return
        try:
            record, out = store.export_certificate(course()["id"], path)
            messagebox.showinfo("证书", f"已导出：{out}\n编号 {record['id']}\n{CERT_NOTE}")
        except Exception as e:
            messagebox.showerror("还不能生成证书", str(e))
        refresh_status()

    def apply_theme():
        bg, fg = ("#1e1e1e", "#e8e8e8") if dark["on"] else ("#ffffff", "#1a1a1a")
        for w in themed:
            try:
                w.configure(bg=bg, fg=fg, insertbackground=fg)
            except tk.TclError:
                pass
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", background="#2b2b2b" if dark["on"] else "#f0f0f0",
                        foreground=fg)
        style.configure("TLabel", background="#2b2b2b" if dark["on"] else "#f0f0f0",
                        foreground=fg)
        root.configure(bg="#2b2b2b" if dark["on"] else "#f0f0f0")

    def toggle():
        dark["on"] = not dark["on"]
        apply_theme()

    course_var.trace_add("write", on_course)
    lst.bind("<<ListboxSelect>>", on_select)
    refresh_lessons(); show_lesson(); apply_theme()
    if smoke:
        root.update_idletasks(); root.update()
        toggle(); root.update()
        root.after(50, root.destroy)
    root.mainloop()

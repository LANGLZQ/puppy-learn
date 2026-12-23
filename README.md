# 小狗学习平台 puppy-learn v1.1.0

本地学习小工具：3 门自写课程（Python 入门 / 网页基础 / 数据思维），每门 6 关，
每关讲解 + 2 道练习（选择题 + 代码题为主），自动判题、顺序解锁（可跳过）、
进度与连续学习天数、错题本、整门完成生成本地证书（文本/HTML 可导出）。
无广告、无会员、无账号，纯标准库 + tkinter，数据全在本机。

课程内容全部自写，未复制 freeCodeCamp/Khan Academy/Codecademy/Exercism/LeetCode
等平台的题库或文案，只借鉴其学习模式，详见 RESEARCH.md。

## 用法
```bash
python puppy_learn.py                 # 图形界面
python puppy_learn.py courses         # 课程与关卡/解锁状态（--json）
python puppy_learn.py study python    # 学下一关（显示讲解与练习）
python puppy_learn.py study python py1 --choice B        # 答选择题
python puppy_learn.py study python py1 --exercise 1 --code 'pet = "小狗"
print(pet)'                                              # 答代码题
python puppy_learn.py study python py1 --exercise 1 --code-file answer.py
python puppy_learn.py study python py1 --hint            # 看提示
python puppy_learn.py study python py1 --skip            # 跳过本关（解锁下一关，不算完成）
python puppy_learn.py progress        # 完成率/连续天数/错题数（--json）
python puppy_learn.py wrong           # 错题本（--all 含已解决）
python puppy_learn.py cert python --name 小明 --out cert.html   # 导出证书（需整门完成）
python puppy_learn.py demo            # 临时数据演示，不碰真实进度
```
数据目录：`~/.puppy-learn/progress.json`（可用环境变量 `PUPPY_LEARN_HOME` 改）。
在终端直接 `study` 不带答案会进入交互答题。

## 判题与沙箱（诚实说明）
选择题自动判对错并给解析。代码题在受限子进程中运行：超时杀掉；
移除 open/eval/exec/input 等内置，只允许导入 math/statistics/collections/
itertools/string/random/datetime；审计钩子拦截写文件、起子进程、联网；
工作目录为临时目录，Unix 上另设文件大小/CPU 资源限制；输出与期望比对
（忽略行尾空格）。**这不是强隔离沙箱**（无容器/虚拟机/系统级权限隔离），
恶意代码理论上仍可能绕过——只运行你自己写的练习代码，不要粘贴来路不明的代码。

## 证书（诚实说明）
完成整门课（含补完跳过的关卡）后生成本地证书记录，可导出 .txt/.html。
**本地证书仅为本机学习记录，无任何权威机构认证效力**，不能当学历/职业资格证明。

## 短板
只有 3 门课 18 关 36 题，深度远不及专业平台；无视频、无真人导师、无社区、
无云同步/多设备、无隐藏测试与性能评测；代码题只比对标准输出（写死 print
期望值也能过，靠自觉）；网页课代码题是用 Python 打印 HTML/CSS 片段，
不是真浏览器渲染；GUI 仅 Xvfb 冒烟，未真机验证。路线见 CHANGELOG。

## AI工程学习路线（v1.1）
`python -m learncore.ai_roadmap list|checkin <课题>|quiz|answer <题> <答>|review <课题> <0-5>|due|report|gui`。
8 阶段 24 课题+16 题自测+间隔复习。诚实：路线工具非完整讲义。

# 调研：小狗学习平台 puppy-learn v1.0.0

原则：只借鉴公开的学习模式/产品结构，课程讲解与题目全部自写；
不复制任何平台题库、文案或代码。无广告、无会员、无账号，纯标准库+tkinter，本地运行。

## 逐家：搜谁 / 抽什么 / 落地 / 没做

### 1. freeCodeCamp（重点，网络+GitHub）
- 搜谁：freeCodeCamp 官网/贡献文档/GitHub 仓库 freeCodeCamp/freeCodeCamp。
  其软件 BSD-3-Clause，但 `/curriculum` 课程内容另有版权——所以绝不搬其课程。
- 抽什么：免费无付费墙；认证路径拆成小步交互关卡（讲解→动手→自动检查）；
  章/模块/关卡层级；完成整条路径发证书；自定步调。
- 落地：3 门课×6 关、每关讲解+2 练习、自动判题、顺序解锁、整门完成生成本地证书。
- 没做：数百小时全栈课程、项目制大作业、在线可验证证书、论坛/社区、考试监考。

### 2. Khan Academy
- 搜谁：Khan Academy 官方帮助（Course/Unit Mastery、Streaks and Course Levels）。
- 抽什么：掌握度分级（未开始→尝试→熟悉→熟练→精通）、完成率百分比、
  连续学习（streak）、错了回退补练、学-练-反馈-修订循环。
- 落地：完成率（关卡维度）、连续学习天数（今天没学不断、断两天清零）、
  错题本（答错入本、改对标已解决）、即时解析。
- 没做：多级掌握度算法、教师/班级面板、视频课、AI 导师 Khanmigo、周 streak 规则（本项目按天）。

### 3. Codecademy
- 搜谁：Codecademy 官网博客与公开评测/拆解（交互课程、提示阶梯、路径结构）。
- 抽什么：短讲解+代码编辑器并排、写-跑-改即时反馈、卡住先给提示再给解析、
  课程/技能路径分层、连续天数激励。
- 落地：GUI 左关卡右讲解+答题区、代码题起始代码+提交判题、提示按钮、解析在判题后给出。
- 没做：付费会员墙（明确不做）、AI 助手、职业路径/面试模拟、移动端闪卡 App、多语言运行环境。

### 4. Exercism（网络+GitHub）
- 搜谁：Exercism 官网/GitHub exercism 组织（网站 AGPL、CLI 与练习规范 MIT，但仍不搬题）。
- 抽什么：小练习+自动测试反馈、Learning Mode 逐步解锁 vs Practice Mode 全开、
  做完再看解析/他人解法、免费无广告非营利定位。
- 落地：顺序解锁+可跳过（≈两种模式的折中，跳过有提示且不算完成）、
  代码题跑输出比对、答错给解析。
- 没做：真人导师批改、80+ 语言轨道、社区解法墙、CLI 下载/提交练习。

### 5. LeetCode 学习模式
- 搜谁：LeetCode 学习计划（Study Plan）、每日一题与 streak、判题结果分类的公开介绍。
- 抽什么：判题结论分型（Accepted/Wrong Answer/Time Limit Exceeded/Runtime Error）、
  按主题成组的学习计划顺序、连续天数、错题复盘习惯。
- 落地：判题 verdict 分型（accepted/wrong/timeout/error/blocked/locked）、
  超时杀进程、错题本计数与复盘、连续天数。
- 没做：隐藏测试集与性能评测、竞赛排名、讨论区题解、海量题库（本项目只有自写 36 题）。

### 6. GitHub 开源学习平台（补充）
- 搜谁：GitHub 上 freeCodeCamp 与 Exercism 仓库的许可证与结构。
- 抽什么：课程内容与软件许可证分离的合规意识——借模式不借内容；
  仓库结构（README/CI 打包/测试）惯例。
- 落地：RESEARCH 明示内容全自写；三平台打包 workflow；unittest 随 CI 跑。
- 没做：自托管服务端、多用户、插件/课程市场。

## 本项目定位
本地单机、离线可用、零账号零广告的入门学习小工具：3 门自写课（Python 入门/
网页基础/数据思维）共 18 关 36 题。深度远不及上述平台，胜在打开就能学、数据全在本机。

## v1.1 调研（2026-12-23 助手五C组：AI工程学习路线）
真实搜索：AI Engineering From Scratch curriculum、AI工程学习路线大模型RAG Agent、
spaced repetition Anki SM-2 FSRS。
- AI Engineering From Scratch（rohitg00，MIT）：20 阶段数百课、每课
  概念→手写→框架→交付物、目标路线跳级 → 落地：8 阶段课题清单，每课题
  目标+手写任务+交付物+小时。没做：数百课讲义/视频（自写 24 课题路线+
  自测，诚实标注非完整课程）；未复制其课文题库。
- Hugging Face Agents Course / DeepLearning.AI / Datawhale 动手学Agent：
  免费短课+实战项目 → 路线课题顺序参考（提示词→RAG→Agent→生产）。
  没做：外链课程托管/证书。
- Anki（SM-2/FSRS）：间隔复习、ease 因子、到期队列 → 落地：SM-2 简化
  （公开算法思路自写）。没做：FSRS 参数拟合（需大量复习日志）、卡片编辑器。
- LeetCode/freeCodeCamp（前轮已研）：判分与解析 → 练习判分+错题薄弱分析。
诚实：路线+自测工具，深度不及原课程；无导师/社区/权威证书。不学付费会员墙。

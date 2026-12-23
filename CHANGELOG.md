# CHANGELOG

## v1.1.0（2026-12-23 助手五C组）
- AI 工程学习路线（对标 AI Engineering From Scratch + Anki 间隔复习，
  独立模块 learncore/ai_roadmap.py）：8 阶段 24 课题（目标/手写任务/交付物/
  预计小时，课题自写）、进度打卡、16 道自写练习题判分（选择+填空+解析）、
  SM-2 简化间隔复习（答对拉长/答错重置/到期提醒）、学习报告（完成率/阶段/
  薄弱课题/下一课题）。CLI: python -m learncore.ai_roadmap
  list/checkin/quiz/answer/review/due/report/gui。
- 测试新增 test_ai_roadmap_c.py 13 个，全套 25 全过；CLI 自我使用通过。
## v1.0.0（2026-12-22）
首版。调研 freeCodeCamp（重点）/Khan Academy/Codecademy/Exercism/LeetCode
学习模式与 GitHub 开源平台后落地，课程全自写：
- 3 门课：Python 入门、网页基础、数据思维，各 6 关，每关讲解+2 练习（共 18 关 36 题）
- 判题：选择题自动判+解析；代码题受限子进程跑输出比对，超时杀掉，
  拦截写文件/子进程/联网，诚实标注沙箱非强隔离
- 关卡顺序解锁，可跳过（有提示，跳过不算完成，证书前需补完）
- 进度本地 JSON：完成率、连续学习天数、累计答题
- 错题本：答错入本计数、改对标已解决
- 证书：整门完成生成本地证书记录，导出文本/HTML，标注无权威认证
- CLI（courses/study/progress/demo/wrong/cert，终端交互答题）+ tkinter GUI
  （分组工具栏：课程/学习/进度/外观，深浅一致）
- 无广告、无会员、无账号，纯标准库

### 已知短板 / 路线
- 课程量小（36 题）；后续加课/加关、复习提醒（间隔重复）、每日一题
- 代码题只比对输出，可被写死 print 蒙混；后续加多组输入测试
- 沙箱非强隔离；证书无权威认证；无云同步/社区/导师
- GUI 仅 Xvfb 冒烟，未真机验证

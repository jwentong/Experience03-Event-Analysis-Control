# AI使用记录

## 需求

要求补全实验三的四个函数：摘挂机检测 detect_hook_events、号码分析 analyze_number、呼叫控制 handle_call_event、超时处理 handle_timeout，使四用户教学交换机能在事件驱动下完成摘机、收号、振铃、应答、通话与释放，并生成场景日志和时序图。约束是不修改 runtime.py、switch_*.py、grading 与工作流。

## 建议与采纳

AI 建议先按 README 的状态表逐行整理“当前状态—事件—动作与下一状态”，再写代码，而不是先写分支再猜状态；采纳后我把每条表项直接对应成一个 if 分支。AI 还建议定时器统一用代次 token 校验（arm 和 cancel 都让 timer 加一），超时事件先比对 call_id、token、timer_kind 再做状态判断；采纳该方案，它同时解决了“旧收号超时晚于振铃”和“应答后旧振铃超时”两类问题。AI 提出忙线判断应先 reserve 再 arm RING，保证预占失败时不会留下半个定时器；采纳。未采纳的建议：用 try/except 包住整个处理函数来吞掉异常，我拒绝了这个做法，因为它会掩盖状态机错误，使测试通过但日志不可信。

## 验证证据

手算：1001 拨 1002 时 T0[2]=1、T0[1]=2、S(0,2)=0、S(0,1)=0，帧 0 输入 TS1=3、TS2=6，输出应为 TS1=6、TS2=3。运行 python -m src.run_experiment 输出 Scenarios passed: 12/12；grading 下 hooks 6 项、numbering 5 项、control 10 项、timeouts 6 项、integration 4 项全部通过；自拟测试 3 项通过。另外单独验证了旧收号超时在 5000 ms 到达后 C1 仍为 RINGING，以及忙线场景下 pairs 仍为 1 且字节仍然互换。

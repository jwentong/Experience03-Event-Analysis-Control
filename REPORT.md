# 实验三报告
姓名：陈俊呈
学号：2024280216

## 原理与手算

本实验用事件驱动程序控制四用户教学交换机。事件（OFFHOOK、ONHOOK、DIGIT、TIMEOUT）驱动状态变化，状态（COLLECTING、RINGING、CONNECTED、ENDED）决定下一步动作，二者不同：摘挂机由框架采样去重，只有 0→1 或 1→0 才产生事件，重复采样不产生。用户 1001–1004 绑定链路 0 的 TS1–TS4。收号总超时从摘机起 5000ms（拨号不重置），振铃超时从开始振铃起 10000ms。

正常呼叫手算：0ms 主叫 1001 摘机，发 DIAL_TONE 并 arm DIAL 5000；100/200/300/400ms 拨 1/0/0/2，收齐四位后号码分析为 LOCAL，reserve 1002 成功，取消收号定时器、arm RING 10000，进入 RINGING；800ms 被叫 1002 摘机应答，activate 建立真实双向话路，进入 CONNECTED；1000ms 主叫挂机，finish NORMAL_CLEAR，进入 ENDED。状态序列为 COLLECTING→RINGING→CONNECTED→ENDED。帧 0 中 TS1=0×101+1×3=3、TS2=0×101+2×3=6，应答后 connect_pair('C1', (0,1), (0,2)) 写入 T0[2]=1、S[(0,2)]=0 与 T0[1]=2、S[(0,1)]=0，故输出帧比输入帧晚一帧，且输出 TS1=6、TS2=3。

## 结果分析

运行 src/run_experiment.py 生成 results/scenario_results.json、call_events.jsonl 与 call_sequence.png。scenario_results.json 中 12 个场景 passed 均为 true，passed=12、total=12。call_events.jsonl 逐行记录每个事件的 scenario、time_ms、event、call_id、before、after、actions、reason。call_sequence.png 绘制 release_1001 与 NO_ANSWER 两条状态时序曲线。真实话路证据：normal_bidirectional 中应答后 exchange_frame 得到 out[0,1]==in[0,2]、out[0,2]==in[0,1]，即字节 6、3 双向交换；释放后相关输出回到 0xD5。无人接听场景在 10400ms 结束为 NO_ANSWER，5000ms 到达的旧收号超时被忽略，日志保留该事件但 before/after 均为 RINGING。

## 反例与验证

自拟反例见 student_tests/test_my_case.py。用例一验证号码分析边界：空串为合法前缀返回 INCOMPLETE，完整号 LOCAL，自呼 SELF_CALL，超四位、非法字符、无匹配前缀均返回 INVALID，六条断言全部通过。用例二验证旧定时器隔离：拨完 1002 进入 RINGING 后，把时间推进到 5000ms（旧 DIAL 超时恰好到达），断言状态仍为 RINGING、被叫 1002 仍被 C1 预留、尚未建立话路，说明 cancel 使旧 token 失效后旧超时不能影响当前呼叫。运行 `pytest student_tests -q` 得到 2 passed。

## 局限

本实验用逻辑时钟与事件队列模拟时间，不使用真实 sleep 或线程，与真实交换机的实时时钟、硬件中断和信令时序不同；摘挂机采样与号码分析是软件级简化，未实现真实电话的线路信令、DTMF 传输、铃流与回铃音的电平信号；号码分析仅支持四位定长与固定拨号计划，未实现可变长度、区号与多级路由；呼叫控制只覆盖单交换机、无中继与多级链路，尚未实现呼叫状态机的更复杂交互。事件驱动的核心状态迁移逻辑仍可复用于期末的呼叫状态机。

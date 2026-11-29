# 实验三报告
姓名：刘高荣
学号：2024221283

## 原理与手算

本实验把“用户事件”翻译成呼叫状态迁移：框架用逻辑时钟和事件队列按 (time_ms, sequence) 串行派发事件，学生函数只负责判断当前状态遇到该事件后该做什么，并通过 s.arm / s.cancel / s.reserve / s.activate / s.finish 这些服务去真正操作资源。状态机是 IDLE→COLLECTING→RINGING→CONNECTED→ENDED：摘机后新建 Call 并进入 COLLECTING，收到完整号码后预占被叫并进入 RINGING，被叫摘机且 activate 成功才进入 CONNECTED，任意一方挂机进入 ENDED。

以正常呼叫手算：0 ms 1001 摘机，框架新建 C1，控制函数发 DIAL_TONE 并 arm DIAL 5000；100/200/300/400 ms 依次送 1、0、0、2，前三位都是合法前缀返回 INCOMPLETE，第四位凑成 1002 返回 LOCAL，reserve 成功，取消收号定时器后进入 RINGING 并 arm RING 10000；800 ms 1002 摘机，cancel 后 activate 调用实验二的 connect_pair，得到 T0[2]=1、T0[1]=2 与 S(0,2)=0、S(0,1)=0，状态 CONNECTED；1000 ms 1001 挂机，finish(NORMAL_CLEAR) 释放双向话路，1002 仍摘机所以进入 WAIT_ONHOOK，必须等真实 ONHOOK 才回 IDLE。

定时器用“代次”手算最清楚：每次 arm 或 cancel 都让 c.timer 加一，超时事件里带着当时的 token。收号超时在 0 ms 时以 token=1 排在 5000 ms；号码在 400 ms 拨完时 cancel 使 timer 变成 2，再 arm RING 使 timer 变成 3；所以 5000 ms 到达的旧收号超时 token=1 与 c.timer=3 不符，必须忽略。应答时再 cancel 让 timer 变 4，10400 ms 的振铃超时 token=3 同样被忽略。这就是“旧定时器不影响已接通呼叫”的手算依据。

## 结果分析

运行 python -m src.run_experiment 后 scenario_results.json 显示 12 个场景全部 passed=true、passed=12、total=12：双向接通、主叫挂机、被叫挂机、号码错误、自呼、被叫忙、收号超时、无人接听、振铃取消、旧定时器、重复采样、释放后复用。call_events.jsonl 逐行保留了每次事件的 before/after 状态、动作列表和结束原因，可以直接对照状态表检查，例如旧定时器那条记录前后状态都是 CONNECTED、actions 为空，正说明超时被正确忽略。

话路证据：接通后取帧 0，输入 TS1=3、TS2=6，经 T 单元把 TS1 与 TS2 互换、S 单元在链路 0 内部自环后，输出帧的 TS1=6、TS2=3，且输出帧比输入帧晚一帧，符合整帧缓存的一帧延迟约定。主叫挂机后 tables.pairs 为空，相关输出恢复为 IDLE=0xD5；此时 1002 在 waiting 集合里，再次摘机不会立刻被释放，只有真实 ONHOOK 才回到空闲，随后重新拨号也能被 C2 正常复用。

## 反例与验证

自拟测试放在 student_tests/test_my_case.py，共三个用例。其一同时采样四个用户，验证 detect_hook_events 只报告真正变化的用户并按编号排序，同时验证 analyze_number('100')=INCOMPLETE、analyze_number('1009')=INVALID。其二先接通 C1，再让 1003 拨打已占用的 1002，断言 C2 的 reason 为 USER_BUSY、pairs 仍为 1，并且此时 exchange_frame 的字节仍然互换，证明忙线拒绝不会破坏已有话路。其三只跑到 5000 ms，断言已振铃的 C1 状态仍为 RINGING、timer_kind 仍为 RING，直接验证旧收号超时被忽略。

另外手工构造了两个反例：重复摘机采样（同一用户连续两次 OFFHOOK）只会产生一次 Call；以及振铃期间主叫挂机，reason 必须是 CALLER_CANCEL 而不是 NORMAL_CLEAR，因为此时话路尚未激活。这两个反例分别对应 required 的“重复采样”和“振铃取消”场景。

## 局限

本实验使用逻辑时间驱动，不依赖真实 sleep 或线程，因此只能验证事件顺序和状态迁移，无法反映真实交换机里的调度抖动与时延。话路部分复用实验二的 T/S 模型，只有两条链路、每个用户固定占用一个时隙，未实现真实 E1 帧同步、信令协议和 multi-stage 交换网络的动态选路。DIAL_TONE、RINGBACK、BUSY_TONE 等只是动作标记，没有真正生成音频；同时也没有实现计费、呼叫转移、三方通话等补充业务。实际交换机中还需要处理设备故障、链路拥塞和中继资源不足等情况，本实验用 activate 返回 False 简化成 NETWORK_BUSY 一种结果。

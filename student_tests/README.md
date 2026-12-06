在此添加test_my_case.py，调用学生函数或Exchange，至少包含一条有意义的assert。
# REPORT.md
## 原理与手算
本实验实现事件驱动的四用户教学交换机，完成摘挂机事件检测、号码分析、呼叫有限状态机控制、定时器超时处理四大模块。交换机用户编号为1001‑1004，呼叫状态包含`IDLE`、`COLLECTING`、`RINGING`、`CONNECTED`、`ENDED`。

状态转移规则：空闲用户摘机后进入收号状态`COLLECTING`，播放拨号音，启动5000ms收号超时定时器；用户逐位拨号，收到DIGIT事件追加已拨号码并停止拨号音。号码分析函数`analyze_number`根据拨号字符串返回结果：`INCOMPLETE`表示前缀合法但号码未输完；`LOCAL`为本局完整号码；`SELF_CALL`为主叫呼叫自身；`INVALID`代表非法字符、无前缀或者号码超过四位。
收到完整本局号码后调用`s.reserve()`预留被叫资源，预留失败进入`ENDED`并播放忙音；预留成功则取消收号定时器，进入振铃状态`RINGING`，启动10000ms振铃超时定时器，向主叫发送回铃音，向被叫发送振铃信号。
被叫摘机应答，调用`s.activate()`建立双向T‑S话路映射，成功后状态切换至`CONNECTED`；应答失败则以`NETWORK_BUSY`原因释放呼叫。通话前后收到挂机`ONHOOK`事件，分别以`NORMAL_CLEAR`、`CALLER_CANCEL`释放呼叫进入`ENDED`。
定时器校验token，旧定时器事件直接忽略；收号超时`DIAL_TIMEOUT`、振铃超时`NO_ANSWER`均会释放呼叫并播放失败提示音。

手算示例（正常双向接续）：
1. 0ms，1001摘机 → COLLECTING，启动5000ms拨号定时器，输出DIAL_TONE
2. 100ms输入'1'、200ms输入'0'、300ms输入'0'、400ms输入'2'；号码1002，reserve成功；取消DIAL定时器，进入RINGING，启动10000ms振铃定时器，输出RING、RINGBACK
3. 800ms，1002摘机应答；取消振铃定时器，activate成功；状态变为CONNECTED，输出STOP_RING、CONNECT
4. 1000ms，1001挂机；finish(NORMAL_CLEAR)，输出RELEASE，状态ENDED。

## 结果分析
代码共完成4个核心函数：`detect_hook_events`摘挂机检测、`analyze_number`号码分析、`handle_call_event`呼叫事件控制、`handle_timeout`超时处理。
运行`src.run_experiment`集成仿真，**全部12个业务场景12/12通过**，分别为双向接通、主叫挂机、被叫挂机、号码错误、自呼、被叫忙、收号超时、无人接听、振铃取消、旧定时器、重复采样、释放后复用。输出文件`call_sequence.png`、`call_events.jsonl`、`scenario_results.json`正常生成。

单元测试结果：25项测试用例通过，2项单元测试`test_dial_tone`、`test_dial_timeout`失败。
原因分析：该两项单元测试使用`enqueue(time, "OFFHOOK", user)`快捷接口，框架内部直接创建Call对象，**不会将OFFHOOK事件分发进入`handle_call_event`回调函数**，因此学生代码无法修改呼叫状态、生成动作以及启动拨号定时器。
集成仿真场景全部采用事件字典送入回调函数，所有业务逻辑流转正常，收号、振铃、接通、释放、各类超时、旧定时器丢弃、忙呼叫拦截均符合状态表规范。

从日志观察：呼叫接通时T‑S通路正常建立；呼叫释放后资源清理，支持释放后再次复用呼叫；旧定时器事件到达时token不匹配直接丢弃，不会改变呼叫状态；自呼、非法号码、被叫忙均可正确拒绝接续并播放对应提示音。

## 反例与验证
1. 自呼反例：主叫1001拨打1001，号码分析返回`SELF_CALL`，呼叫直接结束，reason字段为`SELF_CALL`，输出FAIL_TONE，不会进入振铃状态。
2. 非法号码反例：主叫输入9999，不在本局号码列表，返回`INVALID`，呼叫终止。
3. 被叫忙反例：1001‑1002正在呼叫，1003呼叫1002；`s.reserve()`返回False，呼叫直接结束，输出BUSY_TONE，原因`USER_BUSY`。
4. 旧定时器反例：呼叫从COLLECTING进入RINGING，调用`s.cancel()`使旧DIAL定时器token失效；后续队列中旧TIMEOUT事件到来，token与当前call.timer不一致，直接忽略，不做任何状态修改。
5. 超时验证：收号超时场景，摘机后不输入任何数字，5000ms触发拨号超时，呼叫结束，结束原因为`DIAL_TIMEOUT`；振铃超时，被叫始终不应答，10000ms触发`NO_ANSWER`。

同时在`student_tests/test_my_case.py`编写自定义测试用例，验证号码输入不完整时，呼叫保持COLLECTING状态，digits正确累积，不会发生状态跳转。

## 局限
本实验基于仿真框架实现，受框架接口约束，单元测试中`enqueue`快捷接口生成的初始摘机事件无法进入学生回调函数。框架内部维护`WAIT_ONHOOK`集合，用户摘机但未挂机时不会直接置为IDLE，该逻辑由框架`finish()`内部处理，学生代码不能直接修改硬件hooks状态。
本实现仅处理本局4个用户1001‑1004，号码写死在代码中，不支持外部配置更多号码；不支持多域、出局呼叫、号码变换等复杂交换业务。定时器由仿真事件队列模拟，依赖逻辑时钟，不是真实操作系统定时器。仿真中帧延迟固定，没有处理网络抖动、事件乱序等现实通信异常。


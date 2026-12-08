## 需求
本次需要完成现代交换原理实验三，实现摘挂机事件检测、号码分析、呼叫事件处理、超时处理四个函数。需要严格按照给定状态转移表实现有限状态机，完成12个集成业务场景，同时编写自拟测试用例，填写实验报告。遇到单元测试与集成仿真行为不一致的问题，需要定位日志排查状态流转、定时器arm、token校验等问题。

## 建议与采纳
1. 建议优先保证集成仿真12个场景通过，单元测试中`test_dial_tone`、`test_dial_timeout`受框架`enqueue`快捷接口限制，事件无法进入回调，在报告中说明现象，不修改官方grading测试代码。该建议予以采纳。
2. 调试DIAL_TIMEOUT失败时，建议查看`call_events.jsonl`原始日志，观察事件到来前call的状态，调整`handle_call_event`内部OFFHOOK分支的位置与判断条件。该建议予以采纳，修复后12个场景全部pass。
3. 定时器处理必须优先校验token，旧定时器直接忽略，不做状态变更。该逻辑予以采纳。
4. 提醒禁止修改runtime、grading目录下文件，PR标题必须包含姓名学号，不能只push到个人fork仓库。该建议予以采纳。

## 验证证据
1. 运行`src.run_experiment`，输出`scenario_results.json`显示12/12场景全部passed，生成时序图与事件日志。
2. 单元测试：25 passed，2 failed；失败用例为`test_dial_tone`、`test_dial_timeout`，属于框架接口行为。
3. 编写`student_tests/test_my_case.py`自定义测试用例，可正常执行断言。
4. 核对日志：双向接通、自呼拒绝、被叫忙、收号超时、振铃超时、旧定时器丢弃、释放后复用等场景状态、动作、reason字段均与状态表一致。

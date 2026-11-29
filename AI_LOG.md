# AI使用记录

## 需求

本次要求补全四个函数：src/hooks.py 的 detect_hook_events（摘挂机检测）、src/numbering.py 的 analyze_number（号码分析）、src/control.py 的 handle_call_event（呼叫控制状态机）、src/timeouts.py 的 handle_timeout（超时处理），并保持教师框架与 grading 测试不变。使用工具为 DeepSeek Harness（DeepSeek 模型），提示词先要求阅读 README 状态表、runtime.py 与各函数 docstring，再逐个函数实现并验证。

## 建议与采纳

AI 建议先读 runtime.py 理解框架的 dispatch 流程与 finish/reserve/activate/arm/cancel 服务语义，明确摘挂机由框架采样去重、控制函数只原地改 Call 并通过服务调用真实话路。采纳「一次只补全一个函数」的建议：先实现 detect_hook_events 与 analyze_number 并跑对应测试，再实现 handle_call_event 的状态机（收号、忙、振铃、应答、挂机释放），最后实现 handle_timeout 的 token 与 timer_kind 双重校验。号码分析的边界（空串是合法前缀、超四位与非法字符返回 INVALID）与超时的旧 token 忽略是两处关键点，均按 README 约定实现。

## 验证证据

手算正常呼叫的状态序列 COLLECTING→RINGING→CONNECTED→ENDED 与帧 0 字节 TS1=3、TS2=6、应答后 TS1=6、TS2=3。运行 `pytest grading/test_hooks.py grading/test_numbering.py grading/test_control.py grading/test_timeouts.py -q` 得到 27 passed；`python -m src.run_experiment` 输出 Scenarios passed: 12/12；`pytest grading/test_integration.py -q` 得到 4 passed；`pytest student_tests -q` 得到 2 passed；本地评分 100.0/100。

# AI使用记录
## 需求
在实验三中，我需要实现呼叫控制逻辑（control.py）和超时处理逻辑（timeouts.py）。在开发过程中遇到了“DIAL_TIMEOUT”始终无法通过的 Bug。
## 建议与采纳
AI 建议我检查底层 runtime.py 源码，发现 Call 对象默认状态是 COLLECTING 而不是 IDLE，并且排查出旧定时器会错误地终止新呼叫。我采纳了 AI 的建议，去掉了多余的 IDLE 判断，并在超时处理中加上了 c.timer 与 e['token'] 的校验。
## 验证证据
根据 AI 的提示修改代码后，重新运行 `python -m src.run_experiment`，成功输出了 12/12 的通过结果。随后运行 pytest，控制流和超时等核心用例全部通过，证明修改有效。

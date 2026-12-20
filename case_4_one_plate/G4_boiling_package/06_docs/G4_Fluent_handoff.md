# Agent 交接｜G4 单板 R134a 沸腾算例

## 接手位置

用户使用中文，要求在本机 Fluent 2024 R1 中实际生成可重开的算例和可复现的 TUI。已交付两套 case/data、UDF 和脚本，独立重载已通过。本次请求仅为交接。用户明确把瞬态交付点定在已施加加热、物理时间为零，并计划自行添加监测。没有待执行的加热计算。

课题根目录已改名为 `E:/WorkingSpace/1_TerminalCooling/01_GravityBoiling`。旧对话中的中文目录可能失效。请显式指定工作目录，以下相对路径均以以下算例目录为基准。

`E:/WorkingSpace/1_TerminalCooling/01_GravityBoiling/case_4_one_plate/G4_boiling`

## 按任务查阅

- [已确认方案](https://chatgpt.com/space/page_190f1ab463d08191b044c5be21255f2a) 记录访谈定案。先读 [README.md](file:///E:/WorkingSpace/1_TerminalCooling/01_GravityBoiling/case_4_one_plate/G4_boiling/README.md) 了解实际设置、操作顺序和适用范围。若方案页面不可访问，可直接核对本地脚本和日志。
- 继续已有计算时，在上述目录用空白会话执行 `open_boiling.jou`，确认配套 data 和 libudf 均已载入。不要重新初始化。重新构建才用 `rebuild.py`，各阶段 journal 会覆盖同名文件并退出 Fluent。
- 排查初始化或源项时对照 `03_boiling.jou`、`03_boiling.log`、`04_verify.log`。读取不含 UDF 的单相 data 时出现 /mydata 缺失警告有对应代码处理。若读取最终瞬态 data 仍出现该警告，应检查 HDF 读写挂接及实际加载文件，不能直接忽略。
- 核对交付初场用 `verify.py` 和 `verification.json`。脚本只适用于未推进时间步的初场。原始 UDF 在 `../../BoilingMaster/`，G4 修改逻辑见 `prepare_udf.py`。重建脚本取 `UDF/` 下的源码，直接运行编译 journal 则取工作目录根部的同名文件。若改动代码，注意两份副本及已编译库的一致性。

## 尚未验证的事项

1. 用户指定按 300 步交接。预流未收敛，出口有明显局部回流。初场继承验证通过只说明数据传递正确。若后续分析沸腾启动波动，先对照原始 `02_steady.log` 检查预流影响。独立重放 `replay/02_steady.log` 属于另一轮计算，不要混用其 data。
2. 还没有推进首个加热时间步。若用户要求试算，建议用独立副本检查 mydeltat 首步、相变源项、相分数和能量响应，保留原始交付点。现有重载日志无法证明运行期稳定性。
3. G4 是用户指定的计算网格。早期单相压降研究的容差后来放宽至 10%，与本次两相计算的验证范围不同。若需重新讨论网格无关性，请回查 `../mesh/` 中各档结果和收敛证据。

## Suggested skills（建议技能）

- `mattpocock-skills:diagnosing-bugs` 用于定位 Fluent 重启、UDF 或数值异常。
- `mattpocock-skills:grill-with-docs` 用于用户提出新建模选择时逐项确认并记录，不重复询问已定事项。
- `superpowers:verification-before-completion` 用于修改后核对实际文件、批处理日志及独立重载结果。

# 方案 B · 100 μm 首层 · 2 mm 轴向 · 目标 CFL 1.0

本包用于在独立副本中从头建立 B100_CFL1。对应 Fluent 2024 R1，3D 双精度，原算例使用 10 核。全部 journal 使用斜杠 TUI 命令，无 GUI、Scheme 或外部启动器依赖。运行前复制整包到可写的短英文路径，使用空白输出目录，避免同名文件覆盖。

## 执行顺序

在已配置 Fluent 命令的终端中从包根目录开始，每条命令完成后再执行下一条。每个 journal 结束时退出 Fluent。

```powershell
fluent 3ddp -g -t10 -wait -i 01_steady.jou
Set-Location udf
fluent 3ddp -g -t10 -wait -i 02_boiling.jou
fluent 3ddp -g -t10 -wait -i 03_run.jou
```

1. **01_steady.jou** 从 mesh/B100_shell.cas.h5 读取带壳网格，保留实体铝肋耦合和双 0.2 mm 铝壳，壳外热流置零。层流、重力 −Z、SIMPLE 冷态迭代 300 步。输出 cold_init 和 steady 两组 case/data。300 步用于产生预流场，不能据此判定收敛。
2. **udf/02_boiling.jou** 以 udf 为工作目录，读取上级目录的 steady.cas.h5，编译本地 libudf，分配 13 个 UDM 和 2 个 UDS，设置显式 VOF、PISO、相变源项、监测量及自动保存。初始化后导入 ../steady.dat.h5，再执行 prime_saturation 和时间控制设置，保存 B100_t0.cas.h5 和 B100_t0.dat.h5。只需要设置时，到这里停止。
3. **udf/03_run.jou** 仍以 udf 为工作目录，重新读取 B100_t0 文件对，开始加热计算。每步最多 20 次内迭代，物理时间上限 5 s，步数保护上限 100000000，每 0.05 s 保存 B100_480kPa 前缀的数据，正常结束后写 B100_end。该脚本从零时刻启动，不用于中途续算。

## 输入文件与参数

- mesh/B100_H30.msh.h5 是不带壳的纯网格。mesh/B100_shell.cas.h5 是当前工况实际采用的未初始化含壳网格，含流体 453980 格、铝肋 94752 格和壳层 84606 格。网格截图及几何核验见 mesh 文件夹。
- 00_shell.jou 仅在需要由纯网格重建壳层时使用。在根目录运行后将得到 B100_rebuilt.cas.h5。标准流程直接读现成的含壳文件，无需重复建壳。
- R134a 采用优化前的固定物性，操作压力 480000 Pa，入口为 287.2 K 的液体，流量 0.007926495 kg/s。两阶段出口表压 0 Pa，瞬态回流 284.14 K，汽相体积分数 0。瞬态 heater 与 heater_rib 上施加 25066.492635626 W/m²，总功率约 1056.8 W。
- udf 中原有 5 个 C 文件和 4 个头文件取自运行时 libudf/src。CFL_WITH 与 CFL_WO 均为 1.0，CSF_CTRL 为 1.2。新加 start_controls.c 仅提供 TUI 按需调用的 set_start_controls，用于恢复导入稳态场后会被覆盖的两个时间步字段（20 μs）及 5 s 截止时间。它不参加逐步计算。实际步长由 mydeltat 给出，首步可以小于 20 μs。
- 查看各工作目录的 Fluent 原生 .trn 确认读写成功。cover-temp-rfile.out 监测两片内侧面积平均温度，不能当作铝壳外侧最高温。包内不含实时计算结果、二进制库或旧监测文件。

## 已做的检查

2026-12-23 在独立单核 Fluent 24.1 会话中检查了稳态设置至初始化前的命令。以当前 10 核计算的 steady 文件对副本执行了完整的 02_boiling.jou，继承的压力、三向速度和温度最大绝对差均为零。新会话复核了 03_run.jou 在迭代前的所有读取及控制命令。未重跑 300 步或 5 s 瞬态。verification 内的日志来自独立核验目录，日志中的绝对路径不参与运行。

读取单相 steady.dat.h5 时可能提示缺少 /mydata，且时间步被覆盖，这是稳态输入没有瞬态 UDF 历史所致。请检查随后的 prime_saturation 和 B100 start controls 输出，应显示 dt=2e-05、dt_m1=2e-05、max flow time=5。新会话读入 B100_t0 时应正常恢复 HDF 数据。

可选的 00_shell.jou 写出的 B100_rebuilt.cas.h5 先保存壳层定义。Fluent 重新读入该文件时构造壳单元，随后才包含完整 633338 格。直接使用包内 mesh/B100_shell.cas.h5 时已经包含壳单元。

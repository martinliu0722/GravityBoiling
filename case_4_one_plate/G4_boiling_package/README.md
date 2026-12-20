# G4 单板 R134a 沸腾算例｜稳态到瞬态全流程归档

- **来源工作目录**：`case_4_one_plate/G4_boiling`（另含其直接依赖的原始网格与原始 UDF）
- **整理日期**：2026-12-20
- **Fluent 环境**：ANSYS Fluent 2024 R1，3D、Double Precision、4 核
- **整理原则**：只复制、不改动任何原始文件；本目录内 56 个归档副本均与源文件逐字节一致（字节数 + SHA256），逐文件映射见 `manifest.csv`。

## 1. 用途与复现顺序

本目录按“阶段 / 用途”归档 G4 从网格准备、单相稳态预流到两相 VOF 瞬态 t=0 初始化的全部脚本与 case/data 文件。原交付流程顺序为：

1. `01_mesh_prepare`：读取 `split.msh.h5`，合并五个流体区为 `fluid_channel`，写出 `merged.cas.h5`（重新生成 `split.msh.h5` 时使用 `split_mesh.py` 与原始 `G4.msh.h5`）。
2. `02_steady`：读取 `merged.cas.h5`，设置单相液体、层流、无能量、无 UDF 的稳态预流，Hybrid 初始化后固定迭代 300 步，写出 `G4_steady.cas.h5` / `G4_steady.dat.h5`。
3. `03_transient`：读取 `G4_steady.cas.h5`，设置瞬态、能量、10 UDM、2 UDS、VOF 与表面张力，编译/加载/挂载 UDF 及相变源项，全场初始化后读取 `G4_steady.dat.h5`，写出 t=0 的 `G4_boiling.cas.h5` / `G4_boiling.dat.h5`。
4. `04_verify`：独立重载两套文件并用 `verify_fields.py` 逐单元核对，结果见 `verification.json`。

> **运行路径说明**：所有 `.jou`、`.py` 均为原始文件的逐字节副本，内部相对路径仍以原 `G4_boiling/` 工作目录为准。本目录是分类归档包，不是可直接原样执行的同目录运行环境；如需重跑，请使用原目录的 `rebuild.py`，或把对应阶段文件放回同一工作目录后再执行对应脚本。

## 2. 最终目录结构

```text
G4_boiling_package/
├── README.md                                   # 本归档说明
├── manifest.csv                                # 56 个副本的源路径、归档路径、字节数、SHA256
├── 01_mesh_prepare/
│   ├── tui/01_prepare_mesh.jou                 # 网格准备 TUI
│   ├── scripts/split_mesh.py                   # 拆分 heater 的预处理脚本
│   ├── mesh/split.msh.h5                       # 已拆分加热面的网格
│   ├── case/merged.cas.h5                      # 合并流体区后的 case
│   ├── source_mesh/G4.msh.h5                   # 原始 G4 网格（可选重建输入）
│   └── logs/01_prepare_mesh.log                # 网格准备日志
├── 02_steady/
│   ├── tui/steady_setup.jou                    # 稳态算例 TUI 设置脚本（一份）
│   ├── case/G4_steady.cas.h5                   # 稳态 case
│   ├── data/G4_steady.dat.h5                   # 稳态 data（300 步预流场）
│   └── logs/02_steady.log                      # 稳态日志
├── 03_transient/
│   ├── tui/transient_setup.jou                 # 瞬态算例 TUI 设置脚本（一份）
│   ├── case/G4_boiling.cas.h5                  # 瞬态 case（t=0）
│   ├── data/G4_boiling.dat.h5                  # 瞬态 data（t=0）
│   ├── open/open_transient.jou                 # 直接打开瞬态 case/data
│   ├── udf/
│   │   ├── prepare_udf.py                      # 由原始 UDF 生成 G4 专用副本
│   │   ├── g4_source/                          # G4 编译用 11 个 .c + 5 个 .h
│   │   └── original_BoilingMaster/             # 修改前原始 UDF 11 个 .c + 5 个 .h
│   └── logs/03_boiling.log                     # 瞬态设置日志
├── 04_verify/
│   ├── tui/04_verify.jou                       # 独立重载核验 TUI
│   ├── scripts/verify_fields.py                # 逐单元场量核验脚本
│   ├── result/verification.json                # 交付文件机器核验结果
│   └── logs/04_verify.log                      # 独立重载核验日志
├── 05_automation/
│   ├── batch.py                                # Fluent 批处理与日志检查
│   └── rebuild.py                              # 四阶段重建脚本
└── 06_docs/
    ├── G4_boiling_README.md                    # 原算例 README
    └── G4_Fluent_handoff.md                    # 原交接快照
```

## 3. TUI 设置脚本覆盖

### 3.1 稳态：`02_steady/tui/steady_setup.jou`（源：`02_steady.jou`，20 行）

| 行号 | 关键内容 |
|---|---|
| L1–L3 | 读取 `merged.cas.h5` 网格/前序 case，关闭覆盖确认 |
| L4–L9 | 层流；操作压力 480000 Pa；重力 (0,0,−9.81)；液体材料 `r134a-liq`；入口改为质量流量入口，0.015 kg/s |
| L10–L15 | Green-Gauss 梯度；SIMPLE（20）；二阶压力（12）、二阶迎风动量（1）；关闭自动收敛停止；动量松弛 0.35 |
| L16–L20 | Hybrid 初始化；固定迭代 300 步；写出 `G4_steady.cas.h5`；`G4_JOB_OK` 后退出 |

### 3.2 瞬态：`03_transient/tui/transient_setup.jou`（源：`03_boiling.jou`，42 行）

| 行号 | 关键内容 |
|---|---|
| L1–L3 | 读取 `G4_steady.cas.h5`（内含 352,372 单元合并流体区网格） |
| L4–L7 | 开启一阶隐式瞬态与能量方程；10 个 UDM；2 个 UDS（对流/非稳态为 none，保留入口扩散） |
| L8–L9 | 编译 `libudf`：11 个 `.c` + 5 个头文件；加载 `libudf` |
| L10–L15 | VOF 多相模型；液/气两相物性与 `smear_diff` 扩散率；设置 phase-2 为 `r134a-vap`；表面张力系数 0.0094343116555 N/m 与 CSF 建模 |
| L16–L18 | 混合物能量源 `liq_enrg_src`、UDS-0 源 `smear_src_evap`、UDS-1 源 `smear_src_cond`；液相质量源 `liq_src`、气相质量源 `vap_src` |
| L19–L24 | 入口 287.14 K、液相 0.015 kg/s、气相 0 kg/s；出口 287.14 K、表压 0 Pa、气相体积分数 0；`heater` 热流密度 89694.7618259 W/m² |
| L25–L31 | 挂载 `patch`、`adjust`、`run_at_end`、`write_structs_data`、`read_structs_data`，时间步长函数 `mydeltat`，并启用 UDF 变时间步 |
| L32–L36 | PISO（22）；Green-Gauss 梯度；PRESTO! 压力（14）、二阶迎风动量与能量（1） |
| L37–L42 | 全场默认温度 287.14 K 并初始化；读取 `G4_steady.dat.h5`；写出 `G4_boiling.cas.h5`；`G4_JOB_OK` 后退出 |

关键顺序：`initialize-flow`（L38）在 `read-data G4_steady.dat.h5`（L39）之前，读取稳态 data 后不再执行初始化。

## 4. 复制与内容核验结果

- **文件清单**：56/56 个归档副本在 `manifest.csv` 中登记，源文件与副本的字节数和 SHA256 全部一致；合计 164,056,368 bytes。
- **稳态 TUI**：18/18 项关键命令匹配通过（读取网格、材料、入口、SIMPLE/离散、松弛、初始化、300 步、写出与结束标记）。
- **瞬态 TUI**：40/40 项关键命令匹配通过；编译列表 11 个 `.c` + 5 个 `.h` 均在 `g4_source/` 中存在；6 个 UDF 挂载（`patch`、`adjust`、`run_at_end`、`write_structs_data`、`read_structs_data`、`mydeltat`）齐全。
- **HDF5 完整性**：归档内 7 个 `.h5` 文件均可正常打开；`G4_boiling.cas.h5` 单元数 352,372，流体区 ID 10；稳态到瞬态压力与三向速度最大差值均为 0；瞬态初场温度 287.14 K、气相体积分数 0、物理时间 0 s、`current_dt = −1` 标记存在；`split.msh.h5` 含加热面区 ID 24。
- **原有核验结果**：`verification.json` 记录入口质量流量 0.0150000000 kg/s、出口 0.0149948797 kg/s、不平衡率 0.034135%、加热功率 2600 W、加热面 107,424 个、面积 0.0289872 m²。

## 5. 未纳入本归档的内容

| 项目 | 原因 |
|---|---|
| `diagnostics/`、`replay/` | 临时诊断与独立重放副本，不属于正式稳态→瞬态设置流程 |
| `steady_5000_20261220/` | 300 步交付基线之外的稳态续算/耦合尝试及中断日志，非本流程交付件 |
| `libudf/`、`packages/`、`__pycache__/`、`*.trn` | 编译产物、运行时依赖、缓存与 Fluent transcript，可由源文件重建 |
| `G4_Fluent_241.zip` | 已有交付件打包副本，内容与目录内文件重复 |
| `G4_boiling/` 根目录 16 个 `.c/.h` | 与 `UDF/` 下 16 个文件逐字节相同；归档只保留 `03_transient/udf/g4_source/` 一套，避免重复 |

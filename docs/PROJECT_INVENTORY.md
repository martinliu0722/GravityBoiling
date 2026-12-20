# GravityBoiling 项目结果与关键文件清单

整理日期：2026-12-20  
源工作区：`E:/WorkingSpace/1_TerminalCooling/01_GravityBoiling`  
备份仓库：`https://github.com/martinliu0722/GravityBoiling`

## 1. 结论摘要

本项目当前有两条相互关联但验收口径不同的结果线：

1. **单板五档网格稳态压降研究**：G1–G5 均通过单相稳态联合收敛判据；以 G5 为参考，G4 相对偏差为 10.924%，超过 10% 容差，因此五档范围内尚未验证网格无关性，没有推荐网格。
2. **G4 R134a 两相沸腾算例**：已生成并独立核验稳态 300 步预流场和瞬态 t=0 初场；尚未推进任何加热时间步，不能据此宣称沸腾启动、时间步稳定性或两相网格无关性已验证。

本次备份 215 个关键文件，合计 971,983,194 bytes（约 0.905 GiB）；另增加仓库 README、本清单、`.gitignore` 和 `.gitattributes`，共 219 个受版本控制文件（不含清单自身）。完整逐文件清单及 SHA256 见仓库根目录 `backup_manifest.csv`。

## 2. 单板五档网格与稳态结果

### 2.1 结果

| 档位 | 目标尺寸 mm | 全域单元数 | 迭代步数 | 有效压降 Pa | 相对 G5 偏差 | 验收 |
|---|---:|---:|---:|---:|---:|---|
| G1 | 1.2 | 59,636 | 6,100 | 1,932.999 | 19.432% | 收敛 |
| G2 | 1.0 | 71,932 | 6,500 | 1,960.458 | 18.287% | 收敛 |
| G3 | 0.8 | 177,504 | 6,700 | 2,019.917 | 15.809% | 收敛 |
| G4 | 0.6 | 352,372 | 1,300 | 2,137.126 | 10.924% | 收敛 |
| G5 | 0.3 | 2,128,744 | 1,400 | 2,399.213 | 0.000% | 收敛 |

- 共同条件：R134a 单相饱和液、480 kPa、0.015 kg/s、全域层流、无重力、无加热、关闭能量方程。
- 联合判据：末步连续性和三向动量缩放残差均 ≤ 1e-5，质量不平衡率 ≤ 0.1%，最后 200 步压降峰峰值/均值 ≤ 0.2%，平均压降为正。
- 网格无关性判据：候选档及其所有更细档均收敛且相对 G5 偏差 ≤ 10%。当前仅 G5 位于容差内。
- 五档最小正交质量为 0.984967–0.999180，均高于 0.7；各分区均为六面体。
- 独立出口通量复核显示局部回流仍存在，净流量平衡不等于局部流场完全无回流。

### 2.2 关键文件与用途

| 类别 | 路径 | 用途及与结果的关联 |
|---|---|---|
| 主报告 | `case_4_one_plate/mesh/网格与压降验证.md` | 五档网格质量、收敛、有效压降、相对偏差和出口回流的正式汇总 |
| 汇总数据 | `case_4_one_plate/mesh/summary.csv` | 报告表格的机器可读来源，含收敛标志与有效压降 |
| 对比图 | `case_4_one_plate/mesh/comparison.png` | 迭代与网格比较图 |
| 诊断报告 | `case_4_one_plate/mesh/压降差异诊断.md` | G4/G5 压差定位、直段压降及后续敏感性验证建议 |
| 复现说明 | `case_4_one_plate/mesh/运行说明.md` | 网格重建、Fluent 求解、验收和报告生成入口 |
| 几何 | `case_4_one_plate/geom/fluid_one_plate.scdoc` | 单板流体域原始几何 |
| 网格生成 | `case_4_one_plate/mesh/generate.py`、`generate.wbjn`、`mesh_act.py`、`partition.scscript` | Workbench/SpaceClaim 参数化分块与网格生成 |
| 网格检查 | `audit.py`、`qualify.py`、`mesh_view.py`、`quality.jou` | 体积、尺寸比、正交质量和网格图检查 |
| 求解 | `solve.py`、`reproduce.py`、`acceptance.py` | 生成 Fluent Journal、分阶段 HOTR 求解及联合验收 |
| 独立复核 | `verify.py` | 从保存的 HDF5 场文件积分进出口通量并检查出口回流 |
| 报告生成 | `report.py` | 由收敛记录生成 `summary.csv`、比较图和 Markdown 报告 |
| 判据测试 | `test_criteria.py` | 10% 容差及缺失/未收敛中间档排除规则的回归测试 |
| 研究计划 | `docs/plan.md` | 研究目标、五档设置、验收与交付要求 |
| 决策记录 | `docs/adr/0001-single-plate-pressure.md` | 整板压降定义与 10% 网格无关性判据 |
| 决策记录 | `docs/adr/0002-staged-steady-convergence.md` | 分阶段高阶项松弛与 20,000 步上限 |
| 决策记录 | `docs/adr/0003-interpolated-warm-start.md` | G3→G4→G5 相邻档插值初值 |

### 2.3 各档 case/data 与证据

每档目录 `case_4_one_plate/mesh/G1/` 至 `G5/` 均保留：

- `G*.msh.h5`：Fluent HDF5 网格。
- `G*.cas.h5`、`G*.dat.h5`：最终稳态算例与场数据。
- `G*.csv`：逐迭代压降、残差和质量流量历史。
- `G*.log`、`G*.out`：Fluent 求解日志。
- `G*.jou`：该档求解 Journal；G3 为紧化续算 Journal，完整流程由 `solve.py` 和合并日志记录。
- `G*_verified.json`、`G*_audit.json`、`G*_status.json`、`quality.json`：独立复核、网格审计和质量结果。
- `G*_mesh.png`、`partition.scdoc`、`plate.wbpj`：网格视图和可重开的 Workbench 工程。
- G4/G5 的 `initial.ip`：来自已收敛相邻较细档的插值初值。

## 3. G4 R134a 两相沸腾算例

### 3.1 当前交付结果

- Fluent 2024 R1，3D Double Precision，4 核。
- 352,372 个单元；48 条通道顶部加热面拆为独立 `heater`，107,424 个面，面积 0.0289872 m²。
- 加热功率 2,599.9999999997 W，均匀热流密度 89,694.7618259 W/m²。
- 入口质量流量 0.0150000000 kg/s，出口 0.0149948797 kg/s，质量不平衡率 0.034135%。
- 瞬态交付点：287.14 K，气相体积分数 0，UDS/UDM 已清零，物理时间 0 s。
- 稳态到瞬态的压力和三向速度最大差值均为 0。
- 稳态 300 步仅为预流初场：连续性缩放残差约 0.404，出口约 38.9% 面积存在局部回流，快照压降约 2,008.34 Pa。该值不是已收敛阻力基准。

### 3.2 关键文件与用途

| 类别 | 路径 | 用途及与结果的关联 |
|---|---|---|
| 算例说明 | `case_4_one_plate/G4_boiling/README.md` | 打开方式、复现顺序、边界条件、模型和 UDF 挂接 |
| 项目状态 | `docs/agents/g4-progress.md` | 当前交付状态、已验证数值、限制和 Fluent/UDF 注意事项 |
| 交接快照 | `case_4_one_plate/G4_boiling/G4_Fluent_handoff.md` | 会话交接与未验证事项 |
| 瞬态 case/data | `case_4_one_plate/G4_boiling/G4_boiling.cas.h5`、`G4_boiling.dat.h5` | 已配置加热和 VOF/UDF 的 t=0 交付算例 |
| 稳态 case/data | `case_4_one_plate/G4_boiling/G4_steady.cas.h5`、`G4_steady.dat.h5` | 指定 300 步单相预流初场 |
| 核验结果 | `case_4_one_plate/G4_boiling/verification.json` | 单元数、流量、功率、温度、相分数、时间和继承差值的机器核验 |
| 核验代码 | `case_4_one_plate/G4_boiling/verify.py`、`04_verify.jou` | 独立重载并逐单元核对交付文件 |
| 直接打开 | `case_4_one_plate/G4_boiling/open_boiling.jou` | 在 Fluent 中打开瞬态 case/data |
| 网格预处理 | `case_4_one_plate/G4_boiling/split.py`、`split.msh.h5`、`merged.cas.h5` | 拆分 heater、合并流体区并生成瞬态求解网格 |
| 稳态脚本 | `01_prepare_mesh.jou`、`02_steady.jou` | 网格准备和固定 300 步单相预流 |
| 瞬态脚本 | `03_boiling.jou` | 创建 UDM/UDS、编译加载 UDF、配置 VOF 并读取稳态 data |
| 批量重建 | `rebuild.py`、`batch.py` | 在时间戳目录依次执行四个 Journal |
| UDF 副本 | `case_4_one_plate/G4_boiling/UDF/` | G4 专用 11 个 C 文件和 5 个头文件 |
| 编译副本 | `case_4_one_plate/G4_boiling/` 下 16 个同名 `.c/.h` | Fluent 直接编译所需源码，与 `UDF/` 内容一致 |
| 原始 UDF | `BoilingMaster/` | 修改前源码；G4 相对本目录仅修改 `main.c` 和 `myglobal.h` |
| UDF 重建 | `case_4_one_plate/G4_boiling/prepare_udf.py` | 从原始代码生成 G4 专用副本 |
| 原始日志 | `01_prepare_mesh.log`、`02_steady.log`、`03_boiling.log`、`04_verify.log` | 当前交付文件的生成和独立重载证据 |

## 4. 遗漏与重复检查

### 4.1 已确认的文档路径问题

- `docs/plan.md` 末尾链接到 `case_4_one_plate/mesh/wb_261220/网格与压降验证.md`，但该目录不存在。实际报告位于 `case_4_one_plate/mesh/网格与压降验证.md`。这是失效链接，不是结果文件缺失。
- 五档参数文件中 G3 使用 `grid.txt`，不存在 `G3.txt`；`运行说明.md` 已明确说明，因此不属于遗漏。
- `docs/plan.md` 的“执行状态”与 `docs/adr/` 一致，但链接路径需按上述实际位置修正。

### 4.2 重复内容及处理

- G4 根目录与 `UDF/` 的 16 个源码文件 SHA256 全部相同。两份都保留，因为 Fluent 编译取根目录副本，源码维护取 `UDF/` 副本。
- `BoilingMaster/` 与 G4 `UDF/` 有 14 个文件相同；`main.c`、`myglobal.h` 不同，属于 G4 区域 ID、Lee 系数等预期修改，保留三套源码以维持可追溯性。
- `G4_Fluent_241.zip` 是已有算例打包副本，与目录内 case/data 和源码重复，本次未备份；需要时可由已备份文件重新打包。
- `replay/` 是独立重放结果，`diagnostics/` 是排查用临时 case/data，均非当前交付结果，未备份。当前交付证据使用根目录日志和 `verification.json`。
- `packages/`、`mesh/.deps/`、`libudf/`、`__pycache__/`、`plate_files/` 为第三方运行依赖、编译产物或中间文件，未备份。复现所需依赖及版本见 `运行说明.md` 和 G4 `README.md`。
- `mesh/attempts/attempt1_baseline/` 仅备份汇总报告、CSV 和图；未收敛原始大文件不作为有效结果，也未纳入本次关键文件备份。

### 4.3 尚未验证或不存在的结果

- 尚未推进 G4 加热时间步，因此没有沸腾启动、时间步稳定性、相变源项稳定性或两相网格无关性结果。
- 没有通过 10% 判据的推荐网格。
- 没有五档之外的加密网格或截面分辨率独立研究结果。

## 5. 备份与验证

- 备份范围：项目指导与决策文档、五档网格/稳态 case/data/历史/工程、G4 两相 case/data/脚本/UDF/日志、原始 UDF 和几何。
- 完整性清单：`backup_manifest.csv`，逐文件记录路径、字节数和 SHA256。
- 判据回归测试：使用 Python 3.14 执行 `python -m unittest discover -s case_4_one_plate/mesh -p test_criteria.py -v`，10 项全部通过。
- 大文件说明：`case_4_one_plate/mesh/G5/G5.dat.h5` 为 375.48 MB，超过 GitHub 100 MB 硬限制，已迁移为 Git LFS 对象；仓库内该路径保存 LFS 指针，客户端需执行 `git lfs pull` 获取完整数据。清单中的字节数和 SHA256 对应该文件的完整原始内容，而非指针文本。其余超过 50 MB 的文件保留为普通 Git 对象，GitHub 会给出推荐阈值提示。

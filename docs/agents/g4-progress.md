# G4 Fluent 项目进度与踩坑记录

## 读取顺序

1. 先读根目录 `CONTEXT.md`，统一术语。
2. 读本文件，了解当前状态和已知限制。
3. 进入 `case_4_one_plate/G4_boiling` 后再读 `README.md`、对应 `.jou` 和日志。
4. 修改或重算后，先保留原始结果，再更新本文件的状态和证据路径。

## 当前完成状态

- 已在 Fluent 2024 R1、3D Double Precision、4 核环境中处理 G4 网格。
- 48 条通道顶部加热面已从原 `wall-fluid_channel` 拆出为 `heater`。
- 加热面 107,424 个面，面积 `0.0289872 m²`，均匀热流密度 `89694.7618259 W/m²`，总功率约 `2600 W`。
- 五个流体区已合并为一个 `fluid_channel`，当前流体区 ID 为 `10`。加热壁面 ID 为 `24`。
- 已生成单相稳态 case/data 和瞬态 VOF case/data。
- 稳态算例按要求 Hybrid Initialization 后固定迭代 300 步。
- 瞬态算例已加载稳态 data，温度为 `287.14 K`，全域气相体积分数为 `0`，UDS 和 UDM 已清零，物理时间为 `0 s`。
- UDF 已编译并在 host/node 重新加载。已验证 `patch`、`adjust`、`run_at_end`、`mydeltat`、HDF 读写函数均挂接。
- 两个 UDS 的对流项和瞬态项均为 `None`，保留入口扩散。两个材料的 UDS diffusivity 均使用 `smear_diff`。
- 已完成独立 Fluent 重载和逐单元核验。`verification.json` 是当前交付物的机器核验结果。

主要文件见 [G4_boiling README](../../case_4_one_plate/G4_boiling/README.md)。可复现脚本为 `01_prepare_mesh.jou`、`02_steady.jou`、`03_boiling.jou`、`04_verify.jou`，批量重建使用 `rebuild.py`。

## 已验证的关键结果

来自 `verification.json`：

- 单元数：352,372。
- 继承稳态到瞬态的压力以及三向速度最大差值：0。
- 入口质量流量：`0.0150000000 kg/s`。
- 出口质量流量：`0.0149948797 kg/s`。
- 质量不平衡率：`0.034135%`。
- 加热功率：`2599.9999999997 W`。
- 温度：`287.14 K`。
- 气相体积分数：0。
- 物理时间：0 s。

## 重要限制

第 300 步稳态流场只是用户指定的瞬态初始场，不应当被描述为已收敛稳态结果。当前记录显示：

- 连续性缩放残差约 `0.404`。
- 出口存在明显局部回流，原交付快照约占出口面积 `38.9%`。
- 面积加权入口、出口静表压约为 `2005.0431 Pa` 和 `-3.3000 Pa`，压降约 `2008.34 Pa`，只代表该快照。
- 尚未推进任何加热时间步，因此没有验证沸腾启动、时间步稳定性、相变源项稳定性或两相网格无关性。

后续报告必须把这些结果称为“300 步预流初场”，避免把它们当作收敛阻力基准。

## 已踩过的坑

### 工作目录路径

课题目录曾被改名。当前有效路径是 `E:/WorkingSpace/1_TerminalCooling/01_GravityBoiling`。新 Agent 运行命令时显式指定 `workdir`，不要依赖旧中文路径。

### 网格加热面拆分

原始网格没有独立 heater 区。`split.py` 在网格副本中按面四个顶点均满足 `Y = 1.6 mm` 拆分原 wall zone，并同步重排面索引。这个脚本依赖当前 G4 HDF5 的内部布局，只对本项目已核实的网格有效。拆分后必须用 Fluent 面积积分复核 `0.0289872 m²`。

### 流体区 ID

原 UDF 的 `FLUID_ID` 是旧案例值 `1314`。合并 G4 流体区后实际 ID 为 `10`。若忘记更新，`global_pointers_init` 会找不到线程并使初始化失败。G4 副本已在 `prepare_udf.py` 中把它改为 10。

### UDF 编译源文件

Fluent 编译时需要全部 11 个 C 文件和 5 个头文件。根目录和 `UDF/` 中都保留了 G4 副本。只改一份源码会造成源码、`libudf` 和 case 状态不一致。修改后应删除旧 `libudf` 或让 Fluent 完整重编译，再用 `04_verify.jou` 独立重载。

### `smear_diff` 的线程层级

`smear_diff` 回调在材料扩散系数设置中可能收到相线程。当前 G4 副本会通过 `THREAD_SUPER_THREAD` 取得父混合物线程，再读取 `udm_dxf`。后续修改时不要直接假定回调线程永远是 mixture thread。

### 单相 data 读取到瞬态 case

当前流程是先配置并初始化瞬态 case，再读取同网格的 `G4_steady.dat.h5`。单相 data 没有 UDF 的 `/mydata`，读取时出现该路径缺失警告属于预期。读取完成后必须核对温度、相分数、UDS、UDM、flow time 以及速度和压力继承。不能在读取 data 后再次执行全场初始化，否则会覆盖预流场。

### TUI 交互和 journal

Fluent 2024 R1 的多相 TUI 具有交互式确认提示。把错误的 `yes/no` 或层级菜单答案写进 journal 会产生 `non-fatal Error`，并可能导致后续命令错位。每次新建 journal 后查看日志中的 `Error:`、`Invalid` 和 `Please answer`，不能只看 Fluent 是否退出。成功 journal 末尾应出现 `G4_JOB_OK`。

### UDS/源项挂接位置

源项位置必须保持以下映射：

| 位置 | 函数 |
|---|---|
| `r134a-liq` mass source | `liq_src` |
| `r134a-vap` mass source | `vap_src` |
| mixture energy source | `liq_enrg_src` |
| mixture UDS-0 source | `smear_src_evap` |
| mixture UDS-1 source | `smear_src_cond` |
| liquid/vapor material UDS diffusivity | `smear_diff` |

不要叠加 Fluent 内置 Lee 相变源项。G4 UDF 的 `LEE_Re` 和 `LEE_Rc` 都是 `10 s⁻¹`。

### 结果文件与日志不要混用

独立重放会产生新的残差和流场。`replay/02_steady.log` 仅用于证明 journal 可从合并网格重放，不能替换当前交付的 `G4_steady.cas.h5/.dat.h5`。任何重算都应写入新目录或新文件名，并在本文件记录来源。

## 下一步建议

1. 保留当前 `G4_boiling.cas.h5/.dat.h5` 作为 t=0 基线。
2. 复制到独立运行目录，添加用户需要的监测量。
3. 先推进少量时间步，检查 `mydeltat` 的首步、CFL、能量源、UDS 源项和气相体积分数。
4. 再决定是否延长预流迭代，或接受 300 步预流作为研究初始条件。
5. 每次运行后更新本文件的“当前完成状态”和“已验证结果”，并附日志或 JSON 路径。

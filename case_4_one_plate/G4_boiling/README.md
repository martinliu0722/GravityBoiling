# G4 单板 R134a 沸腾算例

项目进度、已验证状态和踩坑记录见 [docs/agents/g4-progress.md](../../docs/agents/g4-progress.md)。交接给新 Agent 时先读该文件，再按本 README 执行算例操作。

## 直接打开

使用 Windows Fluent 2024 R1，3D、Double Precision、4 核。本目录作为工作目录，保留 libudf 和根目录的 .c、.h。用 File → Read → Case & Data 选择 G4_boiling.cas.h5，读取配套的 G4_boiling.dat.h5。也可在空白会话执行 open_boiling.jou。Fluent 可能自动重编译库。不要重新初始化。只读 case 不会载入第 300 步的速度、压力或 UDF 时间状态。

交付时物理时间为 0 s，尚未做加热时间步。若想检查预流，可独立打开 G4_steady.cas.h5 与同名 data。运行前自行添加所需监测，未新建自定义监测和自动写出文件。

## 使用范围

G4 共 352,372 个单元。稳态是指定的第 300 步初场，连续性缩放残差 0.40399，出口 125 个面回流，约占出口面积 38.9%。入口和出口净质量流量分别为 0.015 和 0.01499488 kg/s，不平衡率约 0.0341%。Fluent 面积加权入口、出口静表压为 2005.0431、−3.3000 Pa。压降约 2008.34 Pa，仅为该步快照。总流量接近平衡仍不足以认定局部流场收敛。初始过渡过程可能受回流影响。没有验证沸腾稳定性或 G4 两相网格无关性。

## 复现

按顺序分别启动全新 Fluent 会话运行下列 TUI。每个脚本末尾都会退出，脚本允许覆盖同名文件。建议在本目录运行 `python rebuild.py`，它会新建时间戳目录并依次执行四个 journal，不覆盖交付结果。Windows Python 需有 numpy 和 h5py 用于最终核验。Fluent 可执行文件默认为 D:/ANSYS Inc/v241/fluent/ntbin/win64/fluent.exe，可用 FLUENT_EXE 环境变量指定。批处理使用 3ddp -g -t4。

1. 01_prepare_mesh.jou 读取随附的 split.msh.h5，合并五个流体区并写出 merged.cas.h5。若需从原始网格重建 split.msh.h5，先在项目原位置运行 python split.py。该脚本读取 ../mesh/G4/G4.msh.h5，仅在副本中按四个顶点均满足 Y = 1.6 mm 的条件拆分原区域 19，并同步重排面与相邻单元索引。这个预处理依赖原 G4 HDF5 布局。
2. 02_steady.jou 设置单相液体、全域层流、无能量方程、无 UDF，Hybrid 初始化，固定 300 步。SIMPLE，二阶压力、二阶迎风动量，动量松弛因子 0.35。关闭自动残差停止，以步数交接。重算受分区及浮点运算次序影响，未收敛流场可能不同。
3. 03_boiling.jou 读取稳态 case，创建 10 UDM、2 UDS，编译并加载 11 个 C 文件和 5 个头文件。配置瞬态后初始化，再仅读稳态 data。单相文件没有 /mydata，读取时出现对应警告符合预期。UDF 此时存储 current_dt = −1 作为重新计算首步的标记。不得把此值作为实际时间步输入。最终写出瞬态 case/data。
4. 04_verify.jou 独立重读两套文件，检查压力、区域、面积、时间及 UDS 等。verify.py 逐单元核对压力、三向速度、温度、体积分数、UDS、UDM 和关键设置。verification.json 为交付文件的检查结果。

## 边界和模型

- 合并后的 fluid_channel 是整板唯一流体区，ID 10。heater 为 48 条通道直段顶部，ID 24，107,424 个面，面积 0.0289872 m²。瞬态均匀热流密度 89694.7618259 W/m²，合计 2600 W，其余壁面绝热、静止无滑移。
- 低 X 端纯液入口 0.015 kg/s，高 X 端出口表压 0 Pa，操作压力 480000 Pa，重力 (0,0,−9.81) m/s²。初始、入口及纯液回流温度 287.14 K。主相 phase-1 为 r134a-liq，次相 phase-2 为 r134a-vap。出口回流气相体积分数为 0。
- 两阶段均用 Green-Gauss Node Based。瞬态全域层流、显式 VOF、Geo-Reconstruct、CSF 0.0094343116555 N/m、无壁面黏附、PISO、PRESTO!、动量及能量二阶迎风、时间一阶隐式。mydeltat 控制步长，CFL 目标 0.5，首步取 UDF 所算上限的 80%。
- 480 kPa 饱和态液体与蒸气密度分别为 1245.30640134、23.35624287 kg/m³，比热 1385.0256、969.1066 J/(kg K)，导热系数 0.0856790348、0.0128122134 W/(m K)，动力黏度 2.22140832574e−4、1.12699656102e−5 Pa s。仅饱和温度和汽化潜热随局部绝压变化。
- UDF/ 是 G4 源码副本。相对原 BoilingMaster，FLUID_ID 设为 10，LEE_Re、LEE_Rc 皆为 10 s⁻¹，SEGMA 对齐 CSF 常数。smear_diff 在相线程上取父混合物线程读取网格尺度，在混合物线程上直接读取。根目录同名副本供 Fluent 编译。prepare_udf.py 用于在项目原位置从原代码重建 UDF/，仅适用于本次已核实的区域 ID。
- 两个混合物 UDS 的对流、非稳态项均为 None，保留入口扩散。液、气材料 UDS diffusivity 均用 smear_diff。液、气质量源依次为 liq_src、vap_src，混合物能量源为 liq_enrg_src，UDS-0、1 源项依次为 smear_src_evap、smear_src_cond。已挂接 patch、adjust、run_at_end、mydeltat、write_structs_data、read_structs_data。未叠加内置相变模型。


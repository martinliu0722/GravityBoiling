# 单板微通道流动

单板由两端接管、集流区与并联微通道组成。

## Language

**微通道直段** 指两端集流区之间的 48 条等截面平行流道。

**整板压降** 指入口截面面积加权平均静压减去出口截面面积加权平均静压，包含接管、集流区和微通道的贡献。

**目标尺寸** 指各方向划分前的名义单元长度。实际边长取决于该方向的几何长度和整数分格数。

**相邻尺寸比** 指共面相邻单元中心到公共面法向距离的较大值与较小值之比。

**参考网格** 指参与比较的五档网格中目标尺寸最小的一档。

## Current project state

The active deliverable is the G4 R134a VOF boiling case under `case_4_one_plate/G4_boiling`. Read [docs/agents/g4-progress.md](docs/agents/g4-progress.md) before continuing work. It is the single progress and pitfalls record for the current Fluent build. The case is prepared at flow time zero after reading the 300-iteration single-phase data. No heated transient step has been advanced.

## Agent handoff rule

Treat `G4_Fluent_handoff.md` as a portable session snapshot. Treat `g4-progress.md` as the maintained project record. Update the project record after any new Fluent run, UDF change, or verification result.

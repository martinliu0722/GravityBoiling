# GravityBoiling

单板微通道 R134a 流动与沸腾计算的结果、算例和复现代码备份。

## 阅读入口

- [项目结果与关键文件清单](docs/PROJECT_INVENTORY.md)
- [完整备份清单与 SHA256](backup_manifest.csv)
- [单板五档网格与稳态压降报告](case_4_one_plate/mesh/网格与压降验证.md)
- [G4 两相沸腾算例说明](case_4_one_plate/G4_boiling/README.md)
- [G4 当前进度与限制](docs/agents/g4-progress.md)

## 当前结论

- G1–G5 单相稳态均收敛，但 G4 相对 G5 的压降偏差为 10.924%，超过 10% 容差，尚未验证网格无关性。
- G4 两相算例交付于物理时间 0 s；300 步稳态仅作预流初场，尚未推进加热时间步。

## 复现

- 五档网格与稳态：见 `case_4_one_plate/mesh/运行说明.md`。
- G4 沸腾算例：见 `case_4_one_plate/G4_boiling/README.md`。

第三方依赖、编译库和临时诊断文件未纳入备份；具体范围与重复文件处理见项目清单。

`case_4_one_plate/mesh/G5/G5.dat.h5` 超过 GitHub 100 MB 限制，使用 Git Large File Storage（Git LFS）保存。克隆前请安装并执行 `git lfs pull`，即可取得完整数据文件。

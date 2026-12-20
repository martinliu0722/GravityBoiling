from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

cases=['G1','G2','G3','G4','G5']
sizes=[1.2,1.0,0.8,0.6,0.3]
TOLERANCE=0.10
def selection(status):
    if not status.get('G5',{}).get('converged'):
        return {},None
    ref=status['G5']['mean_dp_Pa']
    errors={k:abs(v['mean_dp_Pa']-ref)/abs(ref) for k,v in status.items() if v['converged']}
    for i,c in enumerate(cases[:-1]):
        # Every candidate and every finer grid must have a converged result
        # within tolerance.  A missing/unconverged intermediate grid therefore
        # excludes that grid and every coarser candidate.  The tiny allowance
        # only absorbs binary floating-point rounding at the exact 10% edge.
        if all(k in errors and errors[k]<=TOLERANCE+1e-12 for k in cases[i:]):
            return errors,c
    return errors,None

def report(base):
    plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False})
    grids={}
    status={}
    for c in cases:
        quality=base/c/'quality.json'
        if not quality.exists(): continue
        grids[c]=json.loads(quality.read_text())
        state=base/c/(c+'_status.json')
        if state.exists() and grids[c]['passed']:
            status[c]=json.loads(state.read_text())
    errors,chosen=selection(status)
    lines=['# 单板压降与网格无关性验证','']
    if len(status)<5:
        lines.append('计算进行中，已保存 %d 套完整计算记录。'%len(status))
    elif chosen:
        lines.append(f'按五档内 {TOLERANCE:.0%} 判据，推荐 {chosen}。')
    elif 'G5' not in errors:
        lines.append('**尚未验证网格无关性。** 参考档 G5 未通过稳态联合收敛判据，无法计算有效的相对偏差或推荐网格。')
    else:
        candidates=[(v,k) for k,v in errors.items() if k!='G5']
        if len(errors)==5 and candidates:
            best_err,best_grid=min(candidates)
            lines.append(f'**现有五档尚未验证网格无关性。** 五档均通过稳态联合收敛判据，但最接近参考档的 {best_grid} 偏差为 {best_err:.3%}，仍高于 {TOLERANCE:.0%} 容差；仅参考档 G5 位于容差内，因此没有可推荐的网格。')
        else:
            lines.append('现有五档尚未验证网格无关性。')
    lines+=['','## 网格质量','',
        '各分区均为六面体。相邻尺寸比按共面单元体积中心到公共面的法向距离逐面计算。正交质量取 Fluent 求解器默认报告的全域最小值。','',
        '| 档位 | 目标 mm | 全域 | 微通道 | 入口集流 | 出口集流 | 入口接管 | 出口接管 | 最小正交质量 | 最大尺寸比 | 最小体积 m³ |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    rows=[]
    for c,h in zip(cases,sizes):
        if c not in grids: continue
        q=grids[c]
        counts=[str(q['hex']['fluid_'+k]) for k in ['channel','in_header','out_header','in_port','out_port']]
        lines.append(f"| [{c}]({c}/{c}_mesh.png) | {h} | {q['cells']} | "+' | '.join(counts)+f" | {q['orthogonal']:.6f} | {q['max_ratio']:.6f} | {q['min_volume']:.5e} |")
        st=status.get(c,{})
        rows.append([c,h,q['cells'],q['orthogonal'],q['max_ratio'],st.get('iterations'),st.get('converged'),st.get('max_residual'),st.get('imbalance'),st.get('range_ratio'),st.get('mean_dp_Pa'),st.get('mean_dp_Pa') if st.get('converged') else None,errors.get(c)])
    with (base/'summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        writer.writerow(['grid','h_mm','cells','min_orthogonal','max_ratio','iterations','converged','max_residual','mass_imbalance_fraction','pressure_range_fraction','diagnostic_Pa','accepted_Pa','relative_error_fraction'])
        writer.writerows(rows)
    lines+=['','G1 和 G2 在距微通道两端各 1 mm 处增设集流区分块以控制尺寸过渡。五套网格保持相同的流体边界和体积。各档目录内的 quality.log 是 Fluent 检查记录，quality.json 另列最大尺寸比位置和分区统计。','',
        '## 稳态计算','',
        'R134a 单相饱和液定物性，参考绝压 480 kPa、287.612595 K，密度 1245.30640134 kg/m³，动力黏度 2.22140832574 × 10⁻⁴ Pa·s（CoolProp 8.1.0）。低 X 端总流量 0.015 kg/s，高 X 端出口表压为零，操作压力 480 kPa。无重力、无加热、关闭能量方程。全域层流仅作阻力基准，方形接管和均匀分流下的微通道雷诺数分别约为 7622 和 1125。','',
        '双精度、稳态、SIMPLE、最小二乘单元梯度、二阶压力、二阶迎风动量、混合初始化。每步记录进出口面积平均静压及有符号质量流量。','',
        '首轮按压力/动量松弛 0.25/0.35、5,000 步上限计算，G1–G3 均出现持续小幅振荡、未通过联合判据；该轮记录归档于 `attempts/attempt1_baseline/`，其均值仅作诊断，不进入本报告的有效压降、相对偏差或推荐结论。','',
        '正式重算保留原二阶离散和边界条件，按 [ADR 0002](../../../docs/adr/0002-staged-steady-convergence.md) 启用 High Order Term Relaxation：阶段 1 因子 `1e-3`、压力/动量欠松弛 `0.50/0.005`；流场稳定且动量残差已低于 `1e-5` 后，阶段 2 收紧到 `3e-4`、`0.50/0.002`（G1/G2 采用 `5e-4`、`0.50/0.003`，G3 随后紧化至最终默认值）。G1–G3 各自做 Hybrid Initialization；G4、G5 分别读入已收敛 G3、G4 的单元中心插值场作初值（[ADR 0003](../../../docs/adr/0003-interpolated-warm-start.md)）。这些只改变迭代路径，不改变收敛方程、边界条件或验收判据。','',
        '仅当末步连续性和三向动量缩放残差均 ≤ 10⁻⁵、质量不平衡率 ≤ 0.1%、最后 200 步压降峰峰值与均值之比 ≤ 0.2% 且平均压降为正时采用末 200 步平均压降。未通过的均值仅用于诊断。','',
        '| 档位 | 步数 | 最大残差 | 质量不平衡 | 压降波动 | 诊断均值 Pa | 有效压降 Pa | 相对 G5 偏差 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for c,s in status.items():
        dp=s['mean_dp_Pa']
        valid=f'{dp:.3f}' if s['converged'] else '未收敛'
        error=f'{errors[c]:.3%}' if c in errors else '—'
        lines.append(f"| [{c}]({c}/{c}.csv) | {s['iterations']} | {s['max_residual']:.3e} | {s['imbalance']*100:.3e}% | {s['range_ratio']:.3%} | {dp:.3f} | {valid} | {error} |")
    lines+=['',f'各档相对偏差取该档与 G5 有效压降之差的绝对值除以 G5 有效压降。候选档及所有更细档必须均收敛且相对偏差 ≤ {TOLERANCE:.0%}。G5 的宽度方向为 3 格，结论仅适用于指定五档。','']
    verified={}
    for case in status:
        file=base/case/(case+'_verified.json')
        if file.exists():
            verified[case]=json.loads(file.read_text())
    if verified:
        lines+=['## 出口回流复核','',
            '由已保存的 Fluent 数据文件逐面累加出口质量通量，反向流量按反向面的通量绝对值求和。表中流量为末次迭代值。出口采用 0 Pa 表压，存在回流时，面积平均出口静压从求解器读取。','',
            '| 档位 | 净流出 kg/s | 反向流量 kg/s | 反向流量占入口比例 | 反向面数 |',
            '|---|---:|---:|---:|---:|']
        for case,v in verified.items():
            lines.append(f"| {case} | {v['outlet_kg_s']:.8f} | {v['outlet_reverse_kg_s']:.8f} | {v['outlet_reverse_kg_s']/0.015:.2%} | {v['outlet_reverse_faces']} |")
        lines+=['','净质量不平衡采用进出口有符号质量流量之和的绝对值除以 0.015 kg/s。净流量接近平衡时，局部仍可存在反向流动。','']
    if status:
        fig,axes=plt.subplots(2,2,figsize=(12,7),layout='constrained')
        for c in status:
            data=np.loadtxt(base/c/(c+'.csv'),delimiter=',',skiprows=1)
            axes[0,0].plot(data[:,0],data[:,3],label=c,lw=.85)
            axes[0,1].semilogy(data[:,0],np.max(data[:,6:],axis=1),label=c,lw=.85)
        # The G5 warm-start rebalancing has a brief, very large initial
        # excursion.  Keep every point in the CSV but zoom this panel to the
        # steady range so convergence of all five grids remains readable.
        ytop=max(status[c]['mean_dp_Pa'] for c in status)*1.15
        axes[0,0].set(title='整板压降迭代历史（纵轴聚焦稳态范围）',xlabel='迭代步',ylabel='压降 (Pa)',ylim=(0,ytop))
        axes[0,0].legend(ncol=3)
        axes[0,1].set(title='各步最大缩放残差',xlabel='迭代步',ylabel='残差')
        axes[0,1].axhline(1e-5,color='0.45',ls='--')
        axes[1,1].axhline(TOLERANCE*100,color='0.45',ls='--')
        for ax,values,title in [(axes[1,0],[status[c]['mean_dp_Pa'] if status.get(c,{}).get('converged') else np.nan for c in cases],'已收敛的整板压降 (Pa)'),(axes[1,1],[errors.get(c,np.nan)*100 for c in cases],'相对 G5 偏差 (%)')]:
            ax.set_title(title)
            ax.set_xticks(range(5),cases)
            if np.any(np.isfinite(values)):
                ax.plot(range(5),values,'o-',color='#006c78')
            else:
                ax.text(.5,.5,'暂无满足判据的数据',transform=ax.transAxes,ha='center')
                ax.set_yticks([])
        for ax in axes.flat: ax.grid(alpha=.2)
        fig.savefig(base/'comparison.png',dpi=160,bbox_inches='tight')
        plt.close(fig)
        lines.append('![迭代与网格比较](comparison.png)')
    (base/'网格与压降验证.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__':
    report(Path(__file__).resolve().parent)

---
title: Efficient Open-Boundary Poisson Solves
authors:
- Xingyu Ni
- Jiong Chen
- Siyuan Chen
- Caoliwen Wang
- Mathieu Desbrun
- Taku Komura
institutions:
- Inria
- University of British Columbia
- École polytechnique
- University of Hong Kong
conference: SIGGRAPH Asia
year: 2026
track: Journal
category: Simulation
tags:
- Best Paper
- Poisson Equation
- Open Boundary Conditions
- Boundary Element Method
- Finite Volume Method
- Fluid Simulation
paper: https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf
doi: 10.1145/3842558
source: https://sa2026.conference-schedule.org/presentation/?id=papers_1946&sess=sess126
session: Fluid & Multiphase Solvers
award: Best Paper
priority: 65
project: https://pages.saclay.inria.fr/mathieu.desbrun/m@pubs.html
code: https://gitlab.inria.fr/geomerix/public/OpenPoisson
status: completed
summary: 作者交替求解有限网格内的泊松方程和网格外的边界积分，每轮只评估一次外部积分，在论文的十组消融算例中用一至六次边界更新就能让有限网格内的解满足开放边界要求。
publish: true
public_figures:
- /figures/siggraph-asia/2026/efficient-open-boundary-poisson-solves/fig02.png
- /figures/siggraph-asia/2026/efficient-open-boundary-poisson-solves/fig14.png
---

# Efficient Open-Boundary Poisson Solves

## 一句话总结

作者交替求解有限网格内的泊松方程和网格外的边界积分，每轮只评估一次外部积分，在论文的十组消融算例中用一至六次边界更新就能让有限网格内的解满足开放边界要求。

## 研究背景

### 为什么把泊松方程解得再准，涡旋还是会提前减速？

设想在一片开阔水域中，两对涡旋交替绕行、向上移动。模拟只存储一块方形网格。若把外框设成不可穿透的墙，涡旋还没碰到外框，运动就会受到它的影响，甚至提前合并。作者在图 14 中把域内线性求解器的容差收紧到机器精度，仍能观察到这种现象。原因在于**边界条件改变了要求解的物理问题**。[第 13 页，图 14](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=13)

把外框推远可以减弱影响，但保持网格间距时，三维计算域的边长翻倍就要容纳八倍的网格单元。另一种选择是用边界元法（BEM）直接描述无穷远条件。对无源的拉普拉斯问题，这种做法很有吸引力。一旦整个体积内都有源项，BEM 还要承担体积分的开销，处理连续变化的材料系数也更困难。[第 2 页，动机](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=2) [第 15–16 页，图 19](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=15)

本文利用的是**源项的作用范围和解的作用范围可以相差很远**。涡量可能集中在网格中央，它诱导的速度却延伸到网格之外。只要圈住所有源项和复杂介质，就可以让两种求解器各处理一部分空间。

## 方法

### 先区分物体表面和计算域外框

![虚线框将有限网格和无穷外域分开，两处灰色空腔表示需要施加物理边界条件的物体。](/figures/siggraph-asia/2026/efficient-open-boundary-poisson-solves/fig02.png)

*图 2 · 实线轮廓上的条件由物体决定。虚线框只是计算范围，解和法向导数都应连续穿过它。右上角给出了二维、三维不同的远场行为。[原论文，第 3 页](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=3)*

输入包括源项 $f$、扩散系数 $a$、反应系数 $c$、物体表面的边界数据和有限网格 $\Omega$。目标是算出无界空间问题在网格内的解 $u$。去除物体占据的空腔 $\Omega_c$ 后，内域方程为

$$
\nabla\cdot\big(a(\mathbf x,u,\nabla u)\nabla u\big)+c(\mathbf x,u)u=f(\mathbf x).
$$

空腔表面允许给定势值、法向导数或两者的线性组合。外框 $\Gamma=\partial\Omega$ 必须包住所有空腔、非零的 $f$ 和 $c$ 以及 $a$ 发生变化的区域。框外介质均匀且无源，于是 $\Delta u^+=0$。在无穷远，三维解趋于零，二维有净通量时则允许 $C\log\|\mathbf x\|$ 型增长。两侧在 $\Gamma$ 上共用同一外法向，要求 $u^-=u^+$ 且 $\partial_n u^-=\partial_n u^+$。[第 3–5 页，式 1–3](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=4)

### 一轮迭代怎样把两侧接起来？

记第 $k$ 轮外框面中心的势值为 $b_k$，初始 $b_0=0$。算法 1 中，一轮只需要一次内域求解、一次边界积分和一次边界值更新。[第 4 页，算法 1](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=4)

**第一步，给定边界值，求出内域的法向导数。** 用 $b_k$ 作为 Dirichlet 条件，在 MAC 交错网格上求解内域方程。设紧邻外框的单元中心值为 $u_i$，网格边长为 $h$。外框面中心离单元中心只有半格，故 $q_{k,i}\approx 2(b_{k,i}-u_i)/h$。棱角处一个单元可能挨着多个边界面，每个面都要单独保存自己的值。作者对线性正定系统采用代数多重网格预条件的共轭梯度法，对非线性问题则使用带线搜索的牛顿法。[第 5–6 页，式 4–8、§5.2](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=6)

**第二步，让外域检查边界值与导数是否相容。** 记 $\mathcal V$ 为单层势算子，它用自由空间格林函数 $G$ 对法向导数 $q$ 做边界积分。双层势算子 $\mathcal K$ 则用源点处的法向导数 $\partial_{n'}G$ 对边界值 $b$ 积分。外部调和解在边界上满足

$$
\tfrac12 b+\mathcal K[b]=\mathcal V[q].
$$

若每轮都从已知的 $q_k$ 精确求出 $b$，就要反复迭代求解稠密系统。作者直接把旧值代入右侧，计算一次候选值和残差

$$
\widehat b_k=2\big(\mathcal V[q_k]-\mathcal K[b_k]\big),\qquad
r_k=\widehat b_k-b_k .
$$

远场行为由核函数带入。例如论文采用 $\Delta G=\delta$ 的符号约定，距离为 $\rho$ 时，二维核为 $\log(\rho)/(2\pi)$，三维核为 $-1/(4\pi\rho)$。三维实现用快速多极子法（FMM）加速，每个面用 4 个高斯求积点，面自身的奇异贡献替换为解析值。[第 6–7 页，式 9–15](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=6) [第 8 页，§7.1](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=8) [第 19 页，式 34–35](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=19)

**第三步，沿残差方向更新。** 令 $b_{k+1}=b_k+\omega_k r_k$。首轮取 $\omega_0=1/2$，此后用相邻两轮残差的变化 $\Delta r_k=r_k-r_{k-1}$ 做向量 Aitken 加速，在所有边界面上计算同一个松弛因子

$$
\omega_k=-\omega_{k-1}
\frac{\langle r_{k-1},\Delta r_k\rangle}
{\|\Delta r_k\|^2}.
$$

复现时要留意停止条件。原文比较的是**残差范数的平方**，即 $\|r_k\|^2<10^{-6}\|r_0\|^2$，等价于范数降到初始值的千分之一以下。[第 7–9 页，式 16、28–29](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=9)

### 为什么第一步恰好走一半？

对**没有空腔的经典泊松方程** $\Delta u=f$，当前内域解和正确解具有同一个源项，两者相减后误差满足拉普拉斯方程。由内域格林恒等式，候选边界值的误差恰好与当前误差反号。记 $e_k=b_k-b_\ast$，则

$$
e_{k+1}=(1-2\omega_k)e_k .
$$

两者取平均就能消去误差。这是忽略离散误差并精确求解内域时的**一次边界更新**结论。内域线性求解本身仍可能需要多步迭代。有空腔或变系数时，误差一般不会完全反号，固定取一半甚至可能发散。[第 7 页，式 17–22](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=7) [第 8 页，§6.2](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=8)

## 实验结果

### 边界更新次数和解的误差要分开看

作者使用 C++ 实现，在 Intel Core i9-14900K、64 GB 内存的桌面机上计时。下表节选自表 1，统计达到停止条件所需的**外层迭代次数**，越少越好。第三种方案每轮都完整求解外部边界元系统，单轮成本也更高。[第 8 页，运行环境](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=8) [第 16–17 页，表 1 与讨论](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=16)

| 算例 | 单次积分＋自适应松弛 | 固定松弛因子 0.5 | 完整外域 BEM |
| --- | ---: | ---: | ---: |
| 三维均匀球源 | 1 | 1 | 5 |
| 二维大空腔 | 4 | 未收敛 | 5 |
| 二维磁性圆盘 | 3 | 7 | 6 |
| 三维海豚绕流投影 | 2 | 2 | 7 |
| 三维 Bunny | 6 | 未收敛 | 7 |
| 三维 Dragon | 4 | 13 | 8 |

在 $256^3$ 的 MAC 网格上，作者给 Bunny 和 Dragon 表面指定已知解析解的边界值，因此可以检查整个计算域内的体积平均 $L^2$ 误差。下表越小越好，前两列只改变外框条件，物体表面的条件保持相同。[第 12 页，图 11](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=12)

| 算例 | 外框势值为零 | 外框法向导数为零 | 本文开放边界 |
| --- | ---: | ---: | ---: |
| Bunny | 0.211 | 0.194 | **0.0160** |
| Dragon | 0.514 | 0.927 | **0.0327** |

在更简单的无空腔均匀球源测试中，同为 $256^3$ 网格，一次边界更新将齐次 Dirichlet 条件下的 $L^2$ 误差从 $1.74\times10^{-2}$ 降至 $5.76\times10^{-6}$。这个算例中，加速后的三维边界积分约占总耗时的 11.3%，主要时间花在内域求解上。[第 7 页，图 3](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=7) [第 15 页，耗时分析](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=15)

### 边界误差如何改变动画？

在 Vortex-In-Cell 模拟中，粒子把涡量传给网格，求解泊松方程得到流函数，再从流函数恢复输运粒子所需的速度。两个实验都使用 $512\times512$ 网格并保持差分格式一致。左侧无障碍场景只需一次边界更新，右侧还要在两个圆形障碍物上满足不可穿透条件，需要两次更新。[第 11–13 页，式 32、图 14](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=13)

![上下两排对比外框不可穿透与开放边界。左侧是两对交替上升的涡旋，右侧是一对反向旋转的涡旋穿过圆形障碍物之间的空隙。](/figures/siggraph-asia/2026/efficient-open-boundary-poisson-solves/fig14.png)

*图 14 · 左侧第 6 秒，上排同色涡核已经卷到一起，下排仍能分辨出四个涡核。右侧第 4 秒，下排两团涡量已越过灰色障碍物的中心高度，上排还滞留在两侧。[原论文，第 13 页](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=13)*

## 亮点与局限

**最有用的设计是保留现有的内域求解器。** 只要能接收边界值并返回法向导数，就可以把外部积分放在求解器外层。作者还在 $400\times200$ 网格上演示了带二次反应项的非线性方程 $\Delta u+5fu^2=f$，用四次边界更新完成求解。这个实验展示了适用性，强非线性场景的一般收敛保证仍待证明。[第 14 页，式 33、图 16](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=14) [第 17 页，§8](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=17)

**作者报告的适用边界。** 纯拉普拉斯问题若没有体源，纯 BEM 能受益于较少的自由度。在三维 Goursat 曲面外部的常系数算例中，Kelvin 变换只需解一个线性系统，达到相似精度时约快 4 倍。此外，图 14 的固定网格模拟需要在任一涡粒子到达外框时终止。求解开放空间的速度场，并没有同时解决粒子离开网格后的输运。[第 15–16 页，§7.4](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=16) [第 17 页，§8](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf#page=17)

**阅读判断。** 外层残差只检查内外解在界面上的相容性。如果空腔表面的几何离散不够精细，或者已有涡量落在框外，即使界面残差足够小，也不能保证域内速度准确。复现时值得同时记录边界残差、网格加密后的场误差和粒子轨迹。

## 延伸思考

### 移动计算框能延长涡旋动画而不引入新的速度跳变吗？

以图 14 的无障碍涡对为起点，固定网格间距、时间步长和粒子转移算法。用足够大的静止网格作参考，另设两个同尺寸小网格，分别保持不动和随涡量绝对值的加权中心平移。移动时只平移整数个网格单元，确保所有源项始终留在移动框内。

先在涡旋接近静止小框前比较三组的涡核间距、上升速度和累计耗时。静止小框失效后，继续对比移动框和大框，重点测量每次移动前后重叠区域的速度差与外层迭代次数。这样能区分边界更新带来的误差和网格移动本身引起的扰动。

---

图 2、图 14 截取自 Xingyu Ni、Jiong Chen、Siyuan Chen、Caoliwen Wang、Mathieu Desbrun 和 Taku Komura 的[原论文](https://doi.org/10.1145/3842558)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。中文图注由本笔记撰写。

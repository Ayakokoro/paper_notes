---
title: 'Dirichlet Splatting: Differentiable Rendering for Wave-Based Inverse Problems'
authors:
- Xingyu Chen
- Wuqiong Zhao
- Xinyu Zhang
- Tzu-Mao Li
conference: SIGGRAPH Asia
year: 2026
track: Journal
category: Rendering
tags:
- Best Paper
- Differentiable Rendering
- Inverse Problems
- Coherent Imaging
- Dirichlet Kernel
- Frank-Wolfe
paper: https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf
doi: 10.1145/3842559
source: https://sa2026.conference-schedule.org/presentation/?id=papers_1947&sess=sess103
session: Differentiable and Inverse Rendering
award: Best Paper
priority: 65
project: https://dirichlet.xingyuchen.me/
status: completed
summary: Dirichlet Splatting 用有限长度傅里叶变换的精确点响应绘制相干回波，再从残差里寻找遗漏的反射面，缓解了从随机位置反推几何时容易卡在旁瓣的问题。
publish: true
public_figures:
- /figures/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems/fig02.png
- /figures/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems/fig06.png
---

# Dirichlet Splatting: Differentiable Rendering for Wave-Based Inverse Problems

## 一句话总结

Dirichlet Splatting 用有限长度傅里叶变换的精确点响应绘制相干回波，再从残差里寻找遗漏的反射面，缓解了从随机位置反推几何时容易卡在旁瓣的问题。

## 研究背景

### 一个反射点，为什么会在频谱上占好几个格子？

假设反射点的真实距离恰好落在两个采样格之间。传感器只记录有限长的一段信号，做离散傅里叶变换（DFT）后，峰值两侧会出现有规律的振荡。另一个反射点的旁瓣叠过来时，两项复数的相位决定了这里会增强还是抵消。

这对逆渲染有两个影响。首先，用平滑、单调衰减的高斯核，即使允许复振幅，也很难用一个图元重现旁瓣的零点和相位。其次，换回正确的核后，优化地形反而多了很多局部极值。把反射点初始位置放偏一个主瓣宽度，局部下降可能停在附近的旁瓣上。进一步减小这个点的振幅还能降低残差，让它更难移回正确位置。[原文第 3 页，式 1](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=3) · [第 5 页，§6.1](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=5)

## 方法

### 正向渲染，叠加复振幅

输入是一组带位置、法线、面积、速度和复反射率的小面元，以及传感器参数。输出是复数频谱。以距离、多普勒和方位角三个轴为例，面元位置和速度决定它在各轴上的连续中心 $\mu_{i,\ell}$。沿某轴，令 $\Delta=f_\ell-\mu_{i,\ell}$，矩形窗含 $N$ 个采样，未归一化的核为

$$
\kappa_N(\Delta)=
e^{-\mathrm j\pi(N-1)\Delta/N}
\frac{\sin(\pi\Delta)}{\sin(\pi\Delta/N)}.
$$

在原点用极限值 $N$。分式给出主瓣和旁瓣，指数项给出相位。各轴可分离时，多维响应写成

$$
\widehat Y(\mathbf f)=
\sum_i b_i\prod_{\ell=1}^{L}
\kappa_{N_\ell}(f_\ell-\mu_{i,\ell}).
$$

这里用 $b_i$ 合并复反射率、面积、收发方向带来的投影缩短、菲涅耳响应和传播衰减。对复数先求和，最后才可取强度。若先把每项取模平方，两个反射体之间的相干交叉项就消失了。核的精确性依赖采样窗和信号假设，换用加权窗需匹配相应响应。[原文第 3–5 页，式 1–6](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=4)

![一个静止面元和一个运动面元经过收发路径投影到距离、多普勒和方位谱。](/figures/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems/fig02.png)

*图 2 · 看右图的蓝点。速度把它沿多普勒轴移开，频谱中它仍会通过旁瓣影响其他位置。[原论文，第 3 页](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=3)*

### 反向求解，先拟合强度，再决定把点放在哪里

固定所有中心 $C$，把每个单位振幅图元的频谱摊平成矩阵 $A(C)$ 的一列。观测为 $y$，采样数为 $m$，则复系数可以通过带正则的最小二乘直接求得

$$
b^\star=(A^H A + m\lambda I)^{-1} A^H y.
$$

这是论文式 9 两边消去 $1/m$ 后的写法。几何变化一次，就重新求最适合当前几何的系数。剩余残差 $r=y-Ab^\star$ 用来评价尚未放置图元的候选位置 $x$。若在此处放置单位图元的响应为 $a(x)$，则评分是

$$
s(x)=\frac{|a(x)^H r|}{\|a(x)\|_2}.
$$

分数高意味着这个候选图元能解释现有图元没解释掉的信号。DSFW 保持图元数量不变，结合振幅与响应的不可替代性选择要换掉的图元，将它移到候选网格上得分最高的位置，再配合局部细化。一个强图元如果能由邻居线性重现，也可能被替换。这样一次更新就能跨过多个旁瓣。[原文第 6–7 页，式 9–12、算法 1](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=6)

## 实验结果

### 核和求解器各贡献多少？

作者用相同的图元预算和初始化，对五个反射点做十次不同随机种子的冷启动。所有匹配中心都落在真值的 0.1 个频率格内，才算这次成功。误差列是复数空间域的最终 MSE，越低越好。[原文第 11 页，§7.6](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=11)

| 核 | 优化器 | 成功次数 | MSE |
| --- | --- | ---: | ---: |
| Gaussian | AdamW | 0 / 10 | $8.54\times10^{-3}$ |
| Gaussian | SFW | 1 / 10 | $6.71\times10^{-3}$ |
| Dirichlet | AdamW | 0 / 10 | $1.18\times10^{-2}$ |
| Dirichlet | DSFW | 10 / 10 | $5.32\times10^{-9}$ |

单换 Dirichlet 核时，AdamW 的 MSE 甚至升高了。这个结果将**能否表达真实信号**和**从随机位置能否找到它**分开检验。论文第 5 页还区分了 DSFW 的内层目标和 AdamW 所用的外层损失，故不能把差距完全归因于某一步更新。

![星形反射体从随机位置开始优化，展示三种求解器的结果、误差图和收敛曲线。](/figures/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems/fig06.png)

*图 6 · 这是另一组 50 个反射点的星形场景。AdamW 保留了部分外围亮点，中心和星角仍然错位。右下图能看到 DSFW 的损失阶梯式下降。[原论文，第 9 页](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=9)*

扩大到七个合成信号场景，DSFW 有 5 个达到复数 MSE 低于 $10^{-3}$ 的阈值，Dirichlet-AdamW 为 0 个。表 9 的平均 18.6 次迭代只统计达到阈值的场景。另一组七个由原始信号恢复平面目标的实验中，DSFW 的平均 IoU 为 0.801，GS+SFW 为 0.740，反投影为 0.612。[原文第 19 页，表 9–10](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=19)

## 亮点与局限

**最值得复用的地方**是先写出传感器对一个图元的响应，再利用复振幅可线性求解这一性质。残差既是优化误差，也是决定图元该搬到哪里的线索。

**作者明确指出**，模型以单次反射为主，多径可能在错误位置产生虚假反射体。朝向项可以剔除背面，却没有完整处理面元间的遮挡。阵列位置、噪声水平和面积估计出错也会干扰替换决策。固定预算的替换规则没有继承经典 SFW 的收敛保证。[第 6 页](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=6) · [第 12 页，§8](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=12)

**解读真实数据时要注意**，实体兔子实验把 4,991 个原子固定在格点上拟合，原始复数距离剖面的 NMSE 为 0.482。它检验的是受噪声和标定影响的稠密拟合，不能把上面五点实验的成功率外推到任意真实几何。[第 11–12 页，图 10](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=11)

## 延伸思考

**可验证的问题：旁瓣何时是信息，何时会放大标定误差？** 固定孔径、反射点间距和采样预算，交叉改变矩形窗与 Hann 窗、阵列位置扰动和信噪比。分别测试匹配窗、错误窗及只保留主瓣的版本。同步记录中心定位误差、伪点数、未参与拟合的测量误差和运行时间。如果拟合误差下降而留出测量的误差升高，说明求解器可能在追踪标定偏差。

图 2 和图 6 摘自 Xingyu Chen、Wuqiong Zhao、Xinyu Zhang、Tzu-Mao Li 的[原论文](https://doi.org/10.1145/3842559)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。图像从 PDF 截取，中文说明为本笔记撰写。

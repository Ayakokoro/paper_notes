---
title: 'GreenScapes: Optimized Vegetation Configurations in Cities'
authors:
- Patryk Bartkowiak
- Marcin Marlewski
- Pawel Wojcik
- Jae Joong Lee
- Dominik L. Michels
- Bedrich Benes
- Sören Pirk
- Wojciech Palubicki
conference: SIGGRAPH Asia
year: 2026
track: Conference
session: Whole Worlds
category: Geometry
tags:
- Urban Vegetation
- Procedural Modeling
- Vision-Language Models
- CMA-ES
- Gaussian Mixture Models
- Scene Optimization
paper: https://arxiv.org/pdf/2610.40007
project: https://greenscapes-project.github.io/
source: https://sa2026.conference-schedule.org/presentation/?id=papers_1939&sess=sess122
institutions:
- Adam Mickiewicz University
- Purdue University
- KAUST
- Kiel University
code: https://github.com/greenscapes-project/greenscapes
doi: 10.1145/3829340.3842288
status: completed
summary: GreenScapes 先让视觉语言模型按地图和风格要求布置植被，再固定种植位置、调整树种和树冠尺度，在 30 次独立试验中将五项设计目标的平均总代价从
  0.40 降至 0.05。
publish: true
public_figures:
- /figures/siggraph-asia/2026/greenscapes-optimized-vegetation-configurations-in-cities/fig02.png
- /figures/siggraph-asia/2026/greenscapes-optimized-vegetation-configurations-in-cities/fig12.png
---

# GreenScapes: Optimized Vegetation Configurations in Cities

## 一句话总结

GreenScapes 先让视觉语言模型按地图和风格要求布置植被，再固定种植位置、调整树种和树冠尺度，在 30 次独立试验中将五项设计目标的平均总代价从 0.40 降至 0.05。

## 研究背景

假设要为一条园路遮阳，同时让游人抬头还能看到足够多的天空。俯视图上，两排树可以排列得很整齐。换到行人的视角，树冠连成一片就会遮住天空，树冠过窄又可能让整条路暴晒。即使种植点完全相同，换个树种也能改变结果。

这给城市植被建模提出了两个不同的问题。**树种在哪里**决定了整体风格和道路关系，**每个位置放什么树、长多大**决定了树冠在三维空间里怎样遮光、挡住视线。程序化规则擅长生成某些特定布局，卫星图学习方法可复现已有分布，但在给定地块上同时指定景观风格和可测量的功能指标仍有困难。本文把这两类决策分开处理。[原文第 1–2 页](https://arxiv.org/pdf/2610.40007#page=1)

## 方法

![从地块掩膜和文本生成植被俯视图，检测单株后搭建三维场景，再用渲染和模拟结果指导迭代。](/figures/siggraph-asia/2026/greenscapes-optimized-vegetation-configurations-in-cities/fig02.png)

*图 2 · 沿下方回路看，优化器把修改送回三维公园场景，左边的图像生成与实例检测只在初始化时运行。上方支路提供固定的观测视点。[原论文，第 3 页](https://arxiv.org/pdf/2610.40007#page=3)*

### 从俯视图得到可放置的植被

将 OpenStreetMap 的地块、建筑、水域和步道栅格化，记录从米制平面坐标到像素坐标的仿射变换 $T$。模型按给定风格只在草地区域添加大树、小树和灌木，以不同颜色区分三类植被。第二次调用输出单株的类别和包围框。框中心经 $T^{-1}$ 映射为种植点，框的大小给出初始冠幅。公园实验使用 Gemini 3 Pro 图像预览版，默认分辨率为 $1024 \times 1024$，每个提示实例采用一张生成图。另用三个固定提示确定行人站位、兴趣点和视线方向。[原文第 3 页](https://arxiv.org/pdf/2610.40007#page=3) · [补充材料第 12 页，表 1](https://arxiv.org/pdf/2610.40007#page=12)

俯视图符合风格也可能压到道路。系统把越界的中心投影到最近的可种植点，再沿有符号距离场的梯度移动树冠占地轮廓，避开障碍和已经接受的植株。最多尝试 30 次，仍有冲突就丢弃该株。147 次公园生成实验中有 48 次至少出现一处非法放置，说明显式几何检查很有必要。[补充材料第 14 页，算法 1](https://arxiv.org/pdf/2610.40007#page=14) · [第 17 页，第 8 节](https://arxiv.org/pdf/2610.40007#page=17)

### 在连续搜索中切换离散树种

修复后固定实例数量、类别和二维位置。协方差矩阵自适应进化策略（CMA-ES）为每株提出水平、垂直两个缩放量，以及一个六维属性向量。原文式 1 将属性写作

$$
\mathbf z=(a,b,c,k_{\mathrm{shade}},k_{\mathrm{bio}},k_{\mathrm{ac}}).
$$

前三项描述树冠椭球的两个水平半径和高度，后三项分别关联遮阴、单位冠层体积的生物量和声学衰减。每个树种在此空间中对应一个高斯分量。给定连续提议 $\mathbf z'_i$，系统用下式选择植株 $i$ 的模型

$$
j^*=\arg\max_j \pi_j\,\mathcal N(\mathbf z'_i\mid\boldsymbol\mu_j,\boldsymbol\Sigma_j).
$$

实验使用 22 个等权重、对角协方差的分量。若提议到所有分量的马氏距离都超过 3，就把它投影回最近的允许椭球。这样，树冠可以在同一树种内连续变形，也可以在跨过分量边界时直接更换模型。若有 $M$ 株可行植被，开启树种替换后搜索维度为 $8M$，作者采用对角协方差版本的 CMA-ES。[原文第 3 页，式 1](https://arxiv.org/pdf/2610.40007#page=3) · [第 5 页，式 4–5](https://arxiv.org/pdf/2610.40007#page=5) · [补充材料第 14 页](https://arxiv.org/pdf/2610.40007#page=14)

### 如何评估候选方案

每一代都要评估一批三维场景。五个目标分别从三种观测中得到。

- **视点渲染**。鱼眼分割图中天空像素的占比给出天空可视因子（SVF）。平视图逐列提取天际线，可评价平坦度、周期性或与指定曲线的偏差。
- **植被几何**。在步道上采样，用体素阴影传播估计直射光遮挡。冠层占用体积乘相应树种的生物量系数，得到生物量代理值。
- **声场近似**。先对每种模型做单次反射射线采样，再在 1 米体素网格上传播带衰减的声能。沿路径布置八个接收点，用 $\Delta L=-10\log_{10}(E_{\mathrm{with}}/E_{\mathrm{free}})$ 比较有植被与自由场的声能。正值越大表示模型估计的额外衰减越强。[原文第 4–5 页，式 2–3](https://arxiv.org/pdf/2610.40007#page=4) · [补充材料第 15–17 页](https://arxiv.org/pdf/2610.40007#page=15)

对目标值 $t_k$ 非零的匹配项，测量值 $v_k$ 的代价为 $w_k((v_k-t_k)/|t_k|)^2$。相对误差允许生物量和 SVF 这种数值相差很大的指标共同参与评分。零目标有单独的归一化规则，单调优化项按有效范围和方向处理。总代价还考虑缩放偏离初值的正则项和可行性约束，最终保留历代最佳可行方案。[补充材料第 14–15 页，式 2](https://arxiv.org/pdf/2610.40007#page=14)

## 实验结果

### 调整树冠和树种能改善多少

作者独立采样 30 次 VLM 初始布局，后续阶段采用固定随机种子。下表前五行是**与指定目标的绝对偏差**，末行是总代价，均为均值 ± 标准差，越小越好。[原文第 7 页，表 1](https://arxiv.org/pdf/2610.40007#page=7)

| 指标（目标值） | VLM 初值 | CMA-ES 优化后 |
| --- | ---: | ---: |
| SVF（0.75） | 0.06 ± 0.04 | 0.03 ± 0.01 |
| 遮阴（2.5） | 0.80 ± 0.20 | 0.28 ± 0.07 |
| 声学（3.5） | 0.50 ± 0.14 | 0.21 ± 0.06 |
| 生物量（75,000） | 18,683 ± 6,174 | 896 ± 190 |
| 天际线拟合（10,000） | 9,433 ± 1,815 | 2,986 ± 456 |
| 总代价 | 0.40 ± 0.10 | 0.05 ± 0.01 |

优化后五项误差的均值和标准差都下降了。以生物量为例，896 表示偏离 75,000 这个目标的平均幅度。该表衡量设计意图的满足程度，不能据此推断真实公园的降温或降噪幅度。

### 为什么不直接随机撒点

Joyce Kilmer Park 的独立消融只考察遮阴和生物量，目标分别是 2.00 和 56,317。随机初始化经 CMA-ES 优化后，两项均值为 1.91 和 59,447，联合代价为 0.1205。VLM 初始化再优化得到 2.04 和 57,581，联合代价为 0.0059。按表中均值计算，前者约为后者的 20 倍。作者解释，随机采样常把树放在远离道路的位置，后续优化又不能移动树干，因而要用更大的树冠才能够到道路。这里的代价只有两项，不能与上表的五项目标直接比较。[原文第 7 页，表 2](https://arxiv.org/pdf/2610.40007#page=7)

![同一公园的参考场景和分别强调天际线、天空可视因子、减少遮阴、降噪及增加生物量的五组结果。](/figures/siggraph-asia/2026/greenscapes-optimized-vegetation-configurations-in-cities/fig12.png)

*图 12 · 比较右上角的 (c) 和右下角的 (f)。提高天空可视性时能看见更多步道和草地，强调生物量时宽大的树冠填满了空隙。两种方案使用相同的种植点。[原论文，第 9 页](https://arxiv.org/pdf/2610.40007#page=9)*

**风格与开销**。作者用最近邻方向熵和局部共线比例，比较 33 座重建的参考公园和 30 个生成方案。规则式、风景式和现代主义风格在这两个指标上呈现不同的分布。使用 i9-14900HX 和 RTX 4080 移动版的笔记本，评估完整一代约 23 秒，100 代约 38 分钟，另加约 15–20 秒的模型初始化。[原文第 6–7 页](https://arxiv.org/pdf/2610.40007#page=6) · [第 9 页，图 14](https://arxiv.org/pdf/2610.40007#page=9)

## 亮点与局限

**值得借鉴的设计**是把俯视构图与行人视角分开评价。固定种植点使设计者能单独观察树冠几何和树种对天际线的影响，也让优化器可以直接使用离散替换和无需梯度的渲染指标。

**作者报告的局限**包括迭代开销、物理代理的精度和复现条件。声学模型只做了数量级检查，补充材料中 12 米宽树带的测试得到 5–10 dB 的估计衰减。作者还指出，所用参数下所有树种的基础扩散幅值都达到上限，声学差异主要来自方向性和衰减。图像生成接口不提供随机种子，商业植被模型也不能重新分发，作者以包围体相同的占位模型支持复现。[原文第 7 页，第 5 节](https://arxiv.org/pdf/2610.40007#page=7) · [补充材料第 17–18 页](https://arxiv.org/pdf/2610.40007#page=17)

**阅读判断**。方向熵和共线比例只描述种植点的几何分布。两组布局即使在图 14 中靠得很近，行人仍可能因为树冠高度、密度和视点不同而体验到不同的空间感。若要评估风格是否被人识别，仍需独立的人类观察实验。

## 延伸思考

**允许树干小幅平移，能否减轻对初始布局的依赖？** 复用表 2 的场地和目标，将随机布局与 VLM 布局分别设为起点。每组依次测试位置固定、每株可平移 0.5 米、每株可平移 2 米三种条件，移动后重做碰撞与步道净空检查。

固定每组可评估的场景总数，记录联合代价、冲突淘汰率、方向熵变化和留出视点的 SVF 误差。如果随机初始化组在小范围移动后显著追近，同时仍能保留既有布局的方向分布，就能进一步量化原方法的收益有多少来自初始种植点与步道的相对位置。

图 2 和图 12 截取自 Patryk Bartkowiak、Marcin Marlewski、Paweł Wójcik、Jae Joong Lee、Dominik L. Michels、Bedrich Benes、Sören Pirk 和 Wojciech Pałubicki 的 [GreenScapes 论文](https://arxiv.org/abs/2610.40007)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。中文图注为本笔记撰写。图 2b 的地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 提供。

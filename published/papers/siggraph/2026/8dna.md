---
title: '8DNA: 8D Neural Asset Light Transport by Distribution Learning'
authors:
- Liwen Wu
- Haolin Lu
- Bing Xu
- Miloš Hašan
- Ravi Ramamoorthi
institutions:
- University of California San Diego
- NVIDIA
conference: SIGGRAPH
year: 2026
track: Conference
category: Rendering
tags:
- Light Transport
- Neural Rendering
- Normalizing Flows
- Path Tracing
- Subsurface Scattering
- Importance Sampling
paper: https://cseweb.ucsd.edu/~ravir/liwensig26.pdf
project: https://research.nvidia.com/labs/rtr/publication/wu20268dna/
video: https://research.nvidia.com/labs/rtr/publication/wu20268dna/wu20268dna.mp4
doi: 10.1145/3799902.3811094
priority: 100
status: completed
summary: 8DNA 从路径追踪样本中学习光线穿过物体后的位置、方向和能量，让渲染器在更换近处光源后，仍能快速重现玉石内部的散射与阴影。
teaser: /figures/8dna/teaser.jpg
publish: true
public_figures:
- /figures/8dna/fig01.jpg
- /figures/8dna/fig07.png
- /figures/8dna/fig14.jpg
- /figures/8dna/teaser.jpg
---

# 8DNA: 8D Neural Asset Light Transport by Distribution Learning

## 一句话总结

8DNA 从路径追踪样本中学习光线穿过物体后的位置、方向和能量，让渲染器在更换近处光源后，仍能快速重现玉石内部的散射与阴影。

![玉玺的三种渲染结果。右上比较同等采样数下的噪声，右下比较背光处的重建误差。](/figures/8dna/fig01.jpg)

*图 1 · 注意右下方蓝框里的玉玺背面。远场模型把这里照得过亮，8DNA 保留了接近参考图的暗部。[原论文，第 1 页](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=1)*

## 研究背景

### 玉玺背面为什么会亮起来？

把一盏面光源移到玉玺旁边。沿同一个方向看去，玉玺正面的一点能看见灯，背面的一点可能只看见阴影。光从哪里进入玉石，会影响它最终以多大强度到达相机。

在物体边界上，一个位置需要两个坐标，一个方向也需要两个坐标。记相机侧的出射状态为 $o=(x_o,\omega_o)$，光源侧的入射状态为 $i=(x_i,\omega_i)$。两端合起来一共 **8 个自由度**。给定光照 $L_i$，渲染器要算的是

$$
L_o(o)=\iint F(o,i)\,L_i(i)\,\mathrm d x_i\,\mathrm d\omega_i .
$$

在远场假设下，$L_i$ 只随方向变化，可以提前把 $x_i$ 积分掉，留下 6 维函数。这样做省去了两个维度，也抹去了上述两点之间的差异。直接拟合 8 维函数同样困难，给定了入射位置和方向之后，一条随机路径恰好满足这两个条件的机会极小。[原文第 2 页，式 1–3](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=2)

## 方法

### 让路径自己提供训练样本

固定相机看到的一点和观察方向，向物体内部追踪一条路径。它可能经过折射、体散射和多次反射，最终从另一处离开。记下那里的位置、方向以及路径吞吐量 $\beta$。这样，每次成功穿出物体的路径都给出一个有用的训练样本。

```mermaid
flowchart LR
    A["追踪内部路径"] --> B["记录入射端和吞吐量"]
    B --> C["归一化流学习分布"]
    B --> D["MLP 预测反照率"]
    C --> E["在新光照下采样"]
    D --> E
```

逐个颜色通道看，光传输函数 $F$ 非负，因此可以把它拆成两个容易理解的量。

$$
F_\theta(o,i)=\alpha_\theta(o)\,p_\theta(i\mid o)
$$

- **能传出多少光？** 方向相关的反照率 $\alpha$ 等于物体在单位均匀照明下的响应。用同一批路径的平均吞吐量作为监督，训练一个小型多层感知机（MLP）。
- **光主要从哪里来？** 条件密度 $p$ 描述入射位置和方向。归一化流最小化加权负对数似然 $\mathbb{E}[-\beta\log p_\theta(i\mid o)]$。贡献大的路径对学习方向影响更大，俄罗斯轮盘赌提前终止的路径贡献为零。

这也解释了文中的“单样本”指什么。在图 3 的远场测试里，每个出射状态只采一条路径，分布学习的 MSE 为 0.0009，同样预算下直接回归为 0.0103。**一条路径对应一次训练查询**，整个物体仍需要大量查询。[原文第 3–4 页，式 4–8、图 3](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=4)

### 如何接回路径追踪器？

1. **给入射光线建立坐标。** 将入射光线延伸到轴对齐包围盒，在局部柱坐标中编码交点与方向，并对密度做雅可比修正。这样，复杂曲面上的入射状态可以交给同一种网络处理。
2. **先采位置，再采方向。** 四个串联的网络分别预测一维有理二次样条，按顺序生成四个入射坐标。在采得的位置上，渲染器把网络给出的方向分布与光源采样结合，做多重重要性采样（MIS）。
3. **单独计算尖锐高光。** 对于有光滑折射边界的物体，表面的一次反射可能非常集中。作者保留解析的直接散射项，将多次散射交给网络。训练时，仅发生一次散射就离开的路径对网络的贡献置零。

![8DNA 采样示意图。左侧黄色路径处理表面的直接散射，右侧绿色路径在包围盒上采样入射方向。](/figures/8dna/fig07.png)

*图 7 · 沿橙色箭头看，网络先在包围盒上选取入射位置，再在橙点处结合光源采样与网络预测的方向。下方两条黑色弧线表示渲染器会从直接散射和神经资产两条路径中随机选择一条继续追踪。[原论文，第 5 页](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=5)*

实现采用 Mitsuba 3 和 PyTorch。四个分布网络各有四层隐藏层，每层 128 个特征，每个颜色通道使用 32 个样条节点。训练用 Adam，批大小为 32,768，共 24 万步。[原文第 4–5 页，图 4–7](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=5)

## 实验结果

### 哪些场景值得预计算？

实验覆盖 10 个资产，图像分辨率为 800 × 800，使用 NVIDIA 3090。下表选取其中五个。误差以高采样率的路径追踪图为参照，耗时按每像素 128 个样本（spp）统计。两组数字来自不同的测量过程。

| 资产 | 远场误差 | 8DNA 误差 | 路径追踪耗时 | 8DNA 耗时 |
| --- | ---: | ---: | ---: | ---: |
| Milk · 牛奶 | 0.430 | 0.156 | 15.60 | 0.69 |
| Seal · 玉玺 | 0.065 | 0.057 | 2.04 | 0.55 |
| Cat · 彩色介质 | 0.162 | 0.009 | 1.28 | 0.57 |
| Fabric · 织物 | 3.379 | 2.541 | 4.49 | 0.93 |
| Teaset · 茶具 | 0.707 | 0.075 | 0.82 | 0.65 |

*误差为 100 × MSE，耗时单位为分钟，均越小越好。数据摘自[原文第 6 页，表 1–2](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=6)。*

**速度和精度的收益出现在不同地方。** 牛奶内部有大量散射，省去这些路径后，每帧节约约 15 分钟。茶具每帧只快了约 10 秒，但其镜面互反射对视角很敏感，8DNA 的重建误差约为远场模型的十分之一。

**低噪声也可能伴随明显偏差。** 表 2 用每种方法自己的高采样率图像估计方差。远场模型的结果可以很稳定，同时稳定地把背光面画得过亮。即使只看方差，8DNA 也有例外。织物在同为 128 spp 时，8DNA 的方差高于路径追踪，但单帧用时更短，固定时间内可以采更多样本。[原文第 7–9 页，图 9–11](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=8)

### 消融实验

取消直接散射分离后，表 4 的 100 × MSE 从 0.200 升至 0.365，渲染耗时只从 12.21 秒变为 12.17 秒。将网络宽度减半并把样条节点降到 16 个，耗时降至 7.16 秒，误差则升到 0.416。这组结果支持优先保留解析高光，再按速度预算选择网络规模。[原文第 9 页，表 4](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=9)

## 亮点与局限

**亮点**在于同一套分布既能描述物体内部的光传输，又能告诉渲染器如何采样。更换外部光照后，已经学到的散射规律仍可复用。体积资产的数据生成和优化合计平均耗时 2.23 小时，远场基线为 6.75 小时。[原文第 8 页，表 3](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=8)

**最直观的失效条件是场景中有新物体进入了资产凸包。** 图中挡板伸进龙身弯曲形成的空隙，截断了预计算时可以通过的光路。右图红箭头附近因此少了一片阴影。

![挡板进入龙模型的凸包后，左侧路径追踪捕捉到了遮挡，右侧的预计算模型漏掉阴影。](/figures/8dna/fig14.jpg)

*图 14 · 判断模型能否复用时，要检查整块凸包，即便表面网格之间没有碰撞。[原论文，第 10 页](https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=10)*

另外，位置采样还没有纳入 MIS，小光源可能带来较高方差。归一化流偏好平滑分布，极细的焦散和闪光也可能被抹平。

## 延伸思考

**把预计算时间算进去，多久能收回成本？** 以下是基于表 2、3 的估算。假设玉玺的预计算耗时等于体积资产均值，每帧采样预算固定为 128 spp，那么需要约 $2.23\times60/(2.04-0.55)\approx90$ 帧。这个估算只比较总耗时，尚未对齐图像质量，玉玺本身的训练时间也可能偏离均值。

一个值得验证的实验是固定感知误差阈值，逐步改变灯的位置和尺寸，记录各方法达到阈值所需的总时间。这样可以看出，一组反复调整灯光的镜头何时足以抵消训练成本，以及小光源何时会削弱收益。

---

封面与插图取自 Liwen Wu、Haolin Lu、Bing Xu、Miloš Hašan 和 Ravi Ramamoorthi 的 [8DNA 论文](https://doi.org/10.1145/3799902.3811094)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。封面为图 1 左侧面板，正文截取图 1、图 7 和图 14，中文图注为本笔记撰写。

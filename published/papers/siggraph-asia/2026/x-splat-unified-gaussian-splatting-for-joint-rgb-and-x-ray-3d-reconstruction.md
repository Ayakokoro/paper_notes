---
title: 'X-Splat: Unified Gaussian Splatting for Joint RGB and X-ray 3D Reconstruction'
authors:
- Wangze Xu
- Chu Zhou
- Mae Yamaguchi
- Linrui Dai
- I-Chao Shen
- Takashi Ijiri
- Imari Sato
conference: SIGGRAPH Asia
year: 2026
track: Conference
session: Applications of Gaussian Splatting
category: Rendering
tags:
- 3D Gaussian Splatting
- X-ray Tomography
- Cross-modal Registration
- Novel View Synthesis
- Depth Regularization
paper: https://arxiv.org/pdf/2610.23237
project: https://zezeaaa.github.io/X-Splat/
source: https://sa2026.conference-schedule.org/presentation/?id=papers_1167&sess=sess102
doi: 10.1145/3829340.3842177
status: completed
summary: X-Splat 让 RGB 和 X 射线共用一组高斯的几何参数，只给近表面图元分配外观属性，在两组数据上提高了 RGB 新视角画质，CT 重建精度与单独训练相近。
publish: true
public_figures:
- /figures/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction/fig02.png
- /figures/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction/fig04.png
---

# X-Splat: Unified Gaussian Splatting for Joint RGB and X-ray 3D Reconstruction

## 一句话总结

X-Splat 让 RGB 和 X 射线共用一组高斯的几何参数，只给近表面图元分配外观属性，在两组数据上提高了 RGB 新视角画质，CT 重建精度与单独训练相近。

## 研究背景

拍一只俄罗斯套娃，普通相机能看清外层的花纹，X 射线能穿过几层木壳。把两幅图叠在同一个视角下，外层轮廓能否对齐？更进一步，能否用扫描得到的壳体位置，帮助模型在没拍过的角度画好花纹？

InsideOut 分别训练两组高斯，再对齐两组图元。这里有个隐患。为了拟合一处高光，RGB 模型可能在表面前方放置悬浮的高斯。X 射线模型又会在内层木壳上放置大量图元。直接拿这些中心点做配准，很难保证两边对应的是同一层表面。X-Splat 先从两边各自提取外表面做配准，再让两种观测共同约束同一套几何。[第 2 页，引言](https://arxiv.org/pdf/2610.23237#page=2)

## 方法

### 一套几何如何产生两幅图？

输入是同一物体的多视角 RGB 图像、相机标定和 X 射线投影。每个高斯都有中心 $\mu_i$、旋转 $R_i$、尺度 $S_i$ 和 X 射线衰减密度 $\rho_i$。靠近外表面的子集 $\mathcal S$ 另有不透明度 $\alpha_i$ 和用球谐函数表示的视角相关颜色 $c_i$。几何参数共同决定两种投影中图元的位置与形状。[第 3–4 页，式 3–5](https://arxiv.org/pdf/2610.23237#page=3)

![X-Splat 从 X 射线初始化几何、对齐 RGB 相机，再用三种损失联合优化的流程。](/figures/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction/fig02.png)

*图 2 · 观察中间玩具枪上方的属性表。表面和内部都有蓝色密度项，紫色的外观项只分给表面。右下角的黄色相机提供独立视角，用来比较两种深度。[原论文，第 4 页](https://arxiv.org/pdf/2610.23237#page=4)*

渲染时，RGB 分支只访问 $\mathcal S$，按从近到远的顺序合成颜色。前一层越不透明，后一层的贡献越小。X 射线分支则在对数域累加整条射线上的衰减，沿途每一层木壳都有贡献。表面高斯参与两次投影，内部高斯只参与后者。[第 3 页，式 1–4](https://arxiv.org/pdf/2610.23237#page=3)

### 先找到外壳，再把颜色放上去

1. **重建密度。** 用锥束 CT 的 FDK 算法初始化，先训练 3,000 步，最小化 X 射线投影误差和三维总变分正则项。对粗重建体素化、二值化并做形态学闭运算，保留最大连通分量，用 Marching Cubes 提取网格。[第 5–6 页，式 10 与训练设置](https://arxiv.org/pdf/2610.23237#page=5) [第 15 页，算法 1](https://arxiv.org/pdf/2610.23237#page=15)
2. **对齐相机。** 从 CT 网格采样点云，用 MVSFormer 从 RGB 训练图像恢复可见表面。先用 PCA 匹配质心、主轴和尺度，再用允许缩放的点到点 ICP 细化。若 $T$ 把 RGB 世界坐标映到 CT 坐标，RGB 的世界到相机外参应改成 $E_k^{\mathrm{rgb}}T^{-1}$。[第 4 页，图 3、式 6](https://arxiv.org/pdf/2610.23237#page=4)
3. **分配外观。** 物体最长边归一化为 2。令 $d_i$ 为高斯中心到 CT 网格的距离，取 $d_i < 0.02$ 的图元进入 $\mathcal S$。颜色取自最近的 MVS 点，初始不透明度随距离衰减。[第 5 页，式 7–8](https://arxiv.org/pdf/2610.23237#page=5) [第 14 页，附录 B.3](https://arxiv.org/pdf/2610.23237#page=14)

$$
\alpha_i=0.5\exp\!\left(-\frac{d_i^2}{2\sigma^2}\right),\qquad \sigma=0.004
$$

### CT 深度如何约束花纹的位置？

第二阶段联合训练 12,000 步。每步各抽一个 RGB 视角和一个 X 射线视角计算图像误差，另从球面上的 180 个虚拟视角中抽一个，渲染两张深度图。$D_{\rm rgb}$ 用沿射线的深度替换颜色来合成，$D_{\rm ct}$ 由每 500 步更新一次的 CT 网格光栅化得到。[第 6 页，实验设置](https://arxiv.org/pdf/2610.23237#page=6) [第 14–15 页，附录 B.1、算法 1](https://arxiv.org/pdf/2610.23237#page=14)

$$
\mathcal L_{\rm geo} =
\mathbb E_{\mathbf r}\!\left[
\frac{1}{\overline D_{\rm ct}}
\sum_{a\in\{x,y\}}
e^{-|\nabla_a D_{\rm ct}|/\tau}
|\nabla_a D_{\rm rgb}|
\right]
$$

这里在有效前景像素上取均值，$\overline D_{\rm ct}$ 为前景平均深度，$\tau$ 取前景内 CT 深度梯度幅值的中位数。CT 深度在这项损失里停止反向传播。木壳平滑处，RGB 深度突然隆起会受罚。轮廓附近，CT 深度跳变使指数权重变小，允许 RGB 深度也出现跳变。**这个约束关心哪里可以出现深度边缘，绝对深度整体平移并不会改变它。** [第 5 页，式 9](https://arxiv.org/pdf/2610.23237#page=5)

两种图像误差等权，三维总变分和几何损失的权重各为 0.05。增密时分别统计位置梯度，X 射线可在整个体积内触发分裂，RGB 只在表面触发。某个图元的不透明度变低时，若密度仍高，就退出表面集合，继续参与 X 射线渲染。只有两者都低才剪掉它。[第 5–6 页，式 11–13](https://arxiv.org/pdf/2610.23237#page=5)

## 实验结果

InsideOut 有 4 个场景，Flower & Insect 有 2 朵花和 3 个昆虫标本。花的 RGB 图像由 Blender 渲染，其余使用照片。每四张留一张测试，RGB 指标只在前景内计算。所有 X 射线投影都由真值 CT 体通过 TIGRE 合成，主实验在整圈采样 50 个训练视角和 120 个测试视角，分辨率为 $512\times512$。[第 6 页，实验设置](https://arxiv.org/pdf/2610.23237#page=6) [第 13 页，表 6–7](https://arxiv.org/pdf/2610.23237#page=13)

### 多看一组 X 射线，RGB 能好多少？

下表是 InsideOut 四个场景的平均值。独立方案分别训练 FDK 初始化的 3DGS 和 X 射线模型，存储取两者之和。PSNR 的单位为 dB，投影和 CT 体分别衡量二维成像与三维密度的误差。[第 8 页，表 4](https://arxiv.org/pdf/2610.23237#page=8)

| 方法 | RGB PSNR ↑ | RGB LPIPS ↓ | 投影 PSNR ↑ | CT 体 PSNR ↑ | 存储 MB ↓ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 两个独立模型 | 31.20 | 0.0336 | 49.76 | 38.25 | 17.28 |
| X-Splat | 32.59 | 0.0293 | 49.81 | 38.16 | 12.79 |

RGB 提升 1.39 dB，存储减少约 26%，CT 体 PSNR 则低了 0.09 dB。若固定第一阶段的 CT 网格，仅用它给独立的 RGB 高斯提供深度先验，RGB 只到 31.26 dB。这个对照说明，固定深度先验很难复现联合训练的收益。单张 RTX A6000 上两阶段训练平均每个 InsideOut 场景用时 16 分钟，不含评测。[第 17 页，表 15](https://arxiv.org/pdf/2610.23237#page=17) [第 15 页，表 9](https://arxiv.org/pdf/2610.23237#page=15)

![套娃、头骨、郁金香和昆虫的 RGB 测试视角。五列依次为真值、两种初始化的 3DGS、复现的 InsideOut 和 X-Splat。](/figures/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction/fig04.png)

*图 4 · 比较第三行黄框里的花蕊。两种 3DGS 都把左侧花药的上半段抹进了花瓣，最右列能分辨它的轮廓。再看第一行，套娃上的小黑点仍有粘连。[原论文，第 7 页](https://arxiv.org/pdf/2610.23237#page=7)*

在 Flower & Insect 上，标准训练视角下，FDK 初始化的 3DGS 与 X-Splat 的平均 RGB PSNR 分别为 33.62 和 36.44 dB。保持 X 射线不变，每个场景只给 15 张 RGB 图时，两者为 28.79 和 32.95 dB，相差 4.16 dB。稀疏视角下洋桔梗的提升最大，达到 6.65 dB。[第 8 页，表 2](https://arxiv.org/pdf/2610.23237#page=8) [第 16 页，表 14](https://arxiv.org/pdf/2610.23237#page=16)

### 哪一步改善画质，哪一步节省空间？

表 5 是**逐项累积移除**的消融，应比较相邻行。[第 8–9 页，表 3、表 5 与消融分析](https://arxiv.org/pdf/2610.23237#page=8)

- 去掉 CT 深度项，RGB PSNR 从 32.59 降到 32.43 dB。
- 在此基础上给所有高斯分配外观，RGB 只再降 0.02 dB，存储却从 12.24 增至 31.19 MB。球谐系数占用的空间是限制外观分配的关键理由。
- 再换成 InsideOut 式配准，RGB 从 32.41 降至 31.50 dB。单独看配准，PCA 后接 ICP 的表面 Chamfer 距离为 0.0122，仅用 ICP 为 0.1453，越低越好。

## 亮点与局限

**最有说服力的结果是两种模态的收益不对称。** 当 X 射线训练角度只覆盖 120°、RGB 仍覆盖整圈，且使用完整扫描得到的配准时，未见角度的投影 PSNR 为 42.36 dB，单独训练的 R²-Gaussian 为 42.52 dB。照片能帮助观察物体表面，实验中却未能补足缺失角度的内部信息。[第 16 页，表 12](https://arxiv.org/pdf/2610.23237#page=16)

**作者指出的边界。** 表面着色假设难以处理玻璃、蜡和强次表面散射材料。严重模糊或噪声很强的扫描也可能破坏用于配准和初始化的几何。图 4 的 InsideOut† 为作者复现，能配准的公开视角较少，且省略了原方法的后续 X 射线细化，可能低估其原始表现。[第 10 页，局限](https://arxiv.org/pdf/2610.23237#page=10) [第 6 页，复现设置](https://arxiv.org/pdf/2610.23237#page=6) [第 15 页，附录 B.8](https://arxiv.org/pdf/2610.23237#page=15)

**复现时值得核对的一个数。** 按式 8 代入附录 B.3 的参数，在 $d_i$ 从内侧趋近 0.02 时，$\alpha_i$ 趋近 $0.5e^{-12.5}\approx1.86\times10^{-6}$，与附录写的 $10^{-3}$ 不一致。前者是按公式计算的结果，论文未说明实际实现如何处理这处差异。[第 5 页，式 8](https://arxiv.org/pdf/2610.23237#page=5) [第 14 页，附录 B.3](https://arxiv.org/pdf/2610.23237#page=14)

## 延伸思考

**花蕊恢复得更好，主要靠表面位置还是深度边缘？** 可以在两种花的 15 视角设置下固定相机、配准、初始高斯与训练步数，交叉切换两个条件，一是 RGB 梯度能否更新共享几何，二是是否打开式 9。用真值渲染标出花蕊和花瓣交界处，分别记录边界附近的轮廓偏差、花瓣内部的颜色误差和整株的 CT 体 PSNR。如果仅边界受益，就能进一步检验虚拟视角是否应优先采样细小遮挡区域。这是待验证的实验设想。

---

图 2 和图 4 截取自 Wangze Xu、Chu Zhou、Mae Yamaguchi、Linrui Dai、I-Chao Shen、Takashi Ijiri 和 Imari Sato 的 [X-Splat 论文](https://arxiv.org/pdf/2610.23237#page=1)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用，中文图注为本笔记撰写。

---
title: Inverse Rendering for Modeling with Line Primitives
authors:
- Kenji Tojo
- Ariel Shamir
- Nobuyuki Umetani
- Bernd Bickel
institutions:
- ETH Zürich
- Reichman University
- The University of Tokyo
conference: SIGGRAPH Asia
year: 2026
track: Journal
session: Differentiable and Inverse Rendering
category: Rendering
tags:
- Inverse Rendering
- Differentiable Rasterization
- Line Primitives
- Multi-View Reconstruction
- Anti-Aliasing
- Fiber Geometry
paper: https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf
project: https://kenji-tojo.github.io/sa26-line-primitives/
code: https://github.com/kenji-tojo/inverse-line-primitives
source: https://sa2026.conference-schedule.org/presentation/?id=papers_1485&sess=sess103
doi: 10.1145/3842527
status: completed
summary: 作者从多视图照片中优化不透明三维折线，用亚像素覆盖重现毛发与织物的柔和轮廓，在 Shelly 六个场景中取得比 3DGS 更低的平均 LPIPS，但模型占用更多内存。
publish: true
public_figures:
- /figures/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives/fig03.png
- /figures/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives/fig04.jpg
---

# Inverse Rendering for Modeling with Line Primitives

## 一句话总结

作者从多视图照片中优化不透明三维折线，用亚像素覆盖重现毛发与织物的柔和轮廓，在 Shelly 六个场景中取得比 3DGS 更低的平均 LPIPS，但模型占用更多内存。

## 研究背景

### 一根猫须为什么会被重建成虚线？

猫须横跨许多像素，宽度却可能不足一个像素。把它铺成很窄的三角形，像素中心有时落在三角形里，有时落在外面，连续的猫须就会断成几段。改用密集的点，有限的顶点又很难同时覆盖整只猫和细长的须。图 4 用相同顶点预算展示了这两个问题。[第 5 页，图 4](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=5)

3D Gaussian Splatting（3DGS）可以用半透明高斯拟合柔软的轮廓。若接下来要让一根毛发沿切向反光，或者让它在受力时弯曲，仍要知道局部朝向和相邻点的连接关系。传统毛发重建常先求平滑方向场，再沿方向生长发丝。杂乱交叠的纤维很难提供这样的方向场。[第 2–3 页，相关工作](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=3)

本文把这个问题拆成两步。**用三维折线表示纤维的走向，用像素内的覆盖比例表现半透明感。** 例如，一根完全不透明的线只挡住像素内一部分采样点，剩下的点仍能看见背景。滤波后，像素呈现介于线色和背景色之间的颜色。

## 方法

### 从照片到可渲染的折线

输入是多个视角的图像及相机位姿。输出包含三维顶点、连接顶点的边和顶点外观属性。作者只允许端点和内部点，每个顶点连接一条或两条边，折线没有分叉。每条边还有一个训练时使用的存在概率 $\alpha_e$。默认配置在顶点保存最高三阶球谐系数，用它计算与视角相关的颜色。[第 4 页，§4.1、式 6](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=4) [第 7 页，实验设置](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=7)

![左侧采集多视图图像并估计相机位姿，中间交替优化线段属性与连接关系，右侧显示逐步收敛的模型。](/figures/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives/fig03.png)

*图 3 · 绿色区域每次根据渲染误差移动顶点、调整颜色和边的存在概率。橙色区域周期性地删边、合并端点和拆分长边，右下角的放大图展示了最终的折线几何。[原论文，第 4 页](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=4)*

实际采集时，作者用同轴闪光灯和偏振滤镜减弱镜面反射，用 COLMAP 估计位姿，再用 NeuS2 提取粗表面。黑背景可能产生虚假表面，所以每个实拍场景都要手动对齐一个包围盒做裁剪。随后在距粗表面不超过 0.1 个场景单位的区域采样种子点，初始化互不连接的短线。较宽的采样区域给粗模型漏掉的毛发留出生长空间。[第 14 页，补充材料 A、B](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=14)

### 一次采样如何决定哪条线可见？

沿用 DiffSoup 的随机深度测试，训练时每条边抽取一个均匀随机数 $\tau_e$。当 $\alpha_e>\tau_e$ 时，这条边的片元参与深度测试。整条边共享同一次抽样，避免同一根线随机断开。设 $d_f$ 是片元 $f$ 的深度，$\alpha_f$ 继承自它所在的边。在一个采样点上，片元 $f$ 胜出的概率为

$$
p_f=\alpha_f\prod_{g\,:\,d_g<d_f}(1-\alpha_g).
$$

例如前后两条边的存在概率分别为 0.8 和 0.5，后边被看到的概率就是 $0.5\times(1-0.8)=0.1$。训练中偶尔能看见后边，就有机会比较两种遮挡结果。渲染新视角时，作者把阈值固定为 0.5，留下的线直接参与深度测试。[第 3–4 页，式 1–5](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=4) [第 7 页，实现细节](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=7)

### 为什么前向滤波与反向求导的范围不同？

前向在横纵分辨率各翻倍的网格上运行 Bresenham 算法，每根线宽一个子像素，无须估计实际半径。然后用标准差 0.5 像素、截断半径 1.5 像素的高斯核重建颜色，每个输出像素涉及 $6\times6$ 个子像素。反向传播时有两类问题。[第 5–6 页，图 5–6](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=6)

- **线应该移到哪里？** 把离散片元的水平和竖直边界当作微边缘（microedge），近似线移动造成的覆盖变化。位置和颜色都通过完整滤波器反传，光度损失为 $\mathcal L_{\mathrm{photo}}=0.8\mathcal L_{\mathrm{D\text{-}SSIM}}+0.2\mathcal L_1$。
- **这条边应该留下吗？** 用逐像素、单位权重的 $L_1$ 误差乘以可见性对数概率的梯度。滤波核外围的片元对颜色影响很小，用整像素的误差决定它们的去留容易引入噪声。因此作者只保留像素内部最近的 $2\times2$ 个采样点，再把同一条边上的梯度取平均。

令 $\mathcal N$ 表示滤波范围，$p_{\mathcal N}$ 表示范围内各采样结果的联合概率，后一种近似写成

$$
\nabla_{\alpha_e}\log p_{\mathcal N}
\;\approx\;
\sum_{f\in\mathcal N_{\mathrm{nearest}}}
\nabla_{\alpha_e}\log p_f .
$$

这里先把联合概率拆成独立项，再截去外围项。同一条边的片元实际共享随机数，独立性只是一种近似。沿边平均还能减少一端想保留、另一端想删除的冲突，把缩短线段的任务交给顶点移动。[第 6 页，式 9–12](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=6)

### 如何重排顶点预算？

每个场景独立优化 50,000 步，每步渲染一个视角。顶点位置用 VectorAdam，其余参数用 Adam。前 35,000 步每隔 100 步执行一次 **re-lining**，先删掉过短或存在概率过低的边，再合并相邻的折线端点，最后拆分长边，补回目标顶点数。初始存在概率为 0.1，从第 25,000 步起逐渐将剪枝的概率阈值提高到 0.5。Vulkan 负责光栅化，通过 PyTorch 算子参与优化。[第 6–7 页，§4.3](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=7)

## 实验结果

### 和 3DGS 比，哪些指标改善了？

作者在 Shelly 的 6 个合成场景上比较新视角渲染。工作站配备 i9-14900K、64 GB 内存和 RTX 4090（24 GB）。默认使用 200 万个顶点，每个场景优化约 45 分钟。3DGS 用 50 万个高斯，以接近线段方案的渲染速度。两者从同一粗表面附近采样初始化。AdaptiveShells 的数据引用自原作。[第 7 页，表 1](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=7) [第 14 页，基线设置](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=14)

| 方法 | PSNR ↑ | SSIM ↑ | LPIPS ↓ | 模型内存 ↓ |
| --- | ---: | ---: | ---: | ---: |
| DiffSoup | 30.63 | 0.920 | 0.112 | 68 MB |
| VolSurfs | 34.68 | 0.933 | 0.109 | 116 MB |
| AdaptiveShells | 36.02 | 0.954 | 0.079 | 未报告 |
| 3DGS | **37.73** | 0.960 | 0.057 | 118 MB |
| 本文折线 | 37.09 | **0.963** | **0.046** | 409 MB |

折线在 SSIM、LPIPS 上占优，PSNR 比 3DGS 低 0.64 dB，模型内存约为其 3.47 倍。图 8 还给出了速度与画质的取舍。3DGS 为 588 FPS，折线完整滤波为 628 FPS。折线关闭抗锯齿后达到 944 FPS，但 LPIPS 从 0.046 升至 0.081。只比较最快模式会掩盖毛发边缘的质量损失。[第 7 页，图 8](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=7)

### 线段的优势来自哪里？

![Kitten 同一视角的参考、点、三角形和线段重建，彩框内放大猫须以比较连续性。](/figures/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives/fig04.jpg)

*图 4 · 同为 200 万个顶点，蓝框里的猫须由稀疏小点组成，粉框里出现长短不一的断线。橙框中几根向左延伸的猫须接近参考图的连续弧线。图下数字只对应 Kitten 场景。[原论文，第 5 页](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=5)*

- **重连的贡献。** 六场景平均 LPIPS 从不更新拓扑的 0.065，降至用 MCMC 迁移图元的 0.051，再降至完整 re-lining 的 0.046。后两者共用可微渲染器，差异更能反映离散更新策略的影响。[第 10 页，表 2](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=10)
- **覆盖与滤波的贡献。** 关闭存在概率优化时平均 LPIPS 为 0.053，将高斯滤波改成同网格的盒式滤波时为 0.059。用面向相机的四边形替代线段，在标称 1 mm 和 0.2 mm 宽度下分别为 0.111 和 0.178。各场景独立归一化，这两个宽度不能直接解释为实物毛发直径。[第 10–11 页，表 3–4](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=11)
- **实拍证据的范围。** Fuzzy 的 8 个场景各有 108–173 个视角，去畸变后按宽高各缩小到四分之一进行优化。图 10 每个物体展示的两幅图都来自参与优化的视角，可以检查纤维的外观与走向，无法据此量化实拍新视角误差。[第 8–9 页，图 10](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=9) [第 14 页，表 A1](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=14)

## 亮点与局限

**能把重建结果接到哪些流程？** 折线有可查询的切向，也能导出为固定半径的圆柱做离线路径追踪。作者还用近邻关系为折线补充连接，令 $K=6$，在 GPU 上模拟 200 万个顶点的质点弹簧系统，每帧约 55 ms。这个时间衡量的是模拟，不能套用前面的光栅化帧率。[第 3 页，图 2](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=3) [第 9 页，Applications](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=9)

**作者报告的反例。** Woolly 的大面积圆壳让线段难以铺满。同样 200 万个顶点，三角形 LPIPS 为 0.066，折线为 0.084。放大平坦区域能看到折线之间漏出的背景。实拍中，纯黑背景假设还会让模型把布料上的黑字解释成孔洞。严重遮挡下，纤维内部的真实方向和连接关系仍难恢复。[第 11 页，表 4、图 14、§6](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf#page=11)

**阅读判断。** 图 4 支持的是猫须在投影上更连续。多条首尾靠近的线，可能从训练相机看起来像同一根长须。若目标是梳理、碰撞或弯曲仿真，还需验证端点连接和受力后的运动，图像指标无法单独回答这些问题。

## 延伸思考

### 换一个背景，能否区分黑色纤维和真正的孔洞？

可用几何已知的合成纺织物做对照，在同一块布上分别设置黑色印花和贯穿孔。固定光照、相机集合、训练图像总数和顶点预算，一组使用全黑背景，另一组给一半视角换成已知的明亮背景，前向渲染时也使用对应背景色。留出一组全新视角，在第三种背景上测试。分别统计黑色印花区域错误透出的背景比例、真孔洞被填满的比例和轮廓带 LPIPS。若前两项同时下降，才能说明多背景监督帮助区分了颜色与覆盖。

---

图 3、图 4 截取自 Kenji Tojo、Ariel Shamir、Nobuyuki Umetani 和 Bernd Bickel 的[原论文](https://doi.org/10.1145/3842527)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。中文图注由本笔记撰写。

# SIGGRAPH Asia 2026 论文导读

2026 年 12 月 1–4 日，吉隆坡 · 截至 2026 年 12 月 17 日整理

按 DOI 汇总了 322 篇技术论文，其中会议轨道 228 篇、期刊轨道 94 篇。下方每篇都有一句中文导读。8 篇标为「精读」的条目另有六节笔记，收录 14 张原图。两相流论文的插图请通过图注链接查看。另有 314 篇依据摘要整理，未逐篇核对实验数据。

**如果只读三篇**，建议按 [线图元逆渲染](../papers/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives.md)、[X-Splat](../papers/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction.md)、[Dirichlet Splatting](../papers/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems.md) 的顺序。先看如何用几何表示细丝，再看同一场景的不同观测需要共享哪些参数，最后看传感器的相位信息如何改变整个优化问题。

[最佳论文](#五篇最佳论文) · [研究问题](#三条值得追的研究问题) · [按方向跳转到 322 篇导读](#按方向浏览)

## 五篇最佳论文

[官方获奖名单](https://asia.siggraph.org/2026/for-the-press/press-releases/sa26-pr2/) 包含五篇。[现场专场](https://sa2026.conference-schedule.org/session/?sess=sess157) 只有四篇，NanoVDB 的报告延至 2027 年，仍计入本届期刊论文。

| 论文与阅读入口 | 关键问题 | 值得核对的证据 |
| --- | --- | --- |
| [Dirichlet Splatting](../papers/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems.md) | 如何利用相干回波的旁瓣，同时避免优化卡在旁瓣上？ | [第 11 页消融](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf#page=11)固定五个反射点，换核和换求解器分别测试。Dirichlet 配 AdamW 为 0/10 次成功，配 DSFW 为 10/10。 |
| [Efficient Open-Boundary Poisson Solves](../papers/siggraph-asia/2026/efficient-open-boundary-poisson-solves.md) | 如何让有限网格内的流体感受到无限外域？ | [原论文](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf)表 1 对比不同的边界更新。看边界更新次数时，还要算上每轮内域求解和积分的成本。 |
| [两相不混溶流体模拟](../papers/siggraph-asia/2026/a-unified-multi-scale-method-for-simulating-two-phase-immiscible-flows.md) | 怎样让瀑布从连贯水幕过渡到飞散水滴？ | [原论文](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf)图 6 描述界面附近怎样分类，图 16 对比不同求解器。重点看连续水面和稀疏水雾能否同时保住。 |
| [NanoVDB 动态 GPU 网格](../papers/siggraph-asia/2026/dynamic-gpu-voxel-grids-and-voxel-sequential-processing-in-nanovdb.md) | 怎样把稀疏网格维护与体素计算分开加速？ | [作者版](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf)的 2 ms 衡量拓扑膨胀，不能当作端到端仿真时间。WENO5 单次迭代吞吐量的最高增益为 1.98 倍。 |
| [SODF-Hair](https://doi.org/10.1145/3842588) | 同一小块空间里有多束交叉的头发，单一方向会把它们平均到错误的方向。 | [官方摘要](https://sa2026.conference-schedule.org/presentation/?id=papers_2802&sess=sess157)先以定向高斯拟合可见外壳，再以整流流补全内部球面方向分布，最后搜索并连接发丝。仅核对摘要。 |

## 三条值得追的研究问题

### 图元该跟着几何还是跟着观测走？

[线图元](../papers/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives.md)直接表达细长轮廓，在论文的六个 Shelly 场景里平均 LPIPS 优于 3DGS，同时增加了内存成本。[X-Splat](../papers/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction.md)让 RGB 和 X 射线共享空间几何，将外观参数集中在表面。[Dirichlet Splatting](../papers/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems.md)进一步把核函数约束为测量系统的点响应，直接拟合复信号。三者的任务和指标不同，不宜做跨论文分数排名。

**可做的实验**是给同一组毛发或纤维生成多尺度视图，在相同显存与渲染时间下比较折线和各向异性高斯，分开统计丝状边界误差、遮挡区误差和新视角闪烁。这样能判断优势来自几何先验，还是更多可用参数。

### 光传输的预算该花在采样、表示还是去噪？

- [Diffusion Restore](https://doi.org/10.1145/3829340.3842151)用带动量的采样过程减少光路的局部折返。[Geometric Antithetic Sampling](https://doi.org/10.1145/3829340.3842310)构造负相关的路径对，专门压低调制光照带来的高频方差。
- [Gaussian Light Transport](https://doi.org/10.1145/3829340.3842373)在高维空间里表示光传输解。[OctaOctree](https://doi.org/10.1145/3829340.3842363)给空间树的节点配方向贴图，目标是实时呈现光泽反射。对两者要分别计入离线代价、静态场景假设和显存。
- [Tabula Rasa](https://doi.org/10.1145/3829340.3842317)让蒙特卡洛估计的噪声方差和帧间相关性可控。[Spectral Rendering Without a Spectral Renderer](https://doi.org/10.1145/3842506)则把光谱信息映射到现有 RGB 渲染流程，值得从兼容性的角度读。

**可做的实验**是在相同帧时间内改变采样策略和时间相关性，记录静帧误差、运动闪烁和时域降噪后的拖影。单帧 PSNR 无法回答后一类问题。以上六篇均为摘要导读。

### 生成模型适合放在哪个环节？

[GreenScapes](../papers/siggraph-asia/2026/greenscapes-optimized-vegetation-configurations-in-cities.md)让视觉语言模型先布置植被，再用显式环境目标调节树种和尺度。[Many-Videos Browsing](../papers/siggraph-asia/2026/many-videos-browsing-interactive-visualization-of-generated-video-collections.md)把同一首帧生成的大量候选变成可浏览的轨迹，用户研究里，罕见动作的检索受益更明显。[Video Numerical Continuation](https://doi.org/10.1145/3829340.3842219)用视频模型生成从初值到目标的中间图像，给逆渲染安排渐进目标，后者只核对了摘要。

**可做的实验**是把生成候选的时间、筛选时间和最后优化的时间放在同一张表里。固定总时长，再比较一次直接求解、生成后筛选、生成中间目标再求解三条路线。只有把离线成本算进去，才能判断哪个阶段最值得引入生成模型。

## 目录口径与使用方法

- 以 [Conference Papers](https://doi.org/10.1145/3829340) 和 [ACM TOG 第 45 卷第 6 期](https://dl.acm.org/toc/tog/2026/45/6) 的 Crossref 元数据为准，排除了 3 条勘误和 1 篇社论。会议议程包含其他期次的展示论文，不能直接用报告数替代发表数。
- 场次参考[官方日程](https://sa2026.conference-schedule.org/)、[Jiong Chen 的场次与 DOI 对照](https://jiongchen.github.io/siggraph-asia-2026-technical-papers/)和 [I-Chao Shen 的日程整理](https://jdily.github.io/sa2026-papers-schedule/)。主题按题名和场次分配一个主类，跨方向的划分带有主观性。
- 摘要经[公开题录数据集](https://huggingface.co/datasets/ai-conferences/SIGGRAPHAsia2026)用 DOI 关联，8 条缺失摘要改读对应的 arXiv 预印本。作者版可能和正式出版版不同。每行都提供 DOI 和笔记入口。
- 在[论文库](../index.md)选择 SIGGRAPH Asia 和 2026，搜索中文关键词、作者或 DOI。搜索 **Best Paper** 或 **Honorable Mention** 可分别查看获奖条目。

## 按方向浏览

| 主方向 | Conference | Journal | 合计 | 全文精读 |
| --- | ---: | ---: | ---: | ---: |
| [渲染与光传输](#渲染与光传输-47-篇) | 33 | 14 | 47 | 4 |
| [材质与外观](#材质与外观-19-篇) | 14 | 5 | 19 | 0 |
| [物理模拟](#物理模拟-24-篇) | 12 | 12 | 24 | 2 |
| [几何建模与三维重建](#几何建模与三维重建-87-篇) | 57 | 30 | 87 | 1 |
| [计算成像与图像视频生成](#计算成像与图像视频生成-73-篇) | 56 | 17 | 73 | 0 |
| [动画与角色控制](#动画与角色控制-52-篇) | 41 | 11 | 52 | 0 |
| [交互与感知](#交互与感知-12-篇) | 9 | 3 | 12 | 1 |
| [制造与设计](#制造与设计-8-篇) | 6 | 2 | 8 | 0 |
| 合计 | 228 | 94 | 322 | 8 |

## 渲染与光传输（47 篇）

[返回方向索引](#按方向浏览)

### [Dirichlet Splatting: Differentiable Rendering for Wave-Based Inverse Problems](https://doi.org/10.1145/3842559)

Journal · **Best Paper** · [精读](../papers/siggraph-asia/2026/dirichlet-splatting-differentiable-rendering-for-wave-based-inverse-problems.md) · [PDF](https://dirichlet.xingyuchen.me/static/pdf/Dirichlet_Splatting.pdf)

Dirichlet Splatting 用有限长度傅里叶变换的精确点响应绘制相干回波，再从残差里寻找遗漏的反射面，缓解了从随机位置反推几何时容易卡在旁瓣的问题。

### [Dynamic GPU Voxel Grids and Voxel-sequential Processing in NanoVDB](https://doi.org/10.1145/3842564)

Journal · **Best Paper** · [精读](../papers/siggraph-asia/2026/dynamic-gpu-voxel-grids-and-voxel-sequential-processing-in-nanovdb.md) · [PDF](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf)

NanoVDB 用位掩码批量重建稀疏网格，再按活跃体素的连续编号分配 GPU 线程，在火焰窄带测试中用 2 毫秒完成 5.67 亿活跃体素的拓扑膨胀，WENO5 单次迭代吞吐量最高提升至原来的 1.98 倍。

### [ControlGS: Conditioning Neural Gaussians for Downstream-Processing–Aware XR Rendering](https://doi.org/10.1145/3829340.3842281)

Conference · [条目](../papers/siggraph-asia/2026/controlgs-conditioning-neural-gaussians-for-downstream-processingaware-xr-rendering.md) · [PDF](https://arxiv.org/pdf/2609.32038)

ControlGS 把图像后处理和显示光路纳入训练目标，运行时按设备处理参数动态生成高斯，让头显用户实际看到的画面更清晰。

### [Differentiable Rendering for Specular Materials via Projected Specular Manifolds](https://doi.org/10.1145/3842514)

Journal · [条目](../papers/siggraph-asia/2026/differentiable-rendering-for-specular-materials-via-projected-specular-manifolds.md)

把理想反射或折射路径形成的流形投影到镜面上，再将边界积分改写为面内积分，无需精确定位不连续曲线就能计算渲染梯度。

### [Diffusion Restore: Interactive Markov Chain Monte Carlo Light Transport](https://doi.org/10.1145/3829340.3842151)

Conference · [条目](../papers/siggraph-asia/2026/diffusion-restore-interactive-markov-chain-monte-carlo-light-transport.md) · [PDF](https://arxiv.org/pdf/2605.08916)

为减少光路采样时的反复折返，Diffusion Restore 给扩散过程加入动量并省去 Metropolis 校正，在相同时间或样本数下都降低了渲染误差。

### [DynOLAT: OLAT Video Prediction for Controllable Dynamic Full-Body Relighting](https://doi.org/10.1145/3842500)

Journal · [条目](../papers/siggraph-asia/2026/dynolat-olat-video-prediction-for-controllable-dynamic-full-body-relighting.md) · [PDF](https://arxiv.org/pdf/2611.11210)

DynOLAT 从均匀照明的人体视频预测各个单光源下的画面，再按环境贴图加权合成，让运动中的阴影和高光跟随灯光方向与强度。

### [FocalGS: Adaptive Focal 3D Gaussian Splatting for Continuous Zoom Rendering](https://doi.org/10.1145/3829340.3842186)

Conference · [条目](../papers/siggraph-asia/2026/focalgs-adaptive-focal-3d-gaussian-splatting-for-continuous-zoom-rendering.md)

FocalGS 用连续焦距控制三维高斯，结合薄透镜模型把散焦模糊计入投影协方差，避免将模糊误当成几何，同时支持自由视角和连续变焦。

### [FreeME: Target-Buffer-Free Mobile Extrapolation for Rendered Frames](https://doi.org/10.1145/3829340.3842195)

Conference · [条目](../papers/siggraph-asia/2026/freeme-target-buffer-free-mobile-extrapolation-for-rendered-frames.md)

FreeME 用光流和动态掩码预测移动区域，用相机矩阵重投影缓存中的静止像素，让移动设备无需额外的运动矢量或几何缓冲就能预测下一帧。

### [Gameleon: Gaussianizing Point Clouds for On-Demand 4D Performance](https://doi.org/10.1145/3829340.3842343)

Conference · [条目](../papers/siggraph-asia/2026/gameleon-gaussianizing-point-clouds-for-on-demand-4d-performance.md)

Gameleon 把点云几何和颜色压缩成可直接解码为高斯的渲染特征，省去逐点重建，轻量版在 RTX 4090 上实现每秒 25.6 帧。

### [Gaussian Light Transport](https://doi.org/10.1145/3829340.3842373)

Conference · [条目](../papers/siggraph-asia/2026/gaussian-light-transport.md) · [PDF](https://arxiv.org/pdf/2609.11430)

用十三维高斯编码位置、方向、法线和材质，直接最小化渲染方程残差来求解全场景光照，再剔除贡献很小的高斯，实现毫秒级渲染。

### [Geometric Antithetic Sampling for Rendering Spatiotemporally Modulated Light](https://doi.org/10.1145/3829340.3842310)

Conference · [条目](../papers/siggraph-asia/2026/geometric-antithetic-sampling-for-rendering-spatiotemporally-modulated-light.md)

为每条光路寻找几何尽量相似、调制相位相反的配对路径，利用负相关抵消高频波动，降低连续波飞行时间和结构光渲染的方差。

### [Grounding Gaussian Splatting Geometry with Stochastic Solids](https://doi.org/10.1145/3829340.3842166)

Conference · [条目](../papers/siggraph-asia/2026/grounding-gaussian-splatting-geometry-with-stochastic-solids.md)

把每个三维高斯视为随机的不透明实体，通过与原有投影渲染等价的连续占据函数平滑透射率曲线，改善多视角深度与表面重建。

### [GS-PI: An Optimization-Decoupled Appearance Decomposition Approach for Generating PBR Gaussian Assets](https://doi.org/10.1145/3829340.3842264)

Conference · [条目](../papers/siggraph-asia/2026/gs-pi-an-optimization-decoupled-appearance-decomposition-approach-for-generating-pbr-gauss.md) · [PDF](https://arxiv.org/pdf/2609.19907)

GS-PI 从已有高斯模型提取点云，用多视角条件引导扩散生成物理材质，再蒸馏回高斯表示，减少高光残留在固有色中的现象，让资产可以重新打光。

### [Image-Space Russian Roulette for Monte Carlo Rendering](https://doi.org/10.1145/3829340.3842204)

Conference · [条目](../papers/siggraph-asia/2026/image-space-russian-roulette-for-monte-carlo-rendering.md)

图像空间俄罗斯轮盘法复用邻近像素的相关样本，估计整条光路的终止概率和替代贡献，在追踪前就能跳过部分光路，同时保持蒙特卡洛估计无偏。

### [InfiniSplat: Implicit Gaussian Decoding for Large-Baseline Monocular View Synthesis](https://doi.org/10.1145/3842585)

Journal · [条目](../papers/siggraph-asia/2026/infinisplat-implicit-gaussian-decoding-for-large-baseline-monocular-view-synthesis.md) · [PDF](https://arxiv.org/pdf/2608.02437)

InfiniSplat 依照单张照片的局部深度结构选取采样点，再查询图像特征预测高斯属性，让视角大幅移动时的物体表面更连贯。

### [Inverse Rendering for Modeling with Line Primitives](https://doi.org/10.1145/3842527)

Journal · [精读](../papers/siggraph-asia/2026/inverse-rendering-for-modeling-with-line-primitives.md) · [PDF](https://kenji-tojo.github.io/sa26-line-primitives/resources/sa26_lines_paper.pdf)

作者从多视图照片中优化不透明三维折线，用亚像素覆盖重现毛发与织物的柔和轮廓，在 Shelly 六个场景中取得比 3DGS 更低的平均 LPIPS，但模型占用更多内存。

### [JointLight: Human-Centric Video Relighting with Asynchronous RGB-Irradiance Joint Modeling](https://doi.org/10.1145/3829340.3842252)

Conference · [条目](../papers/siggraph-asia/2026/jointlight-human-centric-video-relighting-with-asynchronous-rgb-irradiance-joint-modeling.md) · [PDF](https://arxiv.org/pdf/2610.29780)

JointLight 让人物视频和辐照度图按不同时间表联合去噪，利用噪声削弱路径追踪产生的高频瑕疵，同时保留控制重光照所需的低频信息。

### [LiveLight: Real-time Streaming Video Relighting with Interactive Control](https://doi.org/10.1145/3842529)

Journal · [条目](../papers/siggraph-asia/2026/livelight-real-time-streaming-video-relighting-with-interactive-control.md) · [PDF](https://arxiv.org/pdf/2608.01771)

LiveLight 用多平面辐照度图传递三维灯光信息，让不同去噪进度的视频片段在滑动窗口中接续生成，支持边播放边调整打光。

### [Log-linear Kernel Cluster Distillation for Lightweight Neural Monte Carlo Denoising](https://doi.org/10.1145/3829340.3842233)

Conference · [条目](../papers/siggraph-asia/2026/log-linear-kernel-cluster-distillation-for-lightweight-neural-monte-carlo-denoising.md)

将教师网络的逐像素降噪核聚成典型模式，轻量学生网络只预测混合比例和残差，就能在蒙特卡洛图像质量相近时缩短 60.7% 的运行时间。

### [LUMEN: Geometry-Guided Diffusion Model for Spatially-Varying HDR Illumination Estimation](https://doi.org/10.1145/3829340.3842306)

Conference · [条目](../papers/siggraph-asia/2026/lumen-geometry-guided-diffusion-model-for-spatially-varying-hdr-illumination-estimation.md) · [PDF](https://arxiv.org/pdf/2611.01823)

LUMEN 先重建粗略场景，在指定位置渲染出局部可见的环境贴图，再融合多视角特征，以扩散模型补全随位置变化的 HDR 光照。

### [Macrofacet Theory for Gaussian Process Statistical Surfaces](https://doi.org/10.1145/3842571)

Journal · [条目](../papers/siggraph-asia/2026/macrofacet-theory-for-gaussian-process-statistical-surfaces.md) · [PDF](https://arxiv.org/pdf/2603.00280)

把微表面模型扩展到宏观尺度，纳入沿几何法线方向的相关性，将高斯过程描述的随机曲面转成参与介质，省去逐次生成具体表面的开销。

### [Metric-Aware 3DGS Pruning via Differentiable Parameter Editing](https://doi.org/10.1145/3829340.3842263)

Conference · [条目](../papers/siggraph-asia/2026/metric-aware-3dgs-pruning-via-differentiable-parameter-editing.md)

把删除高斯视作参数空间中的连续位移，用随机投影近似雅可比矩阵，就能按像素误差或感知指标预估画质损失，挑选适合裁剪的高斯。

### [OceanXL: Large-scale Underwater 3D Gaussian Splatting via Block Partitioning and Adaptive Pruning](https://doi.org/10.1145/3829340.3842316)

Conference · [条目](../papers/siggraph-asia/2026/oceanxl-large-scale-underwater-3d-gaussian-splatting-via-block-partitioning-and-adaptive-p.md) · [PDF](https://arxiv.org/pdf/2609.29985)

OceanXL 将大范围水下场景划成空间连续的区块分别优化，再按水下成像特点自适应删减冗余高斯，降低三维重建和渲染开销。

### [OctaOctree Neural Radiosity for Real-time Glossy Material Rendering in Static Scenes](https://doi.org/10.1145/3829340.3842363)

Conference · [条目](../papers/siggraph-asia/2026/octaoctree-neural-radiosity-for-real-time-glossy-material-rendering-in-static-scenes.md) · [PDF](https://arxiv.org/pdf/2606.08469)

OctaOctree 为自适应八叉树的每个节点配置八面体方向贴图，同时记录局部光照和跨位置共享的方向变化，在静态场景中实时呈现光泽反射。

### [OMEGA-Avatar: One-shot Modeling of 360° Gaussian Avatars](https://doi.org/10.1145/3829340.3842298)

Conference · [条目](../papers/siggraph-asia/2026/omega-avatar-one-shot-modeling-of-360-gaussian-avatars.md) · [PDF](https://arxiv.org/pdf/2602.11693)

OMEGA-Avatar 以多视角法线修正头发几何，并把可见特征融合到统一 UV 空间，从单张照片直接生成可驱动的完整头部。

### [Path-Traced Inverse Rendering with Global Illumination in 3D Gaussian Fields](https://doi.org/10.1145/3842545)

Journal · [条目](../papers/siggraph-asia/2026/path-traced-inverse-rendering-with-global-illumination-in-3d-gaussian-fields.md) · [PDF](https://arxiv.org/pdf/2606.09606)

在重叠的三维高斯中追踪多次反弹的光路，再沿相同路径回放梯度，联合估计材质与环境光，让阴影和间接反射也参与逆渲染。

### [Pixel-Light Attention for Neural Many-Light Importance Sampling](https://doi.org/10.1145/3842511)

Journal · [条目](../papers/siggraph-asia/2026/pixel-light-attention-for-neural-many-light-importance-sampling.md)

在光源树的每次分叉处，用像素特征与含方向信息的光源特征做点积，边渲染边学习采样概率，降低多光源场景的估计误差。

### [PN-GS: Taming Wide-Parallax Gaussian Splatting via Bi-Level Pose-Gaussian Nested Optimization](https://doi.org/10.1145/3829340.3842297)

Conference · [条目](../papers/siggraph-asia/2026/pn-gs-taming-wide-parallax-gaussian-splatting-via-bi-level-pose-gaussian-nested-optimizati.md)

PN-GS 把相机位姿修正嵌入高斯优化，减少大视差下高斯为迎合错位图像而扭曲几何的问题，再用价值函数惩罚降低求解内存开销。

### [PureLight: Learning Complex Luminaires with Light Tracing](https://doi.org/10.1145/3829340.3842314)

Conference · [条目](../papers/siggraph-asia/2026/purelight-learning-complex-luminaires-with-light-tracing.md) · [PDF](https://arxiv.org/pdf/2606.04319)

PureLight 从光源向外追踪光路，用归一化流学习复杂灯具出射面的辐亮度分布，再蒸馏成小网络，方便低采样渲染多层镜面灯罩。

### [Real-Time Neural Hair G-Buffer Anti-Aliasing](https://doi.org/10.1145/3829340.3842162)

Conference · [条目](../papers/siggraph-asia/2026/real-time-neural-hair-g-buffer-anti-aliasing.md) · [PDF](https://arxiv.org/pdf/2605.17557)

面对发丝光栅化采样不足，轻量网络结合空间重建和时间累积恢复像素覆盖率与切向，再沿切向补全位置，供实时延迟着色使用。

### [Regression multi-mipmaps for tessellation-free displacement ray tracing](https://doi.org/10.1145/3829340.3842351)

Conference · [条目](../papers/siggraph-asia/2026/regression-multi-mipmaps-for-tessellation-free-displacement-ray-tracing.md)

将光线与位移曲面的求交转化为一维求根，用多尺度纹理记录局部位移的仿射回归界限，无需预先细分网格也能加速路径追踪。

### [Relightable Gaussian Splatting for Virtual Production Using Image-Based Illumination](https://doi.org/10.1145/3829340.3842200)

Conference · [条目](../papers/siggraph-asia/2026/relightable-gaussian-splatting-for-virtual-production-using-image-based-illumination.md) · [PDF](https://arxiv.org/pdf/2605.09024)

虚拟片场的 LED 墙既是背景也是光源，作者让三维高斯直接采样背景纹理，学习各处的光照响应，使后期更换背景时反射和折射也随之变化。

### [RelightFormer: Feed-forward Generative Transformer for Multiview Object Relighting](https://doi.org/10.1145/3829340.3842292)

Conference · [条目](../papers/siggraph-asia/2026/relightformer-feed-forward-generative-transformer-for-multiview-object-relighting.md) · [PDF](https://arxiv.org/pdf/2609.07414)

RelightFormer 把目标环境贴图注入视频模型，并用不受视图顺序影响的位置编码综合多张照片，无需显式分解材质即可为物体重新打光。

### [Reparametrizing 3D Gaussian Splatting for Real-Time Palette-based Color and Luminance Editing](https://doi.org/10.1145/3829340.3842202)

Conference · [条目](../papers/siggraph-asia/2026/reparametrizing-3d-gaussian-splatting-for-real-time-palette-based-color-and-luminance-edit.md) · [PDF](https://arxiv.org/pdf/2609.03897)

把预训练 3DGS 的球谐系数改写为随视角变化的调色板权重，在图像空间约束颜色混合，让用户分别调整色彩和亮度，减少调色时的串色。

### [SkyAnchor: Updating Metric-Scale Aerial 3D Gaussian Scenes from Unposed Ground-View Sequences](https://doi.org/10.1145/3829340.3842199)

Conference · [条目](../papers/siggraph-asia/2026/skyanchor-updating-metric-scale-aerial-3d-gaussian-scenes-from-unposed-ground-view-sequenc.md) · [PDF](https://arxiv.org/pdf/2609.13903)

SkyAnchor 用已有航拍模型给街景短片段建立尺度锚点，约束整条地面相机轨迹，再保留航拍结构并添加近地细节，减少长距离配准漂移。

### [Snapshot Polarimetric Display Inverse Rendering](https://doi.org/10.1145/3842531)

Journal · [条目](../papers/siggraph-asia/2026/snapshot-polarimetric-display-inverse-rendering.md) · [PDF](https://arxiv.org/pdf/2605.24915)

让液晶屏显示带线偏振的彩色二值图案，用加装四分之一波片的偏振相机拍一张照片，即可估计表面法线、反照率、粗糙度和金属度。

### [Spectral Rendering Without a Spectral Renderer: Learned Spectral Codes for RGB Pipelines](https://doi.org/10.1145/3842506)

Journal · [条目](../papers/siggraph-asia/2026/spectral-rendering-without-a-spectral-renderer-learned-spectral-codes-for-rgb-pipelines.md) · [PDF](https://arxiv.org/pdf/2602.18741)

把光谱压缩成可打包为 RGB 三元组的编码，让现有渲染器运行两遍，就能近似还原彩色玻璃和金属在不同光源下的光谱效果。

### [Stealthy Blue Noise](https://doi.org/10.1145/3842562)

Journal · [条目](../papers/siggraph-asia/2026/stealthy-blue-noise.md)

通过梯度下降抑制点集的低频密度起伏，同时测量邻接方向的有序程度，在均匀铺点和避免规则纹样之间寻找适合蓝噪声采样的平衡。

### [Structure-Aware Gaussian Representation for Interactive Fluid Rendering](https://doi.org/10.1145/3829340.3842255)

Conference · [条目](../papers/siggraph-asia/2026/structure-aware-gaussian-representation-for-interactive-fluid-rendering.md)

通过流体粒子的局部结构生成描述液面的高斯，再在同一组高斯上预测泡沫属性，让泡沫随流场移动并贴合不断变化的液面，实现交互式渲染。

### [SwitchSplat: Learning Discrete Object States from Casually Captured Scenes](https://doi.org/10.1145/3829340.3842325)

Conference · [条目](../papers/siggraph-asia/2026/switchsplat-learning-discrete-object-states-from-casually-captured-scenes.md) · [PDF](https://arxiv.org/pdf/2610.24812)

SwitchSplat 从随手拍摄的视频中分离静态背景和各物体的两种状态，允许用户自由组合门窗开合等拍摄时未曾同时出现的配置。

### [Tabula Rasa: Monte Carlo estimation of unit-variance noise with controlled spatio-temporal correlation](https://doi.org/10.1145/3829340.3842317)

Conference · [条目](../papers/siggraph-asia/2026/tabula-rasa-monte-carlo-estimation-of-unit-variance-noise-with-controlled-spatio-temporal.md) · [PDF](https://arxiv.org/pdf/2610.11653)

Tabula Rasa 借用数据库中的数据摘要算法，以蒙特卡洛方法同时估计像素值与方差，生成方差稳定、帧间相关程度可调的高斯噪声。

### [Tile-based Frame Extrapolation](https://doi.org/10.1145/3829340.3842212)

Conference · [条目](../papers/siggraph-asia/2026/tile-based-frame-extrapolation.md)

为降低高分辨率帧外推的开销，先按几何掩码选择图像变形方式，再只对可能出现瑕疵的图块运行修复网络，并对滞后的阴影局部重新着色。

### [Video Numerical Continuation for Differentiable Inverse Rendering](https://doi.org/10.1145/3829340.3842219)

Conference · [条目](../papers/siggraph-asia/2026/video-numerical-continuation-for-differentiable-inverse-rendering.md)

逆渲染从较差的初值出发容易陷入局部极小值，作者用视频模型在初始图和目标图之间生成平滑过渡，再逐帧优化姿态、材质或光照参数。

### [VoLoDSplat: Voxel-based Hierarchical Feed-forward Gaussian Splatting](https://doi.org/10.1145/3829340.3842198)

Conference · [条目](../papers/siggraph-asia/2026/volodsplat-voxel-based-hierarchical-feed-forward-gaussian-splatting.md) · [PDF](https://arxiv.org/pdf/2612.10951)

VoLoDSplat 根据局部特征方差挑选需要细分的体素，一次前向推理就生成多层次高斯，减少城市级场景中冗余图元的内存开销。

### [WildAnySplat: Feed-Forward 3D Gaussian Splatting in the Wild](https://doi.org/10.1145/3829340.3842323)

Conference · [条目](../papers/siggraph-asia/2026/wildanysplat-feed-forward-3d-gaussian-splatting-in-the-wild.md) · [PDF](https://arxiv.org/pdf/2611.31023)

WildAnySplat 用干净图像训练的教师网络指导实拍场景重建，通过遮挡掩膜排除临时路人，再校正多视角间的颜色差异。

### [X-Splat: Unified Gaussian Splatting for Joint RGB and X-ray 3D Reconstruction](https://doi.org/10.1145/3829340.3842177)

Conference · [精读](../papers/siggraph-asia/2026/x-splat-unified-gaussian-splatting-for-joint-rgb-and-x-ray-3d-reconstruction.md) · [PDF](https://arxiv.org/pdf/2610.23237)

X-Splat 让 RGB 和 X 射线共用一组高斯的几何参数，只给近表面图元分配外观属性，在两组数据上提高了 RGB 新视角画质，CT 重建精度与单独训练相近。

### [Z++: Temporal, Non-Uniform, and 3D Z Sampling](https://doi.org/10.1145/3842533)

Journal · [条目](../papers/siggraph-asia/2026/z-temporal-non-uniform-and-3d-z-sampling.md)

Z++ 给相邻帧分配负相关样本以降低累积噪声，并按概率质量等分重要性分布，把沿 Z 序排列像素的采样策略扩展到非均匀分布。


## 材质与外观（19 篇）

[返回方向索引](#按方向浏览)

### [CoatFusion: Controllable Material Coating in Images](https://doi.org/10.1145/3842546)

Journal · [条目](../papers/siggraph-asia/2026/coatfusion-controllable-material-coating-in-images.md) · [PDF](https://arxiv.org/pdf/2512.02143)

CoatFusion 学习在图像里给物体覆上薄层材质，通过反复合成与分解保留底材形状和明暗，并允许连续调节涂层厚度与粗糙度。

### [Curvature-Aware Multi-Scale Gaussian Appearance Model for Fabric Flyaways](https://doi.org/10.1145/3829340.3842342)

Conference · [条目](../papers/siggraph-asia/2026/curvature-aware-multi-scale-gaussian-appearance-model-for-fabric-flyaways.md)

用可平铺三维纹理中的高斯表示织物表面绒毛，按纹理采样范围动态聚合，近看能分辨单根纤维，远看则形成柔和的毛绒轮廓。

### [Efficient physically-based retexturing in image-space](https://doi.org/10.1145/3829340.3842305)

Conference · [条目](../papers/siggraph-asia/2026/efficient-physically-based-retexturing-in-image-space.md)

首次渲染时缓存辐亮度和 UV 坐标等信息，后续换纹理只需在图像空间重新计算，数秒内就能生成包含复杂间接光照的 4K 画面。

### [Event-Based Shape and Reflectance Acquisition Using the Refresh Line of a Single Off-the-Shelf Display](https://doi.org/10.1145/3842542)

Journal · [条目](../papers/siggraph-asia/2026/event-based-shape-and-reflectance-acquisition-using-the-refresh-line-of-a-single-off-the-s.md)

用事件相机记录普通 OLED 屏逐行刷新时物体在一帧内的明暗变化，再离线恢复近似平坦金属表面的形状和各处反射特性。

### [GarmentHiFi: Hierarchically Modulated Diffusion for Fine-textured 3D Garment Reconstruction](https://doi.org/10.1145/3829340.3842237)

Conference · [条目](../papers/siggraph-asia/2026/garmenthifi-hierarchically-modulated-diffusion-for-fine-textured-3d-garment-reconstruction.md)

GarmentHiFi 只需两张随手拍的服装照片，通过语义锚点筛选跨视角可用的纹理信息，再按服装类别和局部图案调整去噪过程，保留织物细节。

### [GLOSS: Geometric Local Self-Similarity Learning for Faithful Reference-Guided Texture Fill](https://doi.org/10.1145/3829340.3842197)

Conference · [条目](../papers/siggraph-asia/2026/gloss-geometric-local-self-similarity-learning-for-faithful-reference-guided-texture-fill.md) · [PDF](https://arxiv.org/pdf/2608.25461)

GLOSS 利用同一模型表面反复出现的相似几何，从艺术家选定的局部纹理样本逐块补全整个物体，也能把材质迁移到新网格上。

### [HiTexBank: High-Resolution Texturing with Sparse 3D Spatial Banks](https://doi.org/10.1145/3829340.3842369)

Conference · [条目](../papers/siggraph-asia/2026/hitexbank-high-resolution-texturing-with-sparse-3d-spatial-banks.md)

HiTexBank 按三维表面位置稀疏存储可见特征，让全局视图和高分辨率局部图块在去噪时共享外观信息，减少纹理接缝与跨视角错位。

### [Metalog Materials](https://doi.org/10.1145/3842563)

Journal · [条目](../papers/siggraph-asia/2026/metalog-materials.md)

用 Metalog 分布的分位数插值和混合模型表示材料反射，既能在不同反光特性之间连续过渡，也能通过可微渲染从实拍图像反求材质。

### [MIKU: Material Invariance and Knowledge Unification for PBR Generation](https://doi.org/10.1145/3842521)

Journal · [条目](../papers/siggraph-asia/2026/miku-material-invariance-and-knowledge-unification-for-pbr-generation.md) · [PDF](https://arxiv.org/pdf/2611.07354)

MIKU 先统一不同数据集的物理材质参数，再依照几何生成多视角反照率贴图，借此预测与物体部件边界相符的金属度和粗糙度。

### [MVID: Feed-Forward Multi-View Intrinsic Image Decomposition](https://doi.org/10.1145/3829340.3842210)

Conference · [条目](../papers/siggraph-asia/2026/mvid-feed-forward-multi-view-intrinsic-image-decomposition.md) · [PDF](https://arxiv.org/pdf/2512.23667)

MVID 联合多个视角分解反照率、漫反射明暗和非漫反射残差，用无标注实拍序列重建原图来训练，减少换视角时材质颜色的漂移。

### [Neural Surrogate-Driven Inverse Design of Nonlinear Heterogeneous Metamaterials](https://doi.org/10.1145/3829340.3842361)

Conference · [条目](../papers/siggraph-asia/2026/neural-surrogate-driven-inverse-design-of-nonlinear-heterogeneous-metamaterials.md)

用神经代理模型预测局部微结构的非线性力学响应，结合可微优化反推空间性质渐变的超材料，并以有限元仿真和三维打印实物验证。

### [OmniFabric: Coherent UV Space Texture Synthesis for 3D Garment Reconstruction](https://doi.org/10.1145/3829340.3842275)

Conference · [条目](../papers/siggraph-asia/2026/omnifabric-coherent-uv-space-texture-synthesis-for-3d-garment-reconstruction.md) · [PDF](https://arxiv.org/pdf/2609.30234)

OmniFabric 从单张服装照片估计网格和粗纹理，再以三维位置为条件，直接在展开的裁片上细化纹理，让不同裁片的图案保持一致。

### [Procedural Neural Shading of Mesoscale Detail](https://doi.org/10.1145/3829340.3842341)

Conference · [条目](../papers/siggraph-asia/2026/procedural-neural-shading-of-mesoscale-detail.md)

将材质的平滑外观与随机细节分开，用程序噪声和风格损失学习闪点、划痕及纤维的统计规律，以很小的存储增量提升材质细节。

### [Real-world Polarimetric Environment Map Dataset](https://doi.org/10.1145/3829340.3842262)

Conference · [条目](../papers/siggraph-asia/2026/real-world-polarimetric-environment-map-dataset.md) · [PDF](https://arxiv.org/pdf/2611.21334)

作者用专门标定的相机系统采集 100 张全景偏振环境图，逐像素记录高动态范围 RGB 斯托克斯矢量，研究真实天空偏振如何影响形状恢复。

### [ShaderAgent: Self-Evolving Agentic Procedural Material Generation](https://doi.org/10.1145/3829340.3842164)

Conference · [条目](../papers/siggraph-asia/2026/shaderagent-self-evolving-agentic-procedural-material-generation.md)

ShaderAgent 根据参考图生成可编辑的程序化材质节点图，在 Blender 中反复检查、渲染和修补，用快速评分器调参并让视觉语言模型判断外观差异。

### [TexSpot: 3D Texture Enhancement with Spatially-uniform Point Latent Representation](https://doi.org/10.1145/3829340.3842181)

Conference · [条目](../papers/siggraph-asia/2026/texspot-3d-texture-enhancement-with-spatially-uniform-point-latent-representation.md) · [PDF](https://arxiv.org/pdf/2602.12157)

TexSpot 在三维表面均匀分布的点上编码局部纹理块，用全局形状信息引导扩散增强，缓解多视角纹理不一致和 UV 展开畸变。

### [Texture++: Elevating 3D Asset Texture Resolution with a Region-Aware Diffusion Model](https://doi.org/10.1145/3829340.3842285)

Conference · [条目](../papers/siggraph-asia/2026/texture-elevating-3d-asset-texture-resolution-with-a-region-aware-diffusion-model.md) · [PDF](https://arxiv.org/pdf/2607.21504)

Texture++ 选择能连贯呈现零散 UV 贴片的视角，用四叉树标出仍需增强的区域，再以扩散模型逐块提升纹理分辨率并融合各视图。

### [UltraTex: Aligning Physical Knowledge for High-Fidelity PBR Texture Generation](https://doi.org/10.1145/3842583)

Journal · [条目](../papers/siggraph-asia/2026/ultratex-aligning-physical-knowledge-for-high-fidelity-pbr-texture-generation.md) · [PDF](https://arxiv.org/pdf/2611.24941)

UltraTex 从单张参考图联合预测反照率与着色法线，再结合部件材质语义和受控光照下的高光特征，推断金属度与粗糙度贴图。

### [UltraTex: Unleashing 2K Multi-View Diffusion for 3D Texturing](https://doi.org/10.1145/3829340.3842299)

Conference · [条目](../papers/siggraph-asia/2026/ultratex-unleashing-2k-multi-view-diffusion-for-3d-texturing.md) · [PDF](https://arxiv.org/pdf/2609.23169)

UltraTex 在多视图扩散前剔除背景特征，对前景采用分块稀疏注意力和专门的解码策略，降低生成 2K 三维纹理的显存与计算开销。


## 物理模拟（24 篇）

[返回方向索引](#按方向浏览)

### [A unified multi-scale method for simulating two-phase immiscible flows](https://doi.org/10.1145/3842566)

Journal · **Best Paper** · [精读](../papers/siggraph-asia/2026/a-unified-multi-scale-method-for-simulating-two-phase-immiscible-flows.md) · [PDF](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf)

作者用两套速度场和一个共享压力场模拟水与空气，根据局部体积分数与粒径连续调节相间作用力，让同一批水粒子在 400 米瀑布中从连续水幕自然过渡到飞散水雾。

### [Efficient Open-Boundary Poisson Solves](https://doi.org/10.1145/3842558)

Journal · **Best Paper** · [精读](../papers/siggraph-asia/2026/efficient-open-boundary-poisson-solves.md) · [PDF](https://pages.saclay.inria.fr/mathieu.desbrun/pubs/NCC%2B26.pdf)

作者交替求解有限网格内的泊松方程和网格外的边界积分，每轮只评估一次外部积分，在论文的十组消融算例中用一至六次边界更新就能让有限网格内的解满足开放边界要求。

### [A Purely Algebraic Solver for Locally Stiff Linear Systems](https://doi.org/10.1145/3829340.3842242)

Conference · [条目](../papers/siggraph-asia/2026/a-purely-algebraic-solver-for-locally-stiff-linear-systems.md)

当少数自由度拖慢整个稀疏线性系统的收敛时，作者直接从矩阵识别局部刚性子问题，对它们做直接分解以增强全局预条件器，部分场景提速达 12 倍。

### [Beyond Kirchhoff-Love: A Volumetric Approach to Thin-Shell Mechanics](https://doi.org/10.1145/3842535)

Journal · [条目](../papers/siggraph-asia/2026/beyond-kirchhoff-love-a-volumetric-approach-to-thin-shell-mechanics.md)

从三维弹性理论推导薄壳厚度随拉伸和弯曲变化的模式，沿厚度方向解析积分，让中面模型也能表现泊松收缩等体积效应。

### [BubbleGym: A Practical Shape-to-Frequency Model for Acoustic Bubbles](https://doi.org/10.1145/3829340.3842193)

Conference · [条目](../papers/siggraph-asia/2026/bubblegym-a-practical-shape-to-frequency-model-for-acoustic-bubbles.md)

水声的音高随气泡变形而变化，BubbleGym 从一万份非球形气泡网格中学习形状与共振频率的关系，测试集平均频率误差低于 1%。

### [DiffPhD: A Unified Differentiable Solver for Projective Heterogeneous Materials in Elastodynamics with Contact-Rich GPU-Acceleration](https://doi.org/10.1145/3842497)

Journal · [条目](../papers/siggraph-asia/2026/diffphd-a-unified-differentiable-solver-for-projective-heterogeneous-materials-in-elastody.md) · [PDF](https://arxiv.org/pdf/2605.14526)

为模拟软夹爪抓取硬物，DiffPhD 按材料刚度设置投影权重，让正向求解、反向求导和接触计算共用一次稀疏分解。

### [Discovering High Level Patterns from Simulation Traces](https://doi.org/10.1145/3829340.3842269)

Conference · [条目](../papers/siggraph-asia/2026/discovering-high-level-patterns-from-simulation-traces.md) · [PDF](https://arxiv.org/pdf/2602.10009)

通过无监督程序合成自动发现碰撞、弹簧拉伸等事件，把冗长的物理仿真轨迹压缩成可解释的事件序列，便于语言模型推理。

### [Divisor Dynamics for Surface Fluid Simulation](https://doi.org/10.1145/3829340.3842224)

Conference · [条目](../papers/siggraph-asia/2026/divisor-dynamics-for-surface-fluid-simulation.md)

作者用黎曼曲面上的除子类刻画点涡与调和流动共同满足的守恒量，只需小幅修改网格涡粒子算法，就能模拟任意拓扑曲面上的点涡。

### [Flamescapes: Simulating the Wildlandfire Urban Interface](https://doi.org/10.1145/3842518)

Journal · [条目](../papers/siggraph-asia/2026/flamescapes-simulating-the-wildlandfire-urban-interface.md)

从地图中的建筑轮廓生成带材料和燃料信息的三维构件，联合模拟火焰接触、热辐射与飞火输运，追踪山火如何引燃并破坏建筑。

### [Hamiltonian Two-Way Coupling of Nonlinear Waves and 3D Flows](https://doi.org/10.1145/3842540)

Journal · [条目](../papers/siggraph-asia/2026/hamiltonian-two-way-coupling-of-nonlinear-waves-and-3d-flows.md) · [PDF](https://arxiv.org/pdf/2608.25203)

让包含非线性与色散效应的二维波浪模型和局部三维流体求解器双向交换信息，减轻波浪跨过两种模拟区域交界处时的异常反射。

### [HyperBones: Realtime Bone-driven Neural Garment Simulation with Hypernetwork Conditioning](https://doi.org/10.1145/3829340.3842321)

Conference · [条目](../papers/siggraph-asia/2026/hyperbones-realtime-bone-driven-neural-garment-simulation-with-hypernetwork-conditioning.md) · [PDF](https://arxiv.org/pdf/2605.20460)

HyperBones 先用虚拟骨骼和轻量网络模拟宽松衣物的大幅摆动，再在 UV 空间补出细小褶皱，让不同体型角色的衣摆能随动作实时变化。

### [Implicit velocity projection method for incompressible SPH fluids](https://doi.org/10.1145/3829340.3842220)

Conference · [条目](../papers/siggraph-asia/2026/implicit-velocity-projection-method-for-incompressible-sph-fluids.md)

为加快不可压缩 SPH 流体的压力求解，作者把显式雅可比迭代改写为隐式速度投影，使求解器在较大的超松弛参数下仍能稳定收敛。

### [Interactive Control of Large-Scale Ecosystem Simulation](https://doi.org/10.1145/3842499)

Journal · [条目](../papers/siggraph-asia/2026/interactive-control-of-large-scale-ecosystem-simulation.md)

逐棵模拟成年树，按网格统计幼树和灌木的平均特征，让设计师能在拥有一亿棵树的虚拟景观中用画笔调整植被分布。

### [Lanczos Advection: Near-Orthogonal Semi-Lagrangian Reconstruction for Fluid Simulation](https://doi.org/10.1145/3842541)

Journal · [条目](../papers/siggraph-asia/2026/lanczos-advection-near-orthogonal-semi-lagrangian-reconstruction-for-fluid-simulation.md)

在半拉格朗日平流中沿各坐标轴分别用 Lanczos 核重建流场，使离散算子更接近正交，减缓能量损失并保留涡旋和界面细节。

### [Learnable Persistent Wrinkle Formation in Cloth Simulation](https://doi.org/10.1145/3829340.3842308)

Conference · [条目](../papers/siggraph-asia/2026/learnable-persistent-wrinkle-formation-in-cloth-simulation.md) · [PDF](https://arxiv.org/pdf/2609.13707)

通过反复加载和卸载织物测量形变滞后曲线，用可微布料仿真反推弹塑性与摩擦参数，复现不同面料上可恢复和永久保留的褶皱。

### [Machine Learning Operator Lexicon for Partial Differential Equation Solvers on Irregular and Sparse Domains](https://doi.org/10.1145/3829340.3842319)

Conference · [条目](../papers/siggraph-asia/2026/machine-learning-operator-lexicon-for-partial-differential-equation-solvers-on-irregular-a.md)

将经典偏微分方程求解步骤拆成卷积、掩膜、归约和边界修正等张量操作，利用机器学习计算框架在稀疏不规则区域执行无矩阵求解。

### [Multi-level Quadrature for Projective Dynamics](https://doi.org/10.1145/3842501)

Journal · [条目](../papers/siggraph-asia/2026/multi-level-quadrature-for-projective-dynamics.md)

把投影动力学全局求解中的点积看作离散积分，按距离分别采用高斯拟合、低阶求积和聚类近似，加快高刚度模型的并行求解。

### [Plane-based Potential Contact Model for Robot Control on GPU](https://doi.org/10.1145/3829340.3842161)

Conference · [条目](../papers/siggraph-asia/2026/plane-based-potential-contact-model-for-robot-control-on-gpu.md)

为在 GPU 上并行模拟大量机器人轨迹，作者联合优化机器人姿态与凸物体间的分离平面，让连续碰撞检测只需求解二次方程。

### [RealSimLoop: Online Real-to-Sim Adaptation via Differentiable Reduced-Order Simulation with Vision Feedback](https://doi.org/10.1145/3829340.3842376)

Conference · [条目](../papers/siggraph-asia/2026/realsimloop-online-real-to-sim-adaptation-via-differentiable-reduced-order-simulation-with.md) · [PDF](https://arxiv.org/pdf/2609.09828)

RealSimLoop 将降阶可微仿真与可微渲染相连，用连续画面的像素误差在线修正材料刚度，进而估计物体内部应力和外部作用力。

### [S4R: Scaling for Rigid-Body Interpenetration Resolution](https://doi.org/10.1145/3842510)

Journal · [条目](../papers/siggraph-asia/2026/s4r-scaling-for-rigid-body-interpenetration-resolution.md) · [PDF](https://arxiv.org/pdf/2609.20524)

先把互相穿插的刚体缩小到彼此分离，再逐步放大并求解一系列浅接触问题，在多达五千个刚体的场景中以较小位移消除穿插。

### [Semi-Implicit Pairwise Descent for Nonlocal Continuum Mechanics](https://doi.org/10.1145/3829340.3842222)

Conference · [条目](../papers/siggraph-asia/2026/semi-implicit-pairwise-descent-for-nonlocal-continuum-mechanics.md) · [PDF](https://arxiv.org/pdf/2609.09834)

SIPD 把超弹性有限元运动方程改写成成对作用力，将接触和摩擦统一为各向异性弹性能，省去昂贵的海森矩阵计算，支持百万规模实时仿真。

### [Type-Free Global Intersection Analysis with Linear Displacement Fields](https://doi.org/10.1145/3842504)

Journal · [条目](../papers/siggraph-asia/2026/type-free-global-intersection-analysis-with-linear-displacement-fields.md)

遇到多层网格深度穿插时，沿候选方向投射射线并筛出有效交点，寻找分离所需位移较小的方向，再把约束交给物理求解器。

### [Unified Simulation of Lagrangian Particle Dynamics via Transformer](https://doi.org/10.1145/3829340.3842257)

Conference · [条目](../papers/siggraph-asia/2026/unified-simulation-of-lagrangian-particle-dynamics-via-transformer.md) · [PDF](https://arxiv.org/pdf/2605.15305)

先按已知外力推进粒子，再由分层合并粒子特征的 Transformer 修正相互作用引起的位置和速度变化，同一架构可模拟布料、流体和分子等六类动力学。

### [Vibrational Affine Body Dynamics](https://doi.org/10.1145/3842507)

Journal · [条目](../papers/siggraph-asia/2026/vibrational-affine-body-dynamics.md)

为仿射体增加独立的高频振动子空间，再用中轴几何代理处理碰撞，以较低的模拟成本保留硬物受撞击后的细微振动。


## 几何建模与三维重建（87 篇）

[返回方向索引](#按方向浏览)

### [High-fidelity Multi-view Hair Reconstruction via Spherical Orientation Distribution Functions](https://doi.org/10.1145/3842588)

Journal · **Best Paper** · [条目](../papers/siggraph-asia/2026/high-fidelity-multi-view-hair-reconstruction-via-spherical-orientation-distribution-functi.md)

先从多视角照片恢复外层发段，用球面分布记录同一体素内交叉发丝的多种走向，再补全内部方向并连接成从头皮生长的发丝。

### [3D Teeth Shape Reconstruction from a Single Face Image](https://doi.org/10.1145/3829340.3842334)

Conference · [条目](../papers/siggraph-asia/2026/3d-teeth-shape-reconstruction-from-a-single-face-image.md)

从单张露齿人脸照片中按牙齿部位聚合局部特征，结合牙齿和牙龈分割监督，直接预测个性化的上下牙列三维形状。

### [ADELE - Adaptive Delaunay Grids for High-Fidelity Mesh-Native Reconstruction](https://doi.org/10.1145/3829340.3842214)

Conference · [条目](../papers/siggraph-asia/2026/adele-adaptive-delaunay-grids-for-high-fidelity-mesh-native-reconstruction.md) · [PDF](https://arxiv.org/pdf/2609.06723)

ADELE 在德劳内四面体网格上自适应增删采样点，先用体渲染估计粗略形状，再通过可微的深度偏移光栅化恢复网格细节。

### [AnimalLift: Reconstructing Animatable 3D Animals from a Single Image by Learning Canonical Shape, Texture, and Fur Maps](https://doi.org/10.1145/3829340.3842155)

Conference · [条目](../papers/siggraph-asia/2026/animallift-reconstructing-animatable-3d-animals-from-a-single-image-by-learning-canonical.md) · [PDF](https://arxiv.org/pdf/2609.09513)

AnimalLift 从单张照片预测共享拓扑的动物网格、纹理和对齐 UV 的毛发场，让显式毛发能跟随网格变形，也能单独编辑和模拟。

### [Anisotropic Green Coordinates](https://doi.org/10.1145/3842502)

Journal · [条目](../papers/siggraph-asia/2026/anisotropic-green-coordinates.md) · [PDF](https://arxiv.org/pdf/2512.20386)

从各向异性拉普拉斯方程推导二维和三维格林坐标，让设计师通过矩阵主方向控制物体对不同笼面移动的敏感程度。

### [AnyRecon: Arbitrary-View 3D Reconstruction with Video Diffusion Model](https://doi.org/10.1145/3829340.3842327)

Conference · [条目](../papers/siggraph-asia/2026/anyrecon-arbitrary-view-3d-reconstruction-with-video-diffusion-model.md) · [PDF](https://arxiv.org/pdf/2604.19747)

AnyRecon 缓存无序实拍视图并维护三维场景几何，按目标视角检索参考图，指导视频扩散补足大视差下三维重建所缺的观测。

### [Architectural Textured Proxy Generation](https://doi.org/10.1145/3829340.3842246)

Conference · [条目](../papers/siggraph-asia/2026/architectural-textured-proxy-generation.md) · [PDF](https://arxiv.org/pdf/2611.12077)

作者在生成建筑简模时联合利用航拍照片与稠密几何约束立面、边线及交点的位置，减少多视角贴图时的边缘重影与纹理漂移。

### [ArtiAtlas: A Holistic Ecosystem for Diverse 3D Articulation Modeling](https://doi.org/10.1145/3829340.3842377)

Conference · [条目](../papers/siggraph-asia/2026/artiatlas-a-holistic-ecosystem-for-diverse-3d-articulation-modeling.md)

ArtiAtlas 收集 173 类关节物体并统一评测，用部件感知模型从网格预测活动连接和关节轴，严格逐关节评测下成功率仍仅为 30%。

### [Artic-O: End-to-End Articulated Object Reconstruction via Latent Geometry Learning](https://doi.org/10.1145/3829340.3842320)

Conference · [条目](../papers/siggraph-asia/2026/artic-o-end-to-end-articulated-object-reconstruction-via-latent-geometry-learning.md) · [PDF](https://arxiv.org/pdf/2606.21938)

Artic-O 从少量不同状态的照片中联合恢复物体形状、活动部件和关节参数，在 PartNet-Mobility 上单件推理约需 0.3 秒。

### [BridgeEdit: Scaling Bridge Models for Precise Image Editing](https://doi.org/10.1145/3829340.3842247)

Conference · [条目](../papers/siggraph-asia/2026/bridgeedit-scaling-bridge-models-for-precise-image-editing.md)

BridgeEdit 对齐信噪比调度与训练目标，用预训练的 Rectified Flow 微调出桥模型，直接将原图变成目标图，减少编辑时的细节损失。

### [CADKnitter: Compositional CAD Generation from Text and Geometry Guidance](https://doi.org/10.1145/3829340.3842261)

Conference · [条目](../papers/siggraph-asia/2026/cadknitter-compositional-cad-generation-from-text-and-geometry-guidance.md) · [PDF](https://arxiv.org/pdf/2512.11199)

CADKnitter 结合已有 CAD 模型的几何约束和文字描述引导扩散采样，生成可与现有零件装配的互补部件，并整理了超过 31 万条设计样本。

### [CADRec: Reconstructing a CAD Sequence Recursively with Localized Geometric Contexts](https://doi.org/10.1145/3842561)

Journal · [条目](../papers/siggraph-asia/2026/cadrec-reconstructing-a-cad-sequence-recursively-with-localized-geometric-contexts.md)

CADRec 依据局部点云递归判断是否拆分零件，为各部分生成简短的建模程序，再变换回全局坐标并组合成完整的 CAD 模型。

### [CGGT: Curve-Grounded Geometry Transformer for 3D Parametric Curve Reconstruction](https://doi.org/10.1145/3829340.3842167)

Conference · [条目](../papers/siggraph-asia/2026/cggt-curve-grounded-geometry-transformer-for-3d-parametric-curve-reconstruction.md) · [PDF](https://arxiv.org/pdf/2609.14521)

CGGT 从少量未知相机位姿的照片中联合预测相机、深度和跨视角曲线对应关系，再拟合出可编辑的三维参数曲线，减少纹理边缘干扰。

### [CompMVR: Compression-Aware Multi-View Restoration Using Diffusion Models for Geometrically Consistent 3D Reconstruction](https://doi.org/10.1145/3829340.3842283)

Conference · [条目](../papers/siggraph-asia/2026/compmvr-compression-aware-multi-view-restoration-using-diffusion-models-for-geometrically.md) · [PDF](https://arxiv.org/pdf/2610.32800)

CompMVR 结合压缩先验和视角间的对应关系，联合修复多张有损压缩照片，减少压缩伪影对特征匹配、相机定位和三维重建的干扰。

### [Computing a Metric on the Shape Space of Tori](https://doi.org/10.1145/3842520)

Journal · [条目](../papers/siggraph-asia/2026/computing-a-metric-on-the-shape-space-of-tori.md)

在指定同伦类中寻找畸变最小的光滑双射，同时得到两个环面之间的内在形状距离和无需手工标记的逐点对应关系。

### [CRAB: Cuboid-based Representation for As-built BIM from Point Clouds](https://doi.org/10.1145/3829340.3842245)

Conference · [条目](../papers/siggraph-asia/2026/crab-cuboid-based-representation-for-as-built-bim-from-point-clouds.md) · [PDF](https://arxiv.org/pdf/2610.29257)

CRAB 从点云预测墙、门和窗的可编辑长方体，用部件关系引导流匹配修正装配几何，重建的室内墙厚平均误差为 2.80 厘米。

### [CSG Sweeps: Feature-aware sweep surfacing of deformable CSGs](https://doi.org/10.1145/3842580)

Journal · [条目](../papers/siggraph-asia/2026/csg-sweeps-feature-aware-sweep-surfacing-of-deformable-csgs.md)

把随时间形变的构造实体几何表示为四维隐式模型，通过离散化相交曲面，在物体运动甚至拓扑改变时保留扫掠面上的锐利棱线。

### [CuACD: A Fully GPU-Resident Approximate Convex Decomposition](https://doi.org/10.1145/3829340.3842217)

Conference · [条目](../papers/siggraph-asia/2026/cuacd-a-fully-gpu-resident-approximate-convex-decomposition.md) · [PDF](https://arxiv.org/pdf/2609.28731)

CuACD 以线程束为单位融合切面搜索、网格切割与凸包构造，在 GPU 端动态分配内存，以相当或更好的分解质量将速度提升到 CoACD 的十倍以上。

### [DecomVoxel: Harnessing 3D-Native Priors with Guided In-situ Denoising Optimization for Decompositional Scene Reconstruction](https://doi.org/10.1145/3842522)

Journal · [条目](../papers/siggraph-asia/2026/decomvoxel-harnessing-3d-native-priors-with-guided-in-situ-denoising-optimization-for-deco.md) · [PDF](https://arxiv.org/pdf/2610.01914)

补全遮挡严重的室内物体时，DecomVoxel 在原场景中用已占据和空闲位置共同约束三维去噪，减少补全物体偏移和侵占邻近空间。

### [Direct3D-V3: Latent-Free Diffusion Transformers in the Native Voxel Domain](https://doi.org/10.1145/3842524)

Journal · [条目](../papers/siggraph-asia/2026/direct3d-v3-latent-free-diffusion-transformers-in-the-native-voxel-domain.md) · [PDF](https://arxiv.org/pdf/2611.26511)

Direct3D-V3 直接在有符号距离场体素上训练扩散模型，配合邻域约束和渲染法线监督，减少几何压缩带来的细节损失。

### [Domain-Varying 2D Green’s Functions for Cage-based Deformation](https://doi.org/10.1145/3829340.3842236)

Conference · [条目](../papers/siggraph-asia/2026/domain-varying-2d-greens-functions-for-cage-based-deformation.md) · [PDF](https://arxiv.org/pdf/2608.31003)

改变格林函数的定义域，就能让二维笼形变在调和坐标与格林坐标的效果间连续过渡，便于控制变形结果更贴合笼子还是更保留原形。

### [EditViaComp: Pair-Free 3D Editing via Masked Latent Completion](https://doi.org/10.1145/3829340.3842225)

Conference · [条目](../papers/siggraph-asia/2026/editviacomp-pair-free-3d-editing-via-masked-latent-completion.md)

EditViaComp 只移除用户选中区域的三维潜变量，按编辑后的参考图依次补齐几何和外观，训练时用随机掩码即可省去成对的三维编辑数据。

### [Efficient and Robust Seamless Parametrization](https://doi.org/10.1145/3842536)

Journal · [条目](../papers/siggraph-asia/2026/efficient-and-robust-seamless-parametrization.md)

在中等分辨率网格上确定引导场，在粗网格上用 Penner 坐标求出可行参数化，再把接缝约束传回百万三角形级的原网格。

### [Extremum Sum Proximity Potential](https://doi.org/10.1145/3829340.3842312)

Conference · [条目](../papers/siggraph-asia/2026/extremum-sum-proximity-potential.md)

将距离函数的临界值按符号求和，构造兼具可微性与接触屏障性质的邻近势，取其倒数还能得到中轴附近没有尖锐折痕的类距离场。

### [Feedforward 3D Editing Learns from Semantic-Part Transformation](https://doi.org/10.1145/3829340.3842270)

Conference · [条目](../papers/siggraph-asia/2026/feedforward-3d-editing-learns-from-semantic-part-transformation.md) · [PDF](https://arxiv.org/pdf/2605.27351)

以物体的语义部件为单位构建十万多对编辑样本，让 Ctrl-3D 学会局部修改形状和外观，推理时无需提供三维编辑掩膜。

### [Field Optimization for Scalable and Distortion-Aware Process Planning in Hybrid Additive-Subtractive Manufacturing](https://doi.org/10.1145/3842560)

Journal · [条目](../papers/siggraph-asia/2026/field-optimization-for-scalable-and-distortion-aware-process-planning-in-hybrid-additive-s.md)

用连续场表示增材和减材交替加工的中间形态，在规划工序时兼顾结构变形、自支撑和刀具避碰，减少额外支撑材料与制造时间。

### [FlowLoops: Robustly Extracting Descriptive Curve Networks from Standard Triangle Meshes](https://doi.org/10.1145/3829340.3842235)

Conference · [条目](../papers/siggraph-asia/2026/flowloops-robustly-extracting-descriptive-curve-networks-from-standard-triangle-meshes.md)

FlowLoops 沿三角网格的曲率方向追踪以闭环为主的稀疏曲线，每插入一条曲线就局部重建受影响的曲面，用重建误差判断哪些曲线最能描述形状。

### [Functionalization via Structure Completion and Motion Rectification](https://doi.org/10.1145/3829340.3842260)

Conference · [条目](../papers/siggraph-asia/2026/functionalization-via-structure-completion-and-motion-rectification.md) · [PDF](https://arxiv.org/pdf/2605.18010)

为让外观完整的家具模型真正能活动，GraFu 用图表示部件、接触和运动关系，推断缺失的支撑与连接件，补齐几何时一并纠正错误的运动标注。

### [GALA: Geometry-Aware Language Model for Controllable Object Arrangement](https://doi.org/10.1145/3829340.3842289)

Conference · [条目](../papers/siggraph-asia/2026/gala-geometry-aware-language-model-for-controllable-object-arrangement.md) · [PDF](https://arxiv.org/pdf/2610.28280)

GALA 结合点云和摆放指令逐件预测物体的位置与朝向，让语言模型能依据真实几何形状判断物体能否放稳或装进容器。

### [Gauge-Equivariant Attention for Rotation-Stable 360° Scene Understanding](https://doi.org/10.1145/3842525)

Journal · [条目](../papers/siggraph-asia/2026/gauge-equivariant-attention-for-rotation-stable-360-scene-understanding.md) · [PDF](https://arxiv.org/pdf/2609.31755)

将球面局部坐标系旋转到多个角度，对相对位置偏置取平均，减少相机转动导致的全景分割误差，并改善少量标注下的训练效果。

### [Geometry-Aware Implicit Memory for Video World Models](https://doi.org/10.1145/3829340.3842346)

Conference · [条目](../papers/siggraph-asia/2026/geometry-aware-implicit-memory-for-video-world-models.md) · [PDF](https://arxiv.org/pdf/2606.02436)

GIM-World 将历史画面压缩为固定数量的记忆特征，用相机视角查询和三维几何监督训练它们，让视频世界模型长时间探索后仍记得空间布局。

### [GeoWeave: Learning Reliable Cross-View Dependencies for Feed-Forward 3D Reconstruction](https://doi.org/10.1145/3829340.3842209)

Conference · [条目](../papers/siggraph-asia/2026/geoweave-learning-reliable-cross-view-dependencies-for-feed-forward-3d-reconstruction.md)

多视图重建时，外观相似的区域未必对应同一处几何，GeoWeave 先给跨视角联系排序再聚合可靠信息，提高画面重叠少或干扰多时的重建稳定性。

### [GPU-Accelerated Reissner--Mindlin Homogenization for Shellular Unit Cells from Implicit Geometry](https://doi.org/10.1145/3842517)

Journal · [条目](../papers/siggraph-asia/2026/gpu-accelerated-reissner-mindlin-homogenization-for-shellular-unit-cells-from-implicit-geo.md)

用非贴体有限元在隐式中面上直接求解壳体力学，无需为薄壁胞元单独生成曲面网格，利用 GPU 约五十毫秒即可估算等效弹性响应。

### [GreenScapes: Optimized Vegetation Configurations in Cities](https://doi.org/10.1145/3829340.3842288)

Conference · [精读](../papers/siggraph-asia/2026/greenscapes-optimized-vegetation-configurations-in-cities.md) · [PDF](https://arxiv.org/pdf/2610.40007)

GreenScapes 先让视觉语言模型按地图和风格要求布置植被，再固定种植位置、调整树种和树冠尺度，在 30 次独立试验中将五项设计目标的平均总代价从 0.40 降至 0.05。

### [Hierarchical Structured Latents for Efficient 3D Generation](https://doi.org/10.1145/3842496)

Journal · [条目](../papers/siggraph-asia/2026/hierarchical-structured-latents-for-efficient-3d-generation.md)

从单张图生成三维模型时，用八叉树为复杂表面分配更细的空间单元，再按单元尺度调节位置编码，兼顾整体结构与局部细节。

### [Hypergraph Rotation Systems: A Unified Framework for Linked Knot Structures](https://doi.org/10.1145/3842537)

Journal · [条目](../papers/siggraph-asia/2026/hypergraph-rotation-systems-a-unified-framework-for-linked-knot-structures.md)

用超图记录面与边相接的循环顺序，再为每条边指定整数扭转次数，让设计师能局部控制编织物和锁子甲中各环的连接与活动方式。

### [Joint Orientation and Weight Optimization for Robust Watertight Reconstruction from Unoriented Points](https://doi.org/10.1145/3842515)

Journal · [条目](../papers/siggraph-asia/2026/joint-orientation-and-weight-optimization-for-robust-watertight-reconstruction-from-unorie.md) · [PDF](https://arxiv.org/pdf/2602.13801)

从含噪且缺少法向的点云重建封闭曲面时，交替优化法向、面积权重和采样置信度，减轻采样不均及离群点对广义绕数场的影响。

### [Learned Localized Mesh Refinement](https://doi.org/10.1145/3829340.3842280)

Conference · [条目](../papers/siggraph-asia/2026/learned-localized-mesh-refinement.md) · [PDF](https://arxiv.org/pdf/2609.31946)

用同一网格构造多种合法的加密顺序，训练自回归模型只为选定区域增加几何细节，保留其余部分的拓扑和形状。

### [Learning 3D Editing without Paired Supervision via Generative Prior Distillation](https://doi.org/10.1145/3829340.3842352)

Conference · [条目](../papers/siggraph-asia/2026/learning-3d-editing-without-paired-supervision-via-generative-prior-distillation.md) · [PDF](https://arxiv.org/pdf/2609.04942)

借助可微渲染，从主视图学习编辑外观、从新视图检查语义，再用三维分布匹配约束形状，免去成对三维编辑样本的监督。

### [Learning to Generate Text-guided 3D Canine-Object Interactions via Video Diffusion Priors](https://doi.org/10.1145/3829340.3842360)

Conference · [条目](../papers/siggraph-asia/2026/learning-to-generate-text-guided-3d-canine-object-interactions-via-video-diffusion-priors.md)

ZeroCOI 先学习统一骨架下的犬类运动，再从视频扩散模型蒸馏交互线索，配合几何约束按文字生成犬与陌生物体的三维互动。

### [Lift4D: Harmonizing Single-View 3D Estimation for 4D Reconstruction In-the-Wild](https://doi.org/10.1145/3829340.3842278)

Conference · [条目](../papers/siggraph-asia/2026/lift4d-harmonizing-single-view-3d-estimation-for-4d-reconstruction-in-the-wild.md) · [PDF](https://arxiv.org/pdf/2606.23688)

Lift4D 用前帧信息稳定逐帧三维预测，再按遮挡情况分配监督，让视频负责可见细节、视角条件扩散模型补全被遮挡表面。

### [Lyra 2.0: Explorable Generative 3D Worlds](https://doi.org/10.1145/3829340.3842309)

Conference · [条目](../papers/siggraph-asia/2026/lyra-2-0-explorable-generative-3d-worlds.md) · [PDF](https://arxiv.org/pdf/2604.13036)

Lyra 2.0 用三维几何检索与当前视角相关的历史帧，再让模型从自身生成的退化画面中学习纠偏，减少长距离漫游和重访时的场景漂移。

### [MegaParts: Scaling Part-Aware 3D Object Generation to 300 Parts via Token-Efficient Autoregressive Modeling](https://doi.org/10.1145/3829340.3842378)

Conference · [条目](../papers/siggraph-asia/2026/megaparts-scaling-part-aware-3d-object-generation-to-300-parts-via-token-efficient-autoreg.md) · [PDF](https://arxiv.org/pdf/2608.14783)

MegaParts 按几何复杂度为每个部件分配不同长度的离散编码，再依次生成整体和部件包围框及形状，支持多达 300 个部件的三维模型。

### [MeRM: Large Mesh Reconstruction Model via Neural Geometry Tokens](https://doi.org/10.1145/3842581)

Journal · [条目](../papers/siggraph-asia/2026/merm-large-mesh-reconstruction-model-via-neural-geometry-tokens.md) · [PDF](https://arxiv.org/pdf/2611.35307)

MeRM 从预训练的多视角模型中提取包含深度、法线和掩码线索的中间特征，帮助网络从少量照片直接重建精细的三维表面网格。

### [M³: Dense Matching Meets Multi-View Foundation Models for Monocular Gaussian Splatting SLAM](https://doi.org/10.1145/3829340.3842372)

Conference · [条目](../papers/siggraph-asia/2026/m3-dense-matching-meets-multi-view-foundation-models-for-monocular-gaussian-splatting-slam.md) · [PDF](https://arxiv.org/pdf/2603.16844)

M3 为多视图基础模型增加稠密匹配分支，联合优化历史帧与新帧的位姿，并抑制动态区域干扰，改善单目视频的在线定位与高斯建图。

### [Neural Centroidal Voronoi Tessellations](https://doi.org/10.1145/3842505)

Journal · [条目](../papers/siggraph-asia/2026/neural-centroidal-voronoi-tessellations.md) · [PDF](https://arxiv.org/pdf/2609.08497)

用图神经网络提取曲面局部特征，再根据历次迭代预测采样点位移，省去反复构造受限 Voronoi 图和逐单元积分的开销。

### [Neural Field Processing on Surfaces](https://doi.org/10.1145/3829340.3842300)

Conference · [条目](../papers/siggraph-asia/2026/neural-field-processing-on-surfaces.md)

通过霍奇分解用标量势表示曲面向量场，再沿法线延拓场值，直接在笛卡尔坐标中求解曲面偏微分方程，省去显式参数化。

### [OffsetAxis: UDF Mesh Reconstruction via Offset-Volume Medial Axis Extraction](https://doi.org/10.1145/3829340.3842256)

Conference · [条目](../papers/siggraph-asia/2026/offsetaxis-udf-mesh-reconstruction-via-offset-volume-medial-axis-extraction.md) · [PDF](https://arxiv.org/pdf/2605.15369)

无符号距离场缺少内外之分，OffsetAxis 通过提取偏移体的中轴恢复零水平集，使带开放边界、非流形交叉或曲线的形状也能重建为网格。

### [OmniLatent: Unified Latent for 3D Part Modeling](https://doi.org/10.1145/3842538)

Journal · [条目](../papers/siggraph-asia/2026/omnilatent-unified-latent-for-3d-part-modeling.md) · [PDF](https://arxiv.org/pdf/2611.09055)

OmniLatent 联合编码几何、形变、外观和部件编号，从单图直接生成可分部件编辑的模型，还能用少量点选细化部件边界。

### [Ortho-arc Curves: Generative Design of Developable Bands and Polygonal Tubes](https://doi.org/10.1145/3842570)

Journal · [条目](../papers/siggraph-asia/2026/ortho-arc-curves-generative-design-of-developable-bands-and-polygonal-tubes.md)

从多边形路径生成平滑相接的圆弧，用累计挠率判断沿闭合曲线移动的标架能否闭合，从而设计可展开的带状曲面与多边形管。

### [PAct: Part-Decomposed Single-View Articulated Object Generation](https://doi.org/10.1145/3829340.3842230)

Conference · [条目](../papers/siggraph-asia/2026/pact-part-decomposed-single-view-articulated-object-generation.md) · [PDF](https://arxiv.org/pdf/2602.14965)

PAct 从单张图片生成带关节的三维物体，交替关注整体与单个部件以保留装配关系，再从多步去噪特征中估计各部件如何运动。

### [PanoWorld: A Generative Spatial World Model for Consistent Whole-House Panorama Synthesis](https://doi.org/10.1145/3829340.3842364)

Conference · [条目](../papers/siggraph-asia/2026/panoworld-a-generative-spatial-world-model-for-consistent-whole-house-panorama-synthesis.md) · [PDF](https://arxiv.org/pdf/2605.17916)

PanoWorld 以户型图搭出房屋几何外壳，用动态高斯缓存保存已生成房间的外观，逐点合成全景图，让跨房间漫游时布局和材质保持一致。

### [PART: Learning 3D Part Assembly and Retrieval with Transformers](https://doi.org/10.1145/3829340.3842152)

Conference · [条目](../papers/siggraph-asia/2026/part-learning-3d-part-assembly-and-retrieval-with-transformers.md) · [PDF](https://arxiv.org/pdf/2609.19872)

给定目标形状和零件库，PART 把零件检索与装配合成集合预测任务，借助目标分割确定所需零件的数量、位置与朝向。

### [PartLLM: A Unified Multimodal Foundation for 3D Part Segmentation](https://doi.org/10.1145/3842577)

Journal · [条目](../papers/siggraph-asia/2026/partllm-a-unified-multimodal-foundation-for-3d-part-segmentation.md) · [PDF](https://arxiv.org/pdf/2609.25832)

PartLLM 根据文字或点选提示逐步提出三维物体的部件划分，再联合预测相互协调的掩码，让用户控制分割范围和细致程度。

### [Point Containment Queries on Trimmed Surfaces via Winding Numbers and Periodicity Lifting](https://doi.org/10.1145/3842519)

Journal · [条目](../papers/siggraph-asia/2026/point-containment-queries-on-trimmed-surfaces-via-winding-numbers-and-periodicity-lifting.md)

用椭圆包围曲线段，减少计算贝塞尔曲线绕数时的细分，再把裁剪曲线提升到覆盖空间，判断跨越周期接缝的曲面上哪些点应当保留。

### [PolyFlow: Continuous Topology Embedding Flow Matching for Artist-style Mesh Generation](https://doi.org/10.1145/3829340.3842265)

Conference · [条目](../papers/siggraph-asia/2026/polyflow-continuous-topology-embedding-flow-matching-for-artist-style-mesh-generation.md) · [PDF](https://arxiv.org/pdf/2606.30673)

PolyFlow 将离散网格连接编码为连续的顶点特征，用流匹配并行生成全部顶点，允许用户精确指定顶点数，在 Toys4K 上相对自回归方法最高提速 94 倍。

### [Proximity3D: Shape from Capacitive Proximity on Sensing Manifold](https://doi.org/10.1145/3829340.3842340)

Conference · [条目](../papers/siggraph-asia/2026/proximity3d-shape-from-capacitive-proximity-on-sensing-manifold.md) · [PDF](https://arxiv.org/pdf/2608.30344)

Proximity3D 把弯曲的电容织物当作传感曲面，融合从多个已知视角测得的电容接近信号，重建附近物体的三维形状。

### [Quad-mesh based isogonal nets and computational design](https://doi.org/10.1145/3842568)

Journal · [条目](../papers/siggraph-asia/2026/quad-mesh-based-isogonal-nets-and-computational-design.md)

在四边形网格中内接平行四边形，分别约束其角度、相似或全等关系，构造三类等角网，用于重复单元组成的壳体与剪纸设计。

### [RAWVAR: Visual Autoregressive Modeling for Color-Faithful Low-Light RAW Image Restoration](https://doi.org/10.1145/3842554)

Journal · [条目](../papers/siggraph-asia/2026/rawvar-visual-autoregressive-modeling-for-color-faithful-low-light-raw-image-restoration.md)

为暗光 RAW 图像增加专用码本，保留已有的 RGB 纹理表示，并在分块恢复高分辨率照片时对齐相同内容的预测，减少跨块色差。

### [RBF Your SDF: Radial Basis Function Interpolation of Signed Distance Fields with Implied Tangent Points](https://doi.org/10.1145/3829340.3842207)

Conference · [条目](../papers/siggraph-asia/2026/rbf-your-sdf-radial-basis-function-interpolation-of-signed-distance-fields-with-implied-ta.md) · [PDF](https://arxiv.org/pdf/2609.06209)

从离散有符号距离场提取表面时，作者用径向基函数同时插值原始样本和切球推断的接触点，并利用切点可行范围狭小的特征保留尖角。

### [RealMe: Immersive Volumetric Video from Minimal Captures](https://doi.org/10.1145/3829340.3842349)

Conference · [条目](../papers/siggraph-asia/2026/realme-immersive-volumetric-video-from-minimal-captures.md) · [PDF](https://arxiv.org/pdf/2610.30023)

RealMe 用高分辨率视频扩散模型联合增强少量低清机位的画面，结合频域损失恢复细节，生成时序和视角一致的 2K 视频供体积重建。

### [RecGen3D: Reconstruction-Guided 3D Generation in a Shared Canonical Space](https://doi.org/10.1145/3829340.3842324)

Conference · [条目](../papers/siggraph-asia/2026/recgen3d-reconstruction-guided-3d-generation-in-a-shared-canonical-space.md) · [PDF](https://arxiv.org/pdf/2604.01479)

RecGen3D 让重建和扩散生成在同一规范坐标空间协作，先用少量视图确定几何锚点，再补全缺失结构，兼顾整体完整性和观测一致性。

### [REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image](https://doi.org/10.1145/3829340.3842240)

Conference · [条目](../papers/siggraph-asia/2026/rest3d-reconstructing-physically-stable-3d-scenes-from-a-single-image.md) · [PDF](https://arxiv.org/pdf/2605.30338)

REST3D 从单张照片推断重力下物体之间的支撑关系，据此组织场景树并优化摆放，减少三维重建中的悬空、相互穿透和仿真失稳。

### [RISE: Reconstructing Interactive 3D Scene from a Single Image](https://doi.org/10.1145/3829340.3842290)

Conference · [条目](../papers/siggraph-asia/2026/rise-reconstructing-interactive-3d-scene-from-a-single-image.md)

RISE 先从单张照片恢复场景布局，在细化外观前把关节估计建模为四维生成任务，推断物体哪些部件能动、如何运动。

### [Robust Deformation-based 3D Bijective Mapping through Differential Boundary Shape Matching](https://doi.org/10.1145/3842573)

Journal · [条目](../papers/siggraph-asia/2026/robust-deformation-based-3d-bijective-mapping-through-differential-boundary-shape-matching.md)

用贴近边界的虚拟单元编码目标曲面的度量和曲率，结合动态重网格化改善四面体质量，求出贴合目标形状且不重叠的三维映射。

### [Rotation-Equivariant Neural Jacobian Fields for Generalizable 3D Mesh Deformations](https://doi.org/10.1145/3829340.3842184)

Conference · [条目](../papers/siggraph-asia/2026/rotation-equivariant-neural-jacobian-fields-for-generalizable-3d-mesh-deformations.md)

源网格旋转后，Re-NJF 在与三角面法向对齐的局部坐标系里预测变形雅可比矩阵，让同一套变形规律适应不同朝向和体型。

### [SAM3D-Part: Interactive Part Selection and Generation from 3D Objects](https://doi.org/10.1145/3829340.3842187)

Conference · [条目](../papers/siggraph-asia/2026/sam3d-part-interactive-part-selection-and-generation-from-3d-objects.md) · [PDF](https://arxiv.org/pdf/2609.15639)

用户在三维模型上指定零件后，SAM3D-Part 结合原网格、掩码和点图补全被挡住的表面，再用稠密体素对应关系将完整部件放回原位。

### [SARAH: Spatially Aware Real-time Agentic Humans](https://doi.org/10.1145/3829340.3842165)

Conference · [条目](../papers/siggraph-asia/2026/sarah-spatially-aware-real-time-agentic-humans.md) · [PDF](https://arxiv.org/pdf/2602.18432)

用户边说边走时，SARAH 根据用户轨迹和双方语音生成虚拟人转身和打手势的全身动作，在 VR 头显上以每秒 60 帧输出，还能调节朝向强度。

### [SeamFlow: Structure-Aware Flow Matching on Edge Probabilities for Artist-Like UV Unwrapping](https://doi.org/10.1145/3829340.3842329)

Conference · [条目](../papers/siggraph-asia/2026/seamflow-structure-aware-flow-matching-on-edge-probabilities-for-artist-like-uv-unwrapping.md) · [PDF](https://arxiv.org/pdf/2609.04751)

SeamFlow 把网格切割转为边上接缝概率的连续演化，结合局部拓扑和整体形状，让 UV 展开兼顾语义连贯性与低参数化畸变。

### [SiZeUp: Fast 3D Proxy from Aerial Images via Depth Ordinal Loss](https://doi.org/10.1145/3829340.3842244)

Conference · [条目](../papers/siggraph-asia/2026/sizeup-fast-3d-proxy-from-aerial-images-via-depth-ordinal-loss.md) · [PDF](https://arxiv.org/pdf/2608.22821)

SizeUp 将建筑轮廓沿高度拉伸，用斜视航拍图推断的相对深度顺序优化每栋楼的高度，省去稠密点云重建，城市建模速度提高 23 至 52 倍。

### [SNAP: 3D Portrait Pose Recommendation via Parametric Flow Matching](https://doi.org/10.1145/3829340.3842294)

Conference · [条目](../papers/siggraph-asia/2026/snap-3d-portrait-pose-recommendation-via-parametric-flow-matching.md)

SNAP 从空景照片中提取颜色和深度特征，再用分层流匹配生成多套三维人体姿势参数，为人像拍摄推荐与现场空间相符的动作。

### [Spatial-Temporal State Propagation Autoregressive Model for 4D Object Generation](https://doi.org/10.1145/3829340.3842185)

Conference · [条目](../papers/siggraph-asia/2026/spatial-temporal-state-propagation-autoregressive-model-for-4d-object-generation.md) · [PDF](https://arxiv.org/pdf/2602.18830)

4DSTAR 按时间分组预测动态物体的离散编码，持续汇总历史帧的时空信息来引导下一组生成，再解码成随时间连贯变化的三维高斯。

### [SpatialCrafter: Single-Image World Modeling with Generative 3D Proxies](https://doi.org/10.1145/3829340.3842158)

Conference · [条目](../papers/siggraph-asia/2026/spatialcrafter-single-image-world-modeling-with-generative-3d-proxies.md) · [PDF](https://arxiv.org/pdf/2608.27073)

从单张图像生成可漫游场景时，SpatialCrafter 先用点锚定全局三维结构，再让视频扩散模型补充纹理，减轻快速转动相机时的场景漂移。

### [SymTRELLIS: Symmetry-Enforced Voxel Latents for 3D Generation](https://doi.org/10.1145/3829340.3842157)

Conference · [条目](../papers/siggraph-asia/2026/symtrellis-symmetry-enforced-voxel-latents-for-3d-generation.md) · [PDF](https://arxiv.org/pdf/2606.04108)

SymTRELLIS 在每步生成时对旋转或镜像等价的体素流速取平均，让用户能指定三维物体的对称阶数，无需重训基础生成模型。

### [TempFit: Panoptic Symbol Spotting via Template Fitting](https://doi.org/10.1145/3842584)

Journal · [条目](../papers/siggraph-asia/2026/tempfit-panoptic-symbol-spotting-via-template-fitting.md) · [PDF](https://arxiv.org/pdf/2610.17776)

TempFit 从模板库检索完整符号并在 CAD 图纸中对齐位置与姿态，减少将相距很远的图元误归为同一符号或将完整符号拆散的情况。

### [TiCHPolyU: Polygonal Urban Reconstruction via Tight Convex Hull](https://doi.org/10.1145/3842555)

Journal · [条目](../papers/siggraph-asia/2026/tichpolyu-polygonal-urban-reconstruction-via-tight-convex-hull.md)

从地面向上构造贴合建筑群的紧致凸包作为整体轮廓，再通过空间分区补回几何细节，以较少的多边形记录城市建筑。

### [Tight Quad-Dominant Tri-Quad Cage Construction for 3D Shapes](https://doi.org/10.1145/3842589)

Journal · [条目](../papers/siggraph-asia/2026/tight-quad-dominant-tri-quad-cage-construction-for-3d-shapes.md)

从有符号距离场提取外偏移面，分步简化拓扑和优化形状，每次更新都检查碰撞与自交，得到贴合物体、以四边形为主的变形笼。

### [Topology-First B-Rep Meshing](https://doi.org/10.1145/3842547)

Journal · [条目](../papers/siggraph-asia/2026/topology-first-b-rep-meshing.md) · [PDF](https://arxiv.org/pdf/2604.02141)

把 CAD 边界表示中的拓扑关系固定下来，再按几何容差和目标边长控制网格精度与密度，避免近似曲面交线时丢失原有邻接关系。

### [TopoSurfel: Closing the Loop between Gaussian Surfels and Meshes for Surface Reconstruction](https://doi.org/10.1145/3842512)

Journal · [条目](../papers/siggraph-asia/2026/toposurfel-closing-the-loop-between-gaussian-surfels-and-meshes-for-surface-reconstruction.md) · [PDF](https://arxiv.org/pdf/2608.20687)

TopoSurfel 在优化中从高斯面元提取连续网格，再利用网格法线和几何形状调整面元方向与密度，减少遮挡区和弱纹理区的悬浮点与孔洞。

### [TORO Curves: G^2 Interpolating Curve with Maximum Curvature Control](https://doi.org/10.1145/3842551)

Journal · [条目](../papers/siggraph-asia/2026/toro-curves-g-2-interpolating-curve-with-maximum-curvature-control.md)

TORO 曲线用两种偏移曲线分别处理拐点过渡和曲率同号的区段，让设计师局部指定控制点曲率，同时保持二阶几何连续。

### [Track4D-Calib: Track-Driven Geometric Closure for 4D Camera-Array Calibration](https://doi.org/10.1145/3829340.3842348)

Conference · [条目](../papers/siggraph-asia/2026/track4d-calib-track-driven-geometric-closure-for-4d-camera-array-calibration.md)

Track4D-Calib 用跨帧、跨视角的点轨迹把固定相机与跟拍相机对齐到同一坐标系，再以留出轨迹的重投影误差检验移动相机位姿。

### [TwinRecon: Unposed Generative Reconstruction via Coupled Shape-Pointmap Diffusion](https://doi.org/10.1145/3829340.3842183)

Conference · [条目](../papers/siggraph-asia/2026/twinrecon-unposed-generative-reconstruction-via-coupled-shape-pointmap-diffusion.md)

TwinRecon 让三维形状和逐像素三维点图联合去噪，利用少量未标定位姿的照片约束可见部分，用整体形状补全遮挡区域并恢复相机位姿。

### [UVFaceFusion: Fast Multi-view Topologically Consistent Face Reconstruction in the Wild via UV-space Neural Fusion](https://doi.org/10.1145/3842523)

Journal · [条目](../papers/siggraph-asia/2026/uvfacefusion-fast-multi-view-topologically-consistent-face-reconstruction-in-the-wild-via.md) · [PDF](https://arxiv.org/pdf/2607.18798)

把多视角人脸的三维点图映射到统一的 UV 空间，通过可见区域掩码引导融合，再按指定拓扑采样出适合动画的人脸网格。

### [Validity-Assured Regeneration of Parametric Solid Modeling](https://doi.org/10.1145/3829340.3842251)

Conference · [条目](../papers/siggraph-asia/2026/validity-assured-regeneration-of-parametric-solid-modeling.md)

为了加快参数修改后的实体模型重建，作者提出两条局部性判据来识别可复用的中间结果，并从理论上证明跳过这些计算仍能保证重建正确。

### [VDAWorld: World Modelling via VLM-Directed Abstraction and Simulation](https://doi.org/10.1145/3829340.3842272)

Conference · [条目](../papers/siggraph-asia/2026/vdaworld-world-modelling-via-vlm-directed-abstraction-and-simulation.md) · [PDF](https://arxiv.org/pdf/2512.11061)

VDAWorld 根据图片和文字描述选择视觉工具，提炼可计算的二维或三维场景，再为它匹配刚体或流体模拟器来预测后续运动。

### [Voronoi Scissors: Approximate Dissection of 2D Shapes with Continuous Optimization](https://doi.org/10.1145/3829340.3842173)

Conference · [条目](../papers/siggraph-asia/2026/voronoi-scissors-approximate-dissection-of-2d-shapes-with-continuous-optimization.md)

要让同一套拼片拼出多种平面图形，Voronoi Scissors 先连续优化初始分割，再全局求解各片的刚性摆放，保证重排后互不重叠。

### [X-CAMReg: Cross-Pose Camera-Group Registration for Multi-Pose Object Reconstruction](https://doi.org/10.1145/3829340.3842371)

Conference · [条目](../papers/siggraph-asia/2026/x-camreg-cross-pose-camera-group-registration-for-multi-pose-object-reconstruction.md)

X-CAMReg 先在物体的每种摆放姿态下独立估计相机，再借助三维基础模型和轮廓共识跨组配准，让翻面拍摄的照片也能用于高斯重建。


## 计算成像与图像视频生成（73 篇）

[返回方向索引](#按方向浏览)

### [4DAnyone: Create Anyone in 4D from a Casual Monocular Video](https://doi.org/10.1145/3829340.3842274)

Conference · [条目](../papers/siggraph-asia/2026/4danyone-create-anyone-in-4d-from-a-casual-monocular-video.md) · [PDF](https://arxiv.org/pdf/2608.20335)

4DAnyone 把参考视图压缩到固定长度，并在视频去噪时轮换目标视角分组，减少多视角结构漂移，让单目视频更适合重建动态人体。

### [ABACUS: Adapting Unified Foundation Model for Count Image Understanding and Generation](https://doi.org/10.1145/3842572)

Journal · [条目](../papers/siggraph-asia/2026/abacus-adapting-unified-foundation-model-for-count-image-understanding-and-generation.md) · [PDF](https://arxiv.org/pdf/2606.23835)

ABACUS 按物体密度放大图像区域，专门处理裁剪边界处的漏计和重复计数，再利用计数能力指导模型生成物体数量符合要求的图像。

### [Act2Cut: Continuous Multi-Shot Video Narrative Match on Action-Cut](https://doi.org/10.1145/3829340.3842179)

Conference · [条目](../papers/siggraph-asia/2026/act2cut-continuous-multi-shot-video-narrative-match-on-action-cut.md)

为防止切换镜头时人物重新做一遍动作，Act2Cut 分层编码整段叙事与单镜头时间，并显式约束前一镜头尾帧和下一镜头首帧的动作连续性。

### [An Eternal Irradiance Camera](https://doi.org/10.1145/3829340.3842234)

Conference · [条目](../papers/siggraph-asia/2026/an-eternal-irradiance-camera.md) · [PDF](https://arxiv.org/pdf/2609.23161)

FluxCam 用球面上的 49 个探测器采样并重建全向辐照度，在光线充足的室内仅靠入射光供电，就能每秒无线传输 30 帧测量数据。

### [AnyStitch: Generative Large Parallax Image Stitching](https://doi.org/10.1145/3842587)

Journal · [条目](../papers/siggraph-asia/2026/anystitch-generative-large-parallax-image-stitching.md) · [PDF](https://arxiv.org/pdf/2611.37898)

AnyStitch 用三维几何关系把多张大视差照片对应到全景画布，再分区域自回归生成画面，支持调整目标视角、投影方式和分辨率。

### [Asynchronous Multimodal View Synthesis with Probabilistic Temporal Encoding](https://doi.org/10.1145/3829340.3842258)

Conference · [条目](../papers/siggraph-asia/2026/asynchronous-multimodal-view-synthesis-with-probabilistic-temporal-encoding.md)

面对位置分散且采样频率不同的彩色相机和事件相机，作者将每次观测编码为采集时段上的概率分布，实现快速运动场景的时空插值与新视角合成。

### [AuraLuxMuse: Adaptive Fusion Modeling for Aesthetic Stage Lighting Design with Music and Expert Guidance](https://doi.org/10.1145/3829340.3842259)

Conference · [条目](../papers/siggraph-asia/2026/auraluxmuse-adaptive-fusion-modeling-for-aesthetic-stage-lighting-design-with-music-and-ex.md) · [PDF](https://arxiv.org/pdf/2610.11792)

AuraLuxMuse 从音乐与专业灯光指令的配对数据中学习检索，结合设计师的风格偏好和目标舞台灯具，将匹配的灯光变化转换成可编辑的控制序列。

### [Beyond Pixels: Visual Metaphor Transfer via Schema-Driven Agentic Reasoning](https://doi.org/10.1145/3829340.3842174)

Conference · [条目](../papers/siggraph-asia/2026/beyond-pixels-visual-metaphor-transfer-via-schema-driven-agentic-reasoning.md) · [PDF](https://arxiv.org/pdf/2602.01335)

为了把参考图的视觉隐喻迁移到新主题，多个智能体先提取与具体物体无关的关系，再选择新的视觉载体，生成后逐层检查类比是否成立。

### [CanvasComposer: Personalized Group Photo Generation via a Multi-Reference Canvas](https://doi.org/10.1145/3829340.3842194)

Conference · [条目](../papers/siggraph-asia/2026/canvascomposer-personalized-group-photo-generation-via-a-multi-reference-canvas.md) · [PDF](https://arxiv.org/pdf/2510.20820)

CanvasComposer 让用户把每个人的透明背景剪影分层摆上画布，即使互相遮挡也保留各自的参考信息，再将不同照片中的人物融合成一张合影。

### [Capturing Rich Details of Human Eyes](https://doi.org/10.1145/3842575)

Journal · [条目](../papers/siggraph-asia/2026/capturing-rich-details-of-human-eyes.md)

结合多视角和不同视线方向的照片重建巩膜，用高光和同心环反射恢复角膜形状，再沿折射光线估计虹膜的颜色与细微起伏。

### [Cascaded Non-Line-of-Sight Imaging](https://doi.org/10.1145/3842503)

Journal · [条目](../papers/siggraph-asia/2026/cascaded-non-line-of-sight-imaging.md) · [PDF](https://arxiv.org/pdf/2609.16017)

用可见墙上测得的光脉冲响应推算隐藏墙的响应，再借助四次和五次反射的光子，重建藏在两道拐角后的物体。

### [Compact Split-Lohmann Lens via Dual-domain Phase Optimization](https://doi.org/10.1145/3829340.3842337)

Conference · [条目](../papers/siggraph-asia/2026/compact-split-lohmann-lens-via-dual-domain-phase-optimization.md)

以单块相位板和优化后的空间光调制器相位替代复杂中继光路，让近眼显示器在支持多焦面成像的同时将光路缩短 25%。

### [Compositional Video Generation via Inference-Time Guidance](https://doi.org/10.1145/3829340.3842277)

Conference · [条目](../papers/siggraph-asia/2026/compositional-video-generation-via-inference-time-guidance.md) · [PDF](https://arxiv.org/pdf/2605.14988)

用轻量分类器读取视频扩散模型的交叉注意力，在去噪早期用分类梯度纠正物体、属性和动作的错配，生成器参数保持冻结。

### [Controllable Virtual Try-On via Video Generative Models](https://doi.org/10.1145/3829340.3842370)

Conference · [条目](../papers/siggraph-asia/2026/controllable-virtual-try-on-via-video-generative-models.md)

VTONeXt 将虚拟试衣设计成一段视频，以人物原图和衣物初步对齐图作为前两帧，在末帧生成贴合原有姿势与体型的穿着效果。

### [CRAFT: Constrained Reward via Attention Fine-Tuning for Subject Personalization without Composed Targets](https://doi.org/10.1145/3829340.3842238)

Conference · [条目](../papers/siggraph-asia/2026/craft-constrained-reward-via-attention-fine-tuning-for-subject-personalization-without-com.md) · [PDF](https://arxiv.org/pdf/2608.14403)

CRAFT 只用一万张参考图及主体掩码训练，通过注意力奖励把提示词对准相应主体，再分区域检查身份一致性，省去合成新场景目标图的成本。

### [CuCaT: Cut-Structured Camera Trajectory Generation for Dance Music Videos](https://doi.org/10.1145/3829340.3842347)

Conference · [条目](../papers/siggraph-asia/2026/cucat-cut-structured-camera-trajectory-generation-for-dance-music-videos.md)

CuCaT 将舞蹈视频的连续运镜与切镜时刻分开建模，围绕舞者规划景别和视角，兼顾视角变化、镜头内的运动连续性和舞者可见度。

### [DiffusionOPD: A Unified Perspective of On-Policy Distillation in Diffusion Models](https://doi.org/10.1145/3829340.3842368)

Conference · [条目](../papers/siggraph-asia/2026/diffusionopd-a-unified-perspective-of-on-policy-distillation-in-diffusion-models.md) · [PDF](https://arxiv.org/pdf/2605.15055)

DiffusionOPD 让多个专长不同的教师模型沿学生自己的去噪轨迹逐步指导它，用解析的分布匹配目标减少多任务训练中的相互干扰。

### [Dual-Camera Multi-Reference Smartphone Super-Resolution](https://doi.org/10.1145/3829340.3842303)

Conference · [条目](../papers/siggraph-asia/2026/dual-camera-multi-reference-smartphone-super-resolution.md) · [PDF](https://arxiv.org/pdf/2611.41664)

将手机广角照片与最多 36 张长焦照片对齐，在匹配可靠处迁移高清细节，在错位处用扩散模型修补，合成最高 15K×20K 的图像。

### [EgoPlay: Event-Triggered Video Editing for Egocentric Streams](https://doi.org/10.1145/3829340.3842276)

Conference · [条目](../papers/siggraph-asia/2026/egoplay-event-triggered-video-editing-for-egocentric-streams.md) · [PDF](https://arxiv.org/pdf/2607.24560)

EgoPlay 联合学习第一人称视频中的事件识别和画面编辑，等指定事件真的发生才修改后续帧，并保留触发前的原始画面。

### [Encore: Infinite Audio-Video Generation with Adaptive Signal Routing](https://doi.org/10.1145/3829340.3842154)

Conference · [条目](../papers/siggraph-asia/2026/encore-infinite-audio-video-generation-with-adaptive-signal-routing.md) · [PDF](https://arxiv.org/pdf/2609.04249)

为让长视频续写时声画持续同步，Encore 在相邻片段间传递上下文，并动态调整模型对局部信息与全局音视频参考的依赖。

### [EVA01: Unified Native 3D Understanding and Generation via Mixture-of-Transformers](https://doi.org/10.1145/3842532)

Journal · [条目](../papers/siggraph-asia/2026/eva01-unified-native-3d-understanding-and-generation-via-mixture-of-transformers.md) · [PDF](https://arxiv.org/pdf/2605.16745)

EVA01 让网格与文字进入同一个多模态序列，通过共享注意力连接理解和生成模块，使模型能在多轮编辑中保留原物体的特征。

### [Evaluation-Verification Reward for Consistent Multi-Reference Image Editing](https://doi.org/10.1145/3829340.3842333)

Conference · [条目](../papers/siggraph-asia/2026/evaluation-verification-reward-for-consistent-multi-reference-image-editing.md) · [PDF](https://arxiv.org/pdf/2607.29025)

针对多参考图编辑中的外观不一致，先让评估模型分维度提出判断，再由独立模型寻找画面证据逐项核实，生成细粒度强化学习奖励。

### [FlowAR-BRep: Interleaved Autoregression and Flow Matching for Single-Stage B-Rep Generation](https://doi.org/10.1145/3829340.3842332)

Conference · [条目](../papers/siggraph-asia/2026/flowar-brep-interleaved-autoregression-and-flow-matching-for-single-stage-b-rep-generation.md)

FlowAR-BRep 交替用自回归模型生成拓扑、用流匹配预测连续几何，再通过在线校验和局部回溯减少生成 CAD 实体时的结构矛盾。

### [Generating HDR Video from SDR Video](https://doi.org/10.1145/3829340.3842206)

Conference · [条目](../papers/siggraph-asia/2026/generating-hdr-video-from-sdr-video.md) · [PDF](https://arxiv.org/pdf/2605.14703)

为把普通 SDR 视频转换成 HDR，模型先从单段素材预测多档曝光的线性视频，再学习逐帧融合这些曝光，兼顾阴影纹理与高光细节。

### [Geometry-Instructed Video Editing](https://doi.org/10.1145/3829340.3842304)

Conference · [条目](../papers/siggraph-asia/2026/geometry-instructed-video-editing.md) · [PDF](https://arxiv.org/pdf/2606.24225)

GIVE 用深度框和朝向框记录视频中物体编辑前后的三维状态，让平移、缩放或旋转后的阴影与倒影也随物体同步变化。

### [HarmonyText: Harmonious Scene Text Editing via Reverse-to-Refined Pair Synthesis and Region-Decoupled Frequency Learning](https://doi.org/10.1145/3829340.3842375)

Conference · [条目](../papers/siggraph-asia/2026/harmonytext-harmonious-scene-text-editing-via-reverse-to-refined-pair-synthesis-and-region.md) · [PDF](https://arxiv.org/pdf/2611.17733)

HarmonyText 用编辑目标监督文字区域、用原图约束背景，再通过多级小波损失保留笔画边缘和局部纹理，让用户仅凭文字指令就能改字。

### [HoOPOE: A Holography-Optimized Perceptual ObjectivE function](https://doi.org/10.1145/3829340.3842313)

Conference · [条目](../papers/siggraph-asia/2026/hoopoe-a-holography-optimized-perceptual-objective-function.md) · [PDF](https://arxiv.org/pdf/2610.17474)

HoOPOE 根据人眼对时空频率和颜色的敏感度设计全息优化目标，把难以消除的散斑分配到不易察觉的视觉通道。

### [ID-V2V: Identity-Preserving Video Restylization](https://doi.org/10.1145/3829340.3842322)

Conference · [条目](../papers/siggraph-asia/2026/id-v2v-identity-preserving-video-restylization.md) · [PDF](https://arxiv.org/pdf/2607.22830)

ID-V2V 将人脸区域的身份保持建模为视频重光照，再用编辑后的关键帧引导场景风格变化，尽量保留原表演的表情、视线与口型。

### [ImageUnwrap: Single-View Dense UV Parameterization for Controllable Material Editing](https://doi.org/10.1145/3829340.3842254)

Conference · [条目](../papers/siggraph-asia/2026/imageunwrap-single-view-dense-uv-parameterization-for-controllable-material-editing.md)

ImageUnwrap 从单张照片预测允许在边界处断开的稠密 UV 坐标，让用户直接旋转、缩放和平铺纹理，更换材质时仍贴合曲面的局部起伏。

### [IndusFuse: Contour-Guided Creative Synthesis for Industrial Design](https://doi.org/10.1145/3829340.3842335)

Conference · [条目](../papers/siggraph-asia/2026/indusfuse-contour-guided-creative-synthesis-for-industrial-design.md)

IndusFuse 在两个扩散模型的深层特征间融合产品概念，并交换高频轮廓信息保留结构，再筛选兼顾造型创意和功能可行性的设计。

### [Inference-Time Pointwise Velocity for Diffusion Acceleration](https://doi.org/10.1145/3842513)

Journal · [条目](../papers/siggraph-asia/2026/inference-time-pointwise-velocity-for-diffusion-acceleration.md)

让扩散模型试探性地向前去噪一步，比较各位置前后的速度方向，方向稳定的区域便可加速，仍在变化的细节则按原节奏生成。

### [Instant Random Phase Holography with Parallax and Defocus Cues](https://doi.org/10.1145/3829340.3842293)

Conference · [条目](../papers/siggraph-asia/2026/instant-random-phase-holography-with-parallax-and-defocus-cues.md)

InstantRPH 通过调制目标振幅抑制随机相位全息图的散斑，用多平面图像和局部衍射卷积实时再现遮挡、视差与离焦模糊。

### [InstructAV2AV: Instruction-Guided Audio-Video Joint Editing](https://doi.org/10.1145/3829340.3842153)

Conference · [条目](../papers/siggraph-asia/2026/instructav2av-instruction-guided-audio-video-joint-editing.md) · [PDF](https://arxiv.org/pdf/2605.18467)

视频按指令修改后，原声也要跟着变，InstructAV2AV 用成对的音视频编辑样本训练门控注意力，让模型兼顾编辑指令和原片内容。

### [Keyframe-Centric State-Space Modeling for Burst Image Super-Resolution](https://doi.org/10.1145/3829340.3842160)

Conference · [条目](../papers/siggraph-asia/2026/keyframe-centric-state-space-modeling-for-burst-image-super-resolution.md) · [PDF](https://arxiv.org/pdf/2503.19634)

BurstMamba 把连拍超分辨率的大部分算力留给关键帧，轻量分支从其他帧提取亚像素信息，再借助小波引导优先补回高频细节。

### [Learned pi metalens for wide-field-of-view near-infrared imaging](https://doi.org/10.1145/3842569)

Journal · [条目](../papers/siggraph-asia/2026/learned-pi-metalens-for-wide-field-of-view-near-infrared-imaging.md)

放宽超透镜对完整相位覆盖的要求，显式模拟高透射微结构对入射角的响应，改善 100° 视场内近红外成像的边缘清晰度和聚焦效率均匀性。

### [LieOptics: A Ray-Free Framework for Optical Modeling and Analysis](https://doi.org/10.1145/3829340.3842359)

Conference · [条目](../papers/siggraph-asia/2026/lieoptics-a-ray-free-framework-for-optical-modeling-and-analysis.md)

LieOptics 将光学元件表示为作用于整束光线的李代数算子，组合后可追溯各表面对不同阶像差的贡献，便于诊断镜头成像问题。

### [Long-Form Interleaved Visual Story Generation with Context-Curated Unified Models](https://doi.org/10.1145/3829340.3842345)

Conference · [条目](../papers/siggraph-asia/2026/long-form-interleaved-visual-story-generation-with-context-curated-unified-models.md)

UniLongGen 在生成每幅故事插图前，自动找出最有用的历史文字与画面供模型参考，控制缓存开销并减少长篇叙事中的人物和画风变化。

### [Loopy: Seamless Video Loop Generation via Anchored Looping Shift of Positional Embedding](https://doi.org/10.1145/3842544)

Journal · [条目](../papers/siggraph-asia/2026/loopy-seamless-video-loop-generation-via-anchored-looping-shift-of-positional-embedding.md) · [PDF](https://arxiv.org/pdf/2608.23090)

Loopy 找出视频扩散模型中最能控制时间顺序的注意力层，以它为基准给其余各层施加不同的位置偏移，让生成视频的首尾自然衔接。

### [Marigold V2: Revisiting Diffusion Transformers for Monocular Depth Estimation](https://doi.org/10.1145/3842528)

Journal · [条目](../papers/siggraph-asia/2026/marigold-v2-revisiting-diffusion-transformers-for-monocular-depth-estimation.md) · [PDF](https://arxiv.org/pdf/2609.08084)

Marigold V2 结合语义特征对齐和两阶段微调，让多步图像生成模型一次推理就能从单张照片估计深度，保留发丝与树叶边缘的细节。

### [Memory-Guided B-Roll Generation from User Video Collections](https://doi.org/10.1145/3829340.3842282)

Conference · [条目](../papers/siggraph-asia/2026/memory-guided-b-roll-generation-from-user-video-collections.md) · [PDF](https://arxiv.org/pdf/2610.01884)

MemComposer 为私人视频中的人物、物体和场景建立索引，再逐镜检索参考帧并生成缺失的补充镜头，使新画面与原素材保持一致。

### [Mind-Brush: Integrating Agentic Cognitive Search and Reasoning into Image Generation](https://doi.org/10.1145/3829340.3842241)

Conference · [条目](../papers/siggraph-asia/2026/mind-brush-integrating-agentic-cognitive-search-and-reasoning-into-image-generation.md) · [PDF](https://arxiv.org/pdf/2602.01756)

遇到新近事件或冷门概念时，Mind-Brush 先拆解含糊的绘图要求，主动搜索图文证据并推断隐含约束，再生成有事实依据的画面。

### [Mise-en-Video: Fine-Grained 3D Control for Multi-Shot Video Generation](https://doi.org/10.1145/3829340.3842208)

Conference · [条目](../papers/siggraph-asia/2026/mise-en-video-fine-grained-3d-control-for-multi-shot-video-generation.md) · [PDF](https://arxiv.org/pdf/2610.26801)

Mise-en-Video 允许创作者逐镜头在三维空间安排主体的位置与朝向，再用空间布局引导和分层注意力生成叙事连贯的多镜头视频。

### [Modular Neural Image Signal Processing](https://doi.org/10.1145/3829340.3842331)

Conference · [条目](../papers/siggraph-asia/2026/modular-neural-image-signal-processing.md) · [PDF](https://arxiv.org/pdf/2512.08564)

有中间真值的相机成像模块分开训练，其余算子用专属损失约束各自职责，让神经成像管线能逐项调试、扩展风格和更换相机模块。

### [Mutual Forcing: Dual-Mode Self-Evolution for Fast Autoregressive Audio-Video Character Generation](https://doi.org/10.1145/3829340.3842196)

Conference · [条目](../papers/siggraph-asia/2026/mutual-forcing-dual-mode-self-evolution-for-fast-autoregressive-audio-video-character-gene.md) · [PDF](https://arxiv.org/pdf/2604.25819)

为加快角色音视频的流式生成，Mutual Forcing 让同一模型的多步模式指导少步模式，少步模式则提供训练历史，用 4 至 8 步维持长时声画同步。

### [OmniRecolor: Compositional Multimodal Image Recoloring via Diffusion Flow Composition](https://doi.org/10.1145/3829340.3842291)

Conference · [条目](../papers/siggraph-asia/2026/omnirecolor-compositional-multimodal-image-recoloring-via-diffusion-flow-composition.md)

OmniRecolor 把文字、调色板和参考图映射到共享空间，在推理时拆分并重组各条件的生成流，让用户能自由搭配多种换色要求。

### [PE-Field 4D: Video Generation Models as Canvas](https://doi.org/10.1145/3829340.3842362)

Conference · [条目](../papers/siggraph-asia/2026/pe-field-4d-video-generation-models-as-canvas.md) · [PDF](https://arxiv.org/pdf/2607.15667)

把参考帧特征按目标相机视角重投影，用深度区分投影位置重叠的内容，让视频扩散模型在相机移动时找到空间上对应的参考区域。

### [PhotoMaster: Learning Holistic Capture-Time Decisions for Guided Photography Reshooting](https://doi.org/10.1145/3842543)

Journal · [条目](../papers/siggraph-asia/2026/photomaster-learning-holistic-capture-time-decisions-for-guided-photography-reshooting.md)

PhotoMaster 从专业作品学习拍摄决策，把新手照片中的机位、光照等问题转成可执行的重拍步骤，并生成预览图展示调整后的效果。

### [PhysReflect: Geometry and Perception Guided Diffusion for Physically-Plausible Mirror Reflections](https://doi.org/10.1145/3829340.3842250)

Conference · [条目](../papers/siggraph-asia/2026/physreflect-geometry-and-perception-guided-diffusion-for-physically-plausible-mirror-refle.md) · [PDF](https://arxiv.org/pdf/2609.23442)

PhysReflect 在去噪训练时把预测结果解码回图像，用极线对应与轮廓投影校正镜中物体的位置和比例，再约束倒影的外观与光照一致性。

### [PhysStream: Streaming Physics-Grounded Video Generation with Structured Scene Memory and Fine-Grained Motion Control](https://doi.org/10.1145/3829340.3842176)

Conference · [条目](../papers/siggraph-asia/2026/physstream-streaming-physics-grounded-video-generation-with-structured-scene-memory-and-fi.md) · [PDF](https://arxiv.org/pdf/2609.17521)

PhysStream 根据已生成的画面持续更新物体位置和跟踪图，让用户在视频生成过程中随时给多个刚体施加速度变化，控制接下来的运动。

### [PIE-PS: Photometric Stereo from Physical Irradiance Event Streams](https://doi.org/10.1145/3829340.3842249)

Conference · [条目](../papers/siggraph-asia/2026/pie-ps-photometric-stereo-from-physical-irradiance-event-streams.md) · [PDF](https://arxiv.org/pdf/2610.08188)

PIE-PS 配对同一像素的相邻事件及对应光照方向，以带符号的事件率绕开未知对比度阈值，再由图网络筛选可靠观测，重建稠密表面法线。

### [Recurrent Dynamic Range Extension](https://doi.org/10.1145/3829340.3842175)

Conference · [条目](../papers/siggraph-asia/2026/recurrent-dynamic-range-extension.md) · [PDF](https://arxiv.org/pdf/2609.13135)

网络每次只把图像高光的动态范围扩展一档曝光，再循环执行以恢复完整 HDR，训练时重放中间状态以减轻多轮重建误差。

### [Refocusing Any Video: Temporally Consistent Video Refocusing for Dynamic Focal Planes](https://doi.org/10.1145/3829340.3842326)

Conference · [条目](../papers/siggraph-asia/2026/refocusing-any-video-temporally-consistent-video-refocusing-for-dynamic-focal-planes.md)

RAV 先约束帧间清晰度并恢复全焦视频，再按用户指定的焦平面重新渲染景深，让拍摄时反复转焦的镜头也能在后期平滑改焦。

### [SciForma: Structure-Faithful Generation of Scientific Diagrams](https://doi.org/10.1145/3829340.3842172)

Conference · [条目](../papers/siggraph-asia/2026/sciforma-structure-faithful-generation-of-scientific-diagrams.md) · [PDF](https://arxiv.org/pdf/2607.18091)

科学流程图里一根箭头指错就会改变含义，SciForma 分别检查组件、文字和箭头，训练时优先纠正最薄弱的一项，生成后继续逐项修补。

### [SDR-ToF: Million Optical Depth Samples per Second Using Software-Defined Radio](https://doi.org/10.1145/3842565)

Journal · [条目](../papers/siggraph-asia/2026/sdr-tof-million-optical-depth-samples-per-second-using-software-defined-radio.md)

用通用软件无线电设备同时调制激光并解调光电信号，从相位差估计距离，在每秒百万次采样下感知亚毫米级位移和表面振动。

### [Shedding Light: A Benchmark for Evaluating Lighting Understanding in Generative Image Models](https://doi.org/10.1145/3842579)

Journal · [条目](../papers/siggraph-asia/2026/shedding-light-a-benchmark-for-evaluating-lighting-understanding-in-generative-image-model.md) · [PDF](https://arxiv.org/pdf/2609.10787)

让生成模型在真实照片中补画充当光照探针的物体，再与实拍探针对照，从方向、颜色和辐亮度分布量化模型能否复现现场光照。

### [ShotVerse: Advancing Cinematic Camera Control for Text-Driven Multi-Shot Video Creation](https://doi.org/10.1145/3829340.3842163)

Conference · [条目](../papers/siggraph-asia/2026/shotverse-advancing-cinematic-camera-control-for-text-driven-multi-shot-video-creation.md) · [PDF](https://arxiv.org/pdf/2603.11421)

ShotVerse 先让视觉语言模型根据文字在统一坐标系中规划多镜头运镜轨迹，再由相机适配器引导视频生成，减少切换镜头时的空间错位。

### [SIA: Selective Image Analogy](https://doi.org/10.1145/3829340.3842205)

Conference · [条目](../papers/siggraph-asia/2026/sia-selective-image-analogy.md) · [PDF](https://arxiv.org/pdf/2611.33894)

当一组修图前后对照包含多项改动时，SIA 用掩码引导的门控和文本概念抑制过滤掉不需要的编辑，让用户自由组合要迁移的效果。

### [SketchFlow: Zero-Shot Vector Sketch Generation via GMM Prior Flow in CLIP Latent Space](https://doi.org/10.1145/3829340.3842307)

Conference · [条目](../papers/siggraph-asia/2026/sketchflow-zero-shot-vector-sketch-generation-via-gmm-prior-flow-in-clip-latent-space.md) · [PDF](https://arxiv.org/pdf/2608.21659)

SketchFlow 在 CLIP 空间把文字类别表示为高斯混合分布，经最优传输流匹配得到草图特征，再解码为笔画轨迹，可绘制未见类别。

### [Smart-Insertion-V: Photorealistic Video Insertion via a Closed-Loop Feedback Dual-Stream Framework](https://doi.org/10.1145/3829340.3842168)

Conference · [条目](../papers/siggraph-asia/2026/smart-insertion-v-photorealistic-video-insertion-via-a-closed-loop-feedback-dual-stream-fr.md) · [PDF](https://arxiv.org/pdf/2605.23891)

参考物体与视频风格相差较大时，双分支模型同步执行图像风格转换与视频插入，借助闭环反馈调整外观，无需用户绘制掩码。

### [Star4D: Real-Time Interactive 4D Scene Generation via Spatiotemporal Autoregressive Modeling](https://doi.org/10.1145/3829340.3842232)

Conference · [条目](../papers/siggraph-asia/2026/star4d-real-time-interactive-4d-scene-generation-via-spatiotemporal-autoregressive-modelin.md)

Star4D 从单目参考视频构建可实时漫游的动态场景，结合时空缓存与显式空间引导控制相机，并用实拍数据参与蒸馏以改善画面真实感。

### [Steering Diffusion Models via Color-Activating Noise Patches for Controllable Image Synthesis](https://doi.org/10.1145/3842498)

Journal · [条目](../papers/siggraph-asia/2026/steering-diffusion-models-via-color-activating-noise-patches-for-controllable-image-synthe.md)

从扩散模型的初始噪声里挑出能稳定响应特定颜色词的局部图块，生成时把它们放到目标位置，就能同时引导物体的颜色和布局。

### [StreamChar: Long-Horizon Streaming Character Audio-Video Generation with Decoupled Orchestration](https://doi.org/10.1145/3829340.3842221)

Conference · [条目](../papers/siggraph-asia/2026/streamchar-long-horizon-streaming-character-audio-video-generation-with-decoupled-orchestr.md) · [PDF](https://arxiv.org/pdf/2605.25659)

StreamChar 让语言模型按台词和历史内容规划逐帧音频条件，再分段生成声画，借助进度指针和长期视觉参考减少漏读与角色外观漂移。

### [Streaming Video Generation with Streaming Force Control](https://doi.org/10.1145/3829340.3842318)

Conference · [条目](../papers/siggraph-asia/2026/streaming-video-generation-with-streaming-force-control.md) · [PDF](https://arxiv.org/pdf/2606.07508)

StreamForce 把不断变化的局部力和全局力编码为统一控制信号，让自回归模型边接收施力指令边生成视频，单卡最高达每秒 16.6 帧。

### [StructSVG: Tree-Graph Guided Multi-Agent Text-to-SVG Generation](https://doi.org/10.1145/3829340.3842365)

Conference · [条目](../papers/siggraph-asia/2026/structsvg-tree-graph-guided-multi-agent-text-to-svg-generation.md)

StructSVG 用语义树将文字拆成可编辑的图形部件，再用拓扑图描述遮挡顺序和空间关系，让多个智能体协作生成层次清晰的 SVG。

### [Structure–Color Disentangled Anime Hair Synthesis via Flow Line](https://doi.org/10.1145/3829340.3842227)

Conference · [条目](../papers/siggraph-asia/2026/structurecolor-disentangled-anime-hair-synthesis-via-flow-line.md)

几笔带颜色的流线就能指定动漫发束的走向与配色，双分支 LoRA 配合分区监督，减少发型结构和发色在生成时的相互干扰。

### [SwiftFusion: Towards Motion-Robust and Efficient 4K HDR Fusion](https://doi.org/10.1145/3842557)

Journal · [条目](../papers/siggraph-asia/2026/swiftfusion-towards-motion-robust-and-efficient-4k-hdr-fusion.md)

SwiftFusion 把多曝光照片当作视频序列，先在低分辨率下处理大幅运动引起的重影，再借助原图的高频细节还原 4K 高动态范围图像。

### [Tele360: Real-Time Feed-forward Human Reconstruction from Sparse Unposed Cameras](https://doi.org/10.1145/3842578)

Journal · [条目](../papers/siggraph-asia/2026/tele360-real-time-feed-forward-human-reconstruction-from-sparse-unposed-cameras.md) · [PDF](https://arxiv.org/pdf/2609.15032)

Tele360 用少数几路未标定机位的视频同步估计相机位姿和人体三维高斯，在单张消费级显卡上实现每秒超过 25 帧的 2K 自由视点渲染。

### [Test-Time Scaling for Video Diffusion Models via Diagnosis-Guided Candidate Recycling](https://doi.org/10.1145/3842526)

Journal · [条目](../papers/siggraph-asia/2026/test-time-scaling-for-video-diffusion-models-via-diagnosis-guided-candidate-recycling.md) · [PDF](https://arxiv.org/pdf/2608.29322)

GEARS 从关键帧和多项评分诊断候选视频的问题，生成针对性的修复指令，把仍有可用动作或构图的片段修好后送回搜索池。

### [The World is Your Canvas: Painting Promptable Events with Reference Images, Trajectories, and Text](https://doi.org/10.1145/3829340.3842302)

Conference · [条目](../papers/siggraph-asia/2026/the-world-is-your-canvas-painting-promptable-events-with-reference-images-trajectories-and.md) · [PDF](https://arxiv.org/pdf/2512.16924)

WorldCanvas 用参考图指定角色外观，用轨迹规定出场时间、位置和可见性，再用文字描述交互，让单张图像演变成可控的多角色事件。

### [TokenDial: Continuous Attribute Control for Text-to-Video Generation in Visual Dial Space](https://doi.org/10.1145/3842548)

Journal · [条目](../papers/siggraph-asia/2026/tokendial-continuous-attribute-control-for-text-to-video-generation-in-visual-dial-space.md) · [PDF](https://arxiv.org/pdf/2603.27520)

冻结视频生成模型，只学习可叠加到视觉特征上的属性方向，让用户像调滑杆一样在指定时空范围内改变人物年龄或奔跑速度。

### [Uncertainty DMD: Restoring Diversity in Few-Step Autoregressive Video Distillation](https://doi.org/10.1145/3829340.3842228)

Conference · [条目](../papers/siggraph-asia/2026/uncertainty-dmd-restoring-diversity-in-few-step-autoregressive-video-distillation.md) · [PDF](https://arxiv.org/pdf/2609.11265)

少步蒸馏容易让不同噪声生成近乎相同的开头，Uncertainty DMD 扰动首段采样时刻并随机写入后续缓存，恢复自回归视频的动作多样性。

### [Unified Long-Short Flow Maps for Fast Generation](https://doi.org/10.1145/3829340.3842248)

Conference · [条目](../papers/siggraph-asia/2026/unified-long-short-flow-maps-for-fast-generation.md)

为给少步生成提供直接监督，作者把长程输运拆成远距离映射和靠近数据分布的短程映射，用末段可解析求得的局部回归解指导长程学习。

### [Wave Casting for Hybrid-Scene Interactive Holography](https://doi.org/10.1145/3829340.3842287)

Conference · [条目](../papers/siggraph-asia/2026/wave-casting-for-hybrid-scene-interactive-holography.md)

WaveCast 让光线穿过高斯和三角网格组成的混合场景，将遮挡、透射、反射与折射的贡献转成局部波前，相干叠加生成全息图。


## 动画与角色控制（52 篇）

[返回方向索引](#按方向浏览)

### [Length-varying Neural Motion Stitching via Cluster Transition Graph](https://doi.org/10.1145/3842516)

Journal · **Honorable Mention** · [条目](../papers/siggraph-asia/2026/length-varying-neural-motion-stitching-via-cluster-transition-graph.md) · [PDF](https://arxiv.org/pdf/2609.37167)

在动作聚类构成的有向图中搜索可行路径，让路径同时决定过渡时长和姿势引导序列，使爬行与投篮等差异较大的动作也能自然衔接。

### [A Unified Conditional Flow for Motion Generation, Editing, and Intra-Structural Retargeting](https://doi.org/10.1145/3842508)

Journal · [条目](../papers/siggraph-asia/2026/a-unified-conditional-flow-for-motion-generation-editing-and-intra-structural-retargeting.md) · [PDF](https://arxiv.org/pdf/2604.13427)

让同一个条件流模型同时接收文字与骨架，改写文字即可编辑动作，切换骨架则能把动作迁移给拓扑相同但骨长不同的角色。

### [AnyAct: Towards Human Reenactment of Character Motion From Video](https://doi.org/10.1145/3829340.3842180)

Conference · [条目](../papers/siggraph-asia/2026/anyact-towards-human-reenactment-of-character-motion-from-video.md) · [PDF](https://arxiv.org/pdf/2605.15497)

AnyAct 从单目视频里提取非人角色的稀疏二维关节运动，分开控制整体位移和局部动作，把不同身体结构的表演转成可编辑的人体动画。

### [Cartoon Motion Model](https://doi.org/10.1145/3829340.3842315)

Conference · [条目](../papers/siggraph-asia/2026/cartoon-motion-model.md)

从预训练人体动作模型出发，用筛选过的手工动画训练 ControlNet，再通过频域补全控制动作的夸张程度和对原表演的保留程度。

### [CLOTHO: Canonicalizing IMUs from Loose Inertial Garments for Accurate Human Motion Tracking](https://doi.org/10.1145/3842534)

Journal · [条目](../papers/siggraph-asia/2026/clotho-canonicalizing-imus-from-loose-inertial-garments-for-accurate-human-motion-tracking.md)

CLOTHO 将随宽松衣物晃动的惯性传感器读数还原为贴身佩戴时的信号，同时补全缺失测量并校正漂移，改善长时间动作跟踪。

### [CosmoH2G: A Hand-to-Gripper Transfer Dataset and Baseline Method for Object Manipulation with Complex Spatial Movements](https://doi.org/10.1145/3829340.3842182)

Conference · [条目](../papers/siggraph-asia/2026/cosmoh2g-a-hand-to-gripper-transfer-dataset-and-baseline-method-for-object-manipulation-wi.md) · [PDF](https://arxiv.org/pdf/2609.07498)

为让机器人夹爪模仿人手翻转物体，CosmoH2G 先预测抓取起止姿态，再补全连续轨迹，并用抓握和运动学约束校正累积的平移误差。

### [CustomDance: Customized 3D Dance Generation with Coarse-to-Fine Human-Centered Interactive Control](https://doi.org/10.1145/3829340.3842188)

Conference · [条目](../papers/siggraph-asia/2026/customdance-customized-3d-dance-generation-with-coarse-to-fine-human-centered-interactive.md) · [PDF](https://arxiv.org/pdf/2608.06722)

CustomDance 根据音乐和文字设定编舞的关键时刻，让用户从动作库挑选对应舞段，再用音乐引导的扩散模型补齐舞段之间的过渡。

### [DanceHMR: Hand-Aware Whole-Body Human Mesh Recovery from Monocular Videos](https://doi.org/10.1145/3829340.3842190)

Conference · [条目](../papers/siggraph-asia/2026/dancehmr-hand-aware-whole-body-human-mesh-recovery-from-monocular-videos.md) · [PDF](https://arxiv.org/pdf/2605.18102)

为缓解单目视频中手指动作抖动，DanceHMR 在同一时序网络内融合身体上下文与局部手部观测，并用近景增强适应只拍到上半身的画面。

### [DCGrasp: Distance-aware Controllable Grasp Generation](https://doi.org/10.1145/3829340.3842350)

Conference · [条目](../papers/siggraph-asia/2026/dcgrasp-distance-aware-controllable-grasp-generation.md) · [PDF](https://arxiv.org/pdf/2606.29924)

DCGrasp 先生成手部各顶点到物体表面的有符号距离和候选手势，再重点校正接近接触的区域，使抓握动作适应不同手型和物体尺寸。

### [Designing Animatable Stylized Characters with Multi-Layer 3D Gaussians](https://doi.org/10.1145/3829340.3842267)

Conference · [条目](../papers/siggraph-asia/2026/designing-animatable-stylized-characters-with-multi-layer-3d-gaussians.md)

将可变形网格与多层三维高斯结合，从单张手绘设定图生成绑定好骨骼的角色，让画师在调整姿态时也能分别控制线条和光照。

### [DirtyMoCap: Robust Motion Capture from Unconstrained Markers](https://doi.org/10.1145/3829340.3842330)

Conference · [条目](../papers/siggraph-asia/2026/dirtymocap-robust-motion-capture-from-unconstrained-markers.md) · [PDF](https://arxiv.org/pdf/2609.19927)

DirtyMoCap 借助人体关节和体表锚点追踪稀疏、杂乱的标记点，再用可学习的高斯牛顿求解器恢复动作，无需预设标记布局。

### [DynaConTalk: Wavelet-Constrained Diffusion for Long-Form and Controllable Holistic Co-Speech 3D Motion](https://doi.org/10.1145/3842553)

Journal · [条目](../papers/siggraph-asia/2026/dynacontalk-wavelet-constrained-diffusion-for-long-form-and-controllable-holistic-co-speec.md) · [PDF](https://arxiv.org/pdf/2610.09846)

DynaConTalk 用小波分开身体姿态、手势和表情的快慢变化，再按语境调节语音节奏与语义的影响，让长段讲话中的动作更连贯。

### [End-to-End Motion Capture for Arbitrary Skeletons](https://doi.org/10.1145/3842550)

Journal · [条目](../papers/siggraph-asia/2026/end-to-end-motion-capture-for-arbitrary-skeletons.md) · [PDF](https://arxiv.org/pdf/2604.28130)

从单目视频捕捉不同骨架的动作时，引入目标角色的一组参考姿态与旋转来确定局部坐标系，减少仅凭关节位置难以判断的骨轴扭转误差。

### [FaceRiff: Data-Efficient Unified Text-to-3D Face Asset Synthesis via Geometric Conditioning](https://doi.org/10.1145/3829340.3842358)

Conference · [条目](../papers/siggraph-asia/2026/faceriff-data-efficient-unified-text-to-3d-face-asset-synthesis-via-geometric-conditioning.md) · [PDF](https://arxiv.org/pdf/2611.21867)

FaceRiff 用 UV 法线图引导扩散模型，仅凭两千份扫描数据微调，就能按文字生成拓扑一致的人脸网格、反照率和毛孔级位移贴图。

### [GaussiAnimate: Rig Animatable Categories with Level of Dynamics](https://doi.org/10.1145/3829340.3842296)

Conference · [条目](../papers/siggraph-asia/2026/gaussianimate-rig-animatable-categories-with-level-of-dynamics.md) · [PDF](https://arxiv.org/pdf/2604.08547)

GaussiAnimate 从动态高斯中提取可控骨架和贴合表面的自由形骨骼，再按部位检索并混合已有动作，复现新姿态下的非刚性形变。

### [Generate Your Talking Avatar from Video Reference](https://doi.org/10.1145/3829340.3842286)

Conference · [条目](../papers/siggraph-asia/2026/generate-your-talking-avatar-from-video-reference.md) · [PDF](https://arxiv.org/pdf/2604.27918)

TAVR 从跨场景参考视频中挑选有效特征，先学外观复现，再通过跨场景微调和身份奖励，让人物换到新背景说话时仍保持原貌。

### [GestureFlow: Streaming Co-Speech Gesture Generation Model](https://doi.org/10.1145/3829340.3842355)

Conference · [条目](../papers/siggraph-asia/2026/gestureflow-streaming-co-speech-gesture-generation-model.md)

GestureFlow 在滑动窗口内逐段去噪，并把模型自身的历史动作误差纳入训练，让全身手势随实时语音连续生成，减少片段衔接时的跳变。

### [HarmoHOI: Harmonizing Appearance and 3D Motion for Multi-view Hand-Object Interaction Synthesis](https://doi.org/10.1145/3829340.3842156)

Conference · [条目](../papers/siggraph-asia/2026/harmohoi-harmonizing-appearance-and-3d-motion-for-multi-view-hand-object-interaction-synth.md) · [PDF](https://arxiv.org/pdf/2607.17097)

为减少手持物体受遮挡时的多视角运动错位，HarmoHOI 把三维点轨迹编码成视频，与彩色视频联合去噪，并在全局坐标中校准运动尺度。

### [InstantMimic: A High Performance System for Learning Physics-based Skills in Seconds](https://doi.org/10.1145/3829340.3842170)

Conference · [条目](../papers/siggraph-asia/2026/instantmimic-a-high-performance-system-for-learning-physics-based-skills-in-seconds.md) · [PDF](https://arxiv.org/pdf/2609.09821)

InstantMimic 把物理仿真、环境计算、策略推理与更新都放在 GPU 上，减少零散内核调用和 CPU 访存，让角色在数秒内学会多种动作。

### [InterMASH: A Unified Geometric Representation for Grasp Synthesis](https://doi.org/10.1145/3829340.3842336)

Conference · [条目](../papers/siggraph-asia/2026/intermash-a-unified-geometric-representation-for-grasp-synthesis.md) · [PDF](https://arxiv.org/pdf/2609.18504)

InterMASH 在球面锚点用低阶球谐函数编码手、物体和接触几何，让不同形态的手共用抓握表示，并利用人手数据改进机械手抓取。

### [KeyTalking: Linguistic-Kinematic Keyframe Localization with Prior-Driven Parameter-Efficient Fine-Tuning and Hybrid Inference for Talking Head Generation](https://doi.org/10.1145/3829340.3842353)

Conference · [条目](../papers/siggraph-asia/2026/keytalking-linguistic-kinematic-keyframe-localization-with-prior-driven-parameter-efficien.md)

KeyTalking 依据语音规律和运动线索定位说话关键帧，先自回归确定长程动作，再分段并行细化，减少长视频中的身份漂移和误差累积。

### [KM-Speaker: Keypoint-Based Style Control for High-Quality Speech-Driven 3D Facial Animation and Dialogue Localization](https://doi.org/10.1145/3829340.3842295)

Conference · [条目](../papers/siggraph-asia/2026/km-speaker-keypoint-based-style-control-for-high-quality-speech-driven-3d-facial-animation.md) · [PDF](https://arxiv.org/pdf/2606.28568)

KM-Speaker 将语音驱动的口型与关键点控制的上半脸动作分开建模，配音时既能对齐新台词，又能逐帧保留原表演的神情。

### [LatentDance: Towards Realistic and Dynamic Character Animation via Identity-Aware Motion Representation](https://doi.org/10.1145/3829340.3842191)

Conference · [条目](../papers/siggraph-asia/2026/latentdance-towards-realistic-and-dynamic-character-animation-via-identity-aware-motion-re.md)

LatentDance 按姿态直接变形首帧的角色特征，借助关节信息补齐起初被遮挡的部位，再在后续帧中保持角色身份与外观。

### [Learning Kinematic Frequency-Aware Disentanglement for Motion Style Transfer and Editing](https://doi.org/10.1145/3829340.3842231)

Conference · [条目](../papers/siggraph-asia/2026/learning-kinematic-frequency-aware-disentanglement-for-motion-style-transfer-and-editing.md)

把关节运动分解为高、中、低频编码后，扩散模型能保留原有动作的整体轨迹，并单独迁移或夸张局部节奏、接触细节和次级运动。

### [Learning Realistic Athletic Sprinting Without Demonstrations](https://doi.org/10.1145/3829340.3842159)

Conference · [条目](../papers/siggraph-asia/2026/learning-realistic-athletic-sprinting-without-demonstrations.md) · [PDF](https://arxiv.org/pdf/2609.11083)

借助高速 GPU 肌肉仿真，强化学习策略直接控制肌肉激活，在没有动作示范的条件下学习百米冲刺，生成步态与短跑运动员的实测数据吻合。

### [LiveSVG: Zero-Shot SVG Animation via Video Generation](https://doi.org/10.1145/3829340.3842284)

Conference · [条目](../papers/siggraph-asia/2026/livesvg-zero-shot-svg-animation-via-video-generation.md) · [PDF](https://arxiv.org/pdf/2605.30174)

LiveSVG 先根据文字和原图生成参考视频，再用可微渲染拟合分组变换和贝塞尔控制点，让复杂的非刚性动作仍可用矢量工具编辑。

### [Make-It-Poseable: Feed-forward Latent Posing Model for 3D Characters](https://doi.org/10.1145/3829340.3842211)

Conference · [条目](../papers/siggraph-asia/2026/make-it-poseable-feed-forward-latent-posing-model-for-3d-characters.md) · [PDF](https://arxiv.org/pdf/2512.16767)

面对网格粘连或拓扑有缺陷的角色，Make-It-Poseable 在潜空间根据稠密姿态信息变形并补全几何，无需预先计算蒙皮权重。

### [MUSUBI: Musculoskeletal Control Using Torque-Space Exploration with Built-In Muscle Dynamics](https://doi.org/10.1145/3829340.3842169)

Conference · [条目](../papers/siggraph-asia/2026/musubi-musculoskeletal-control-using-torque-space-exploration-with-built-in-muscle-dynamic.md)

MUSUBI 在维度较低的关节力矩空间探索动作，把可微肌肉动力学嵌入控制策略，让相互拮抗的肌肉在端到端训练中学会协调发力。

### [MyoFLAME: Inverse-Physics Muscle Activation for Statistical 3D Face Models](https://doi.org/10.1145/3829340.3842189)

Conference · [条目](../papers/siggraph-asia/2026/myoflame-inverse-physics-muscle-activation-for-statistical-3d-face-models.md)

MyoFLAME 将有限元和环形肌肉收缩模型结合起来，从已有的 FLAME 面部参数估计 42 块肌肉的激活情况，并重建对应颅骨与皮肤表面。

### [Neural Codec for Skeletal Animation Compression](https://doi.org/10.1145/3829340.3842192)

Conference · [条目](../papers/siggraph-asia/2026/neural-codec-for-skeletal-animation-compression.md)

把局部关节运动曲线编码为首帧状态、傅里叶描述和稀疏时间锚点，共享解码器便可适配不同骨架，同等重建质量下压缩率最高达 ACL 的三倍。

### [Neural Face Manifolds: A Learned Space for Simulation-Ready Anatomical Face Models](https://doi.org/10.1145/3829340.3842339)

Conference · [条目](../papers/siggraph-asia/2026/neural-face-manifolds-a-learned-space-for-simulation-ready-anatomical-face-models.md)

在低维主成分人脸模型上学习非线性修正，减少生成新面孔时皮肤、组织和骨骼之间的自交与网格翻转，便于直接进行物理仿真。

### [OmniFaceRig: Fully Automatic Inner-Mouth-Aware Face Rigging Across Diverse 3D Character Topologies](https://doi.org/10.1145/3842582)

Journal · [条目](../papers/siggraph-asia/2026/omnifacerig-fully-automatic-inner-mouth-aware-face-rigging-across-diverse-3d-character-top.md) · [PDF](https://arxiv.org/pdf/2606.08043)

OmniFaceRig 为人物和不同口鼻形状的动物自动匹配面部模板，补建牙齿、牙龈和舌头，并在迁移表情形态时减少口腔与脸部穿插。

### [PadFoot: Synthesizing Detailed Foot Motion from Body Motion Capture](https://doi.org/10.1145/3829340.3842178)

Conference · [条目](../papers/siggraph-asia/2026/padfoot-synthesizing-detailed-foot-motion-from-body-motion-capture.md)

PadFoot 用分段足部模型给全身动捕补回脚趾蜷曲和前掌弯折，再将合成动作产生的虚拟鞋垫信号与真实传感器测量值对照。

### [Personalizing Causal Audio-Driven Facial Motion via Dynamic Multi-modal Retrieval](https://doi.org/10.1145/3829340.3842356)

Conference · [条目](../papers/siggraph-asia/2026/personalizing-causal-audio-driven-facial-motion-via-dynamic-multi-modal-retrieval.md) · [PDF](https://arxiv.org/pdf/2604.23692)

用当前语音和面部动作共同检索随手拍摄的参考片段，配合多时间尺度的动作编码，无需预读后续声音就能实时还原说话者的表情习惯。

### [PhysPony: Physics-Aware Global Horse Motion Reconstruction from In-the-Wild Videos](https://doi.org/10.1145/3829340.3842279)

Conference · [条目](../papers/siggraph-asia/2026/physpony-physics-aware-global-horse-motion-reconstruction-from-in-the-wild-videos.md)

PhysPony 先从单目视频估计马匹的全局轨迹和关节动作，再用动作捕捉数据训练的控制策略做物理细化，减少步态错乱和蹄部滑动。

### [ProAct: Harnessing Streaming Motion Generation and Agentic Reasoning for Realtime Embodied Social Interaction](https://doi.org/10.1145/3842576)

Journal · [条目](../papers/siggraph-asia/2026/proact-harnessing-streaming-motion-generation-and-agentic-reasoning-for-realtime-embodied.md) · [PDF](https://arxiv.org/pdf/2602.14048)

ProAct 让机器人持续生成自然的非语言动作，同时根据对话记忆和视觉信息判断何时应主动介入，再把意图融入正在进行的动作。

### [Real-Time Physics-Based IK for Motion Retargeting with Prop Interactions](https://doi.org/10.1145/3829340.3842201)

Conference · [条目](../papers/siggraph-asia/2026/real-time-physics-based-ik-for-motion-retargeting-with-prop-interactions.md)

体型差异会让角色重定向后握不住道具，作者把原动作中的相对距离转成适应新体型的约束，用物理仿真与逆运动学实时处理运动道具和碰撞。

### [ReCHOIR: Contact-guided Human Object Interaction Retargeting to Diverse Characters](https://doi.org/10.1145/3842567)

Journal · [条目](../papers/siggraph-asia/2026/rechoir-contact-guided-human-object-interaction-retargeting-to-diverse-characters.md) · [PDF](https://arxiv.org/pdf/2609.10982)

ReCHOIR 按身体部位编码动作，再用原有接触信息修正目标角色的姿势并预测物体轨迹，让不同身材的角色在合适时刻抓住同一物体。

### [RigIt: Precise Interactive Articulation of Objects in Images](https://doi.org/10.1145/3829340.3842367)

Conference · [条目](../papers/siggraph-asia/2026/rigit-precise-interactive-articulation-of-objects-in-images.md)

RigIt 为照片中选定的活动部件拟合三维包围框，用户拖动它指定转轴和幅度，再由投影线框引导扩散模型完成精确的局部编辑。

### [SCRIPT: Scalable Diffusion Policy with Multi-stage Training for Language-driven Physics-Based Humanoid Control](https://doi.org/10.1145/3829340.3842344)

Conference · [条目](../papers/siggraph-asia/2026/script-scalable-diffusion-policy-with-multi-stage-training-for-language-driven-physics-bas.md) · [PDF](https://arxiv.org/pdf/2605.22894)

SCRIPT 用联合注意力连接语言指令、物理状态与控制动作，保留近期细节并稀疏采样远期历史，再用物理和文本奖励改善长时人体控制。

### [SDF-Avatar: Animating Generative SDF Grids for One-Shot Avatar](https://doi.org/10.1145/3829340.3842243)

Conference · [条目](../papers/siggraph-asia/2026/sdf-avatar-animating-generative-sdf-grids-for-one-shot-avatar.md)

SDF-Avatar 把从单张图像生成的稀疏网格用作变形笼，让 SMPL-X 驱动网格坐标并固定潜在特征，使角色运动时仍能保持拓扑和表面细节。

### [Skinned Motion Retargeting via Artifact-driven Kinematic Prior Refinement](https://doi.org/10.1145/3842552)

Journal · [条目](../papers/siggraph-asia/2026/skinned-motion-retargeting-via-artifact-driven-kinematic-prior-refinement.md) · [PDF](https://arxiv.org/pdf/2609.06517)

将动作迁移到不同体型和骨架的角色后，检测目标网格上的自穿插，再用动作参数到顶点位置的雅可比矩阵反推关节调整量。

### [STEER: Steerable Dyadic Head Avatars](https://doi.org/10.1145/3829340.3842271)

Conference · [条目](../papers/siggraph-asia/2026/steer-steerable-dyadic-head-avatars.md) · [PDF](https://arxiv.org/pdf/2607.23840)

STEER 从双人对话中提取眼神接触、点头和情绪标签，用因果流匹配生成回应对方的头部动作，允许动画师逐项调控非语言行为。

### [Surface Keypoint Representation for Multi-Object and Articulated Human-Object Interaction Generation](https://doi.org/10.1145/3829340.3842328)

Conference · [条目](../papers/siggraph-asia/2026/surface-keypoint-representation-for-multi-object-and-articulated-human-object-interaction.md) · [PDF](https://arxiv.org/pdf/2608.03158)

用表面关键点轨迹统一描述人体、多个物体及其活动部件，先生成物体运动，再预测接触距离场来引导全身动作并减少穿模。

### [Synthesizing Reactive Character Behaviors for Continuous Games via Programmatic Policy Search](https://doi.org/10.1145/3829340.3842379)

Conference · [条目](../papers/siggraph-asia/2026/synthesizing-reactive-character-behaviors-for-continuous-games-via-programmatic-policy-sea.md) · [PDF](https://arxiv.org/pdf/2609.24025)

编程智能体先提出游戏角色策略的整体结构，再用符号枚举补齐局部几何决策，让设计师从奖励目标得到可读、可修改的连续空间行为程序。

### [TailorRig: Controllable and Structured Auxiliary Skeleton Generation for Garment-Aware Rigging](https://doi.org/10.1145/3829340.3842223)

Conference · [条目](../papers/siggraph-asia/2026/tailorrig-controllable-and-structured-auxiliary-skeleton-generation-for-garment-aware-rigg.md) · [PDF](https://arxiv.org/pdf/2611.02902)

TailorRig 依据艺术家指定的人体骨架和服装标签生成局部辅助骨骼，先为顶点选择运动链再细分骨骼权重，减少不同衣片之间的误带动。

### [TalkFlow: Structured Latent Flow Matching for Speech Driven Holistic Motion Generation](https://doi.org/10.1145/3829340.3842366)

Conference · [条目](../papers/siggraph-asia/2026/talkflow-structured-latent-flow-matching-for-speech-driven-holistic-motion-generation.md) · [PDF](https://arxiv.org/pdf/2610.40972)

TalkFlow 分别编码上身、下身和面部动作，在学习表示与生成动作时都让三路信息相互交流，使表情、手势和身体运动能协调跟随语音。

### [UniffordInteractor: Reasoning the Unified Affordance for Human and Multi-Object Interaction](https://doi.org/10.1145/3842530)

Journal · [条目](../papers/siggraph-asia/2026/uniffordinteractor-reasoning-the-unified-affordance-for-human-and-multi-object-interaction.md) · [PDF](https://arxiv.org/pdf/2610.39745)

为角色生成与多件物品持续互动的动作时，先推断角色和物品以及物品彼此间可能怎样接触，再从躯干到手部逐层预测动作和物体轨迹。

### [Unifying Physics-Based Humanoid Interaction with a Context-Conditioned Interaction Prior](https://doi.org/10.1145/3829340.3842357)

Conference · [条目](../papers/siggraph-asia/2026/unifying-physics-based-humanoid-interaction-with-a-context-conditioned-interaction-prior.md) · [PDF](https://arxiv.org/pdf/2609.06591)

将行走和物体操作的模仿策略蒸馏为共享的交互先验，再用强化学习微调，让物理驱动的人形角色能根据周围环境连续完成搬运等任务。

### [UniMate: One Unified Model to Animate Diverse Skeletons](https://doi.org/10.1145/3829340.3842216)

Conference · [条目](../papers/siggraph-asia/2026/unimate-one-unified-model-to-animate-diverse-skeletons.md) · [PDF](https://arxiv.org/pdf/2609.05415)

UniMate 将关节间距离、骨架图的谱信息和静止姿态引入注意力，让同一个扩散模型按文字指令驱动人、鸟、昆虫等不同骨架，无需逐个微调。

### [ViPS: Video-informed Pose Spaces for Auto-Rigged Meshes](https://doi.org/10.1145/3842549)

Journal · [条目](../papers/siggraph-asia/2026/vips-video-informed-pose-spaces-for-auto-rigged-meshes.md) · [PDF](https://arxiv.org/pdf/2604.17623)

ViPS 从视频扩散模型提取动作先验，并利用蒙皮后的几何约束，为自动绑定的模型学习合理关节姿势的分布，减少过伸与自穿插。

### [Vision-Aided IMU Calibrator: Robust On-body IMU Calibration from a Single Video](https://doi.org/10.1145/3829340.3842338)

Conference · [条目](../papers/siggraph-asia/2026/vision-aided-imu-calibrator-robust-on-body-imu-calibration-from-a-single-video.md)

VAIC 将几秒单目视频恢复的人体表面运动与惯性传感器读数匹配，无需摆标准姿势就能估计佩戴位置、安装角度和全局坐标对齐关系。


## 交互与感知（12 篇）

[返回方向索引](#按方向浏览)

### [AROMA : Augmented Reality Optimized Tone Mapping](https://doi.org/10.1145/3842539)

Journal · **Honorable Mention** · [条目](../papers/siggraph-asia/2026/aroma-augmented-reality-optimized-tone-mapping.md)

针对环境光冲淡透视式增强现实眼镜画面的问题，AROMA 依照可用亮度范围调整全局色调曲线，再局部恢复细节与色彩饱和度。

### [Open-CHOIR: Open-World Contact-Aware 4D Hand-Object Interaction Reconstruction](https://doi.org/10.1145/3842509)

Journal · **Honorable Mention** · [条目](../papers/siggraph-asia/2026/open-choir-open-world-contact-aware-4d-hand-object-interaction-reconstruction.md) · [PDF](https://arxiv.org/pdf/2605.20992)

Open-CHOIR 先沿相机射线修正手和陌生物体的相对深度，再逐帧更新接触约束，从单目视频恢复抓握动作与物体运动。

### [Efficient Nano-Optical Eye Tracking for Smart Glasses](https://doi.org/10.1145/3829340.3842311)

Conference · [条目](../papers/siggraph-asia/2026/efficient-nano-optical-eye-tracking-for-smart-glasses.md)

为智能眼镜设计可区分镜框滑移与眼球转动的光学点扩散函数，让无角膜反光点的视线追踪原型仅需传统方案约六分之一的浮点运算。

### [Gint: A Device-Side Bytecode Interpreter for Portable GPU Kernel Programming](https://doi.org/10.1145/3829340.3842218)

Conference · [条目](../papers/siggraph-asia/2026/gint-a-device-side-bytecode-interpreter-for-portable-gpu-kernel-programming.md)

Gint 让整个线程束协同解释字节码，按栈深度定制指令分发以便把操作数保存在寄存器中，同一份字节码可跨多种 GPU 和加速器执行。

### [Grasp in Gaussians: Fast Monocular Reconstruction of Dynamic Hand–Object Interactions](https://doi.org/10.1145/3829340.3842273)

Conference · [条目](../papers/siggraph-asia/2026/grasp-in-gaussians-fast-monocular-reconstruction-of-dynamic-handobject-interactions.md) · [PDF](https://arxiv.org/pdf/2604.12929)

GraG 将预训练模型重建的物体抽稀为少量高斯，再结合关节、轮廓、深度和接触约束，从单目长视频快速追踪手与物体的相对运动。

### [IntentGaze: Task-Aligned Gaze Correction for Stable and Responsive Gaze Interaction in XR](https://doi.org/10.1145/3842586)

Journal · [条目](../papers/siggraph-asia/2026/intentgaze-task-aligned-gaze-correction-for-stable-and-responsive-gaze-interaction-in-xr.md)

IntentGaze 结合近期视线和头部、身体运动估计当前注视目标的方向，在抑制凝视抖动的同时保留快速转移视线时的响应速度。

### [Interactive Panoramic World Exploration via Camera Control](https://doi.org/10.1145/3829340.3842301)

Conference · [条目](../papers/siggraph-asia/2026/interactive-panoramic-world-exploration-via-camera-control.md) · [PDF](https://arxiv.org/pdf/2609.38077)

Wan360 用周期性经度编码处理全景画面接缝，以球面射线表示相机运动，让生成的 360 度视频跟随用户指定的探索路线。

### [Low Latency Gaze Tracking via Latent Optical Sensing](https://doi.org/10.1145/3829340.3842266)

Conference · [条目](../papers/siggraph-asia/2026/low-latency-gaze-tracking-via-latent-optical-sensing.md) · [PDF](https://arxiv.org/pdf/2605.17990)

微透镜阵列与二值铬膜在光路中直接提取视线特征，仅用 4×4 个光电晶体管和轻量网络就能在 3.4 毫秒内估计注视方向。

### [Many-Videos Browsing: Interactive Visualization of Generated Video Collections](https://doi.org/10.1145/3829340.3842229)

Conference · [精读](../papers/siggraph-asia/2026/many-videos-browsing-interactive-visualization-of-generated-video-collections.md) · [PDF](https://jdily.github.io/resource/mvb/mvb_final.pdf)

Many-Videos Browsing 把相同首帧生成的多段视频叠到一张运动地图上，让用户通过轨迹、速度和区域筛选动作，尤其便于找到少见的运动。

### [Perceptual Color Experience on Conventional and AR Displays across Color Gamut and Ambient Luminance](https://doi.org/10.1145/3829340.3842215)

Conference · [条目](../papers/siggraph-asia/2026/perceptual-color-experience-on-conventional-and-ar-displays-across-color-gamut-and-ambient.md)

为解释环境变亮后屏幕色彩为何显得暗淡，作者结合色域、动态范围和环境亮度建立感知模型，在平板显示器和光学透视 AR 设备上开展用户实验。

### [Providing Rapid Design Feedback for 3D Obstacle Course Games Using Constrained Solvability Queries](https://doi.org/10.1145/3829340.3842354)

Conference · [条目](../papers/siggraph-asia/2026/providing-rapid-design-feedback-for-3d-obstacle-course-games-using-constrained-solvability.md) · [PDF](https://arxiv.org/pdf/2609.36225)

结合强化学习引导的探索搜索和 GPU 仿真，让关卡设计师按跳跃次数、必经点或禁区查询三维障碍的通关路线，及早发现意外捷径。

### [The Hyper-Observer: A Framework for Color Observer Classification](https://doi.org/10.1145/3829340.3842374)

Conference · [条目](../papers/siggraph-asia/2026/the-hyper-observer-a-framework-for-color-observer-classification.md)

结合人群视锥细胞光谱敏感度的遗传先验和同色异谱辨别阈值，推断适合个体的色觉模型，为多基色显示器的个性化配色提供依据。


## 制造与设计（8 篇）

[返回方向索引](#按方向浏览)

### [Stitch Graphs for Interactive Modeling of Non-Local Knit Topologies](https://doi.org/10.1145/3842556)

Journal · **Honorable Mention** · [条目](../papers/siggraph-asia/2026/stitch-graphs-for-interactive-modeling-of-non-local-knit-topologies.md)

把每次编织操作表示为图中的节点，用跨越远处线圈的连边记录纱线路径，让设计师能逐针编辑立体绞花、叠加集圈和罗纹。

### [WildFab: Multi-Axis 3D Printing from Models in the Wild](https://doi.org/10.1145/3842574)

Journal · **Honorable Mention** · [条目](../papers/siggraph-asia/2026/wildfab-multi-axis-3d-printing-from-models-in-the-wild.md) · [PDF](https://arxiv.org/pdf/2609.02413)

WildFab 结合无符号距离场和广义绕数场定位实体与薄壳的边界，直接为含孔洞或非流形结构的模型规划多轴打印路径和无碰撞运动。

### [Assembly-aware Tiling for Standing Polyominoes](https://doi.org/10.1145/3829340.3842268)

Conference · [条目](../papers/siggraph-asia/2026/assembly-aware-tiling-for-standing-polyominoes.md)

为让直立拼块能由两只机械臂一扶一放地搭成，先学习稳定铺砌，再搜索可行装配顺序，并用学到的装配策略反过来指导拼块设计。

### [Automatic Sewing Pattern Layout by Graph-based Two-level Semantic Classification](https://doi.org/10.1145/3829340.3842171)

Conference · [条目](../papers/siggraph-asia/2026/automatic-sewing-pattern-layout-by-graph-based-two-level-semantic-classification.md)

用两张图分别表示人体部位与衣片缝合关系，先将每片布定位到大致部位，再优化放置点和局部仿射变换，减少衣片重叠与穿模。

### [Fabricating 3D Shapes by Shrinking-Thread Embroidery](https://doi.org/10.1145/3829340.3842253)

Conference · [条目](../papers/siggraph-asia/2026/fabricating-3d-shapes-by-shrinking-thread-embroidery.md)

给定三维网格，作者联合优化布面收缩方向、平面展开和接缝布局，计算刺绣路径，让平布上的聚酯线受热收缩后形成目标曲面。

### [FoldingAgent: Inferring Parametric Origami Procedures from Demonstration Videos](https://doi.org/10.1145/3829340.3842239)

Conference · [条目](../papers/siggraph-asia/2026/foldingagent-inferring-parametric-origami-procedures-from-demonstration-videos.md) · [PDF](https://arxiv.org/pdf/2609.00377)

FoldingAgent 让视觉语言模型逐步读取折纸示范，用几何模拟和物理检查验证每次折叠，发现偏差便重新规划，最终输出可执行的参数化折纸程序。

### [Generative Whimsy Jigsaws](https://doi.org/10.1145/3829340.3842213)

Conference · [条目](../papers/siggraph-asia/2026/generative-whimsy-jigsaws.md)

想让每块拼图的轮廓都像指定的动物或物体，作者用扩散模型引导测地距离场变形，生成指定数量的连通 Voronoi 拼片。

### [graph2weave: Multi-Layer Weave as Deployable Architecture](https://doi.org/10.1145/3829340.3842226)

Conference · [条目](../papers/siggraph-asia/2026/graph2weave-multi-layer-weave-as-deployable-architecture.md)

graph2weave 用有向图描述多层织物的截面连接，自动优化路径并生成提花织机所需的织造图，让平面织物无需裁剪缝合就能展开成立体建筑形态。

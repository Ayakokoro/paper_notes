---
title: Dynamic GPU Voxel Grids and Voxel-sequential Processing in NanoVDB
authors:
- Eftychios Sifakis
- Francis Williams
- Christopher Horvath
- Rohan Sawhney
- Mark Harris
- Jonathan Swartz
- Ken Museth
conference: SIGGRAPH Asia
year: 2026
track: Journal
category: Rendering
tags:
- Best Paper
- NanoVDB
- Sparse Voxel Grids
- GPU Computing
- Level Set Methods
- Stencil Computation
paper: https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf
doi: 10.1145/3842564
source: https://doi.org/10.1145/3842564
session: Best Paper deferred to SIGGRAPH 2027
award: Best Paper
priority: 65
project: https://research.nvidia.com/labs/prl/sifakis2026dynamic/
status: completed
summary: NanoVDB 用位掩码批量重建稀疏网格，再按活跃体素的连续编号分配 GPU 线程，在火焰窄带测试中用 2 毫秒完成 5.67 亿活跃体素的拓扑膨胀，WENO5
  单次迭代吞吐量最高提升至原来的 1.98 倍。
publish: true
public_figures:
- /figures/siggraph-asia/2026/dynamic-gpu-voxel-grids-and-voxel-sequential-processing-in-nanovdb/fig04.png
- /figures/siggraph-asia/2026/dynamic-gpu-voxel-grids-and-voxel-sequential-processing-in-nanovdb/fig09.png
---

# Dynamic GPU Voxel Grids and Voxel-sequential Processing in NanoVDB

## 一句话总结

NanoVDB 用位掩码批量重建稀疏网格，再按活跃体素的连续编号分配 GPU 线程，在火焰窄带测试中用 2 毫秒完成 5.67 亿活跃体素的拓扑膨胀，WENO5 单次迭代吞吐量最高提升至原来的 1.98 倍。

## 研究背景

火焰向上窜了一格，模拟器就要在火焰前方添一层体素，并逐步删去远离火焰的体素。燃烧界面可以用有符号距离场 $\phi$ 的零等值面表示，只需在它附近的一条窄带里保存距离。这样的网格有两个开销，一是每步都要改变**哪些坐标有数据**，二是每个活跃体素都要**读取邻居做差分**。[第 12 页，第 5.2 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=12)

OpenVDB 在 CPU 上可以按需分配节点。NanoVDB 把节点紧密排列在连续内存中，GPU 读取很方便，增删体素却可能改变后续节点的地址。后来 Index-Grid 把拓扑和值拆开，树负责把坐标映射成连续编号，密度、速度等各存一条按编号排列的数组，称为 sidecar。它省下了空体素的存储，但常见的 CUDA 写法仍给每个 $8^3$ 叶节点的 512 个位置各派一个线程。若只有四分之一的位置活跃，就有 384 个线程无须做差分。[第 2–4 页，图 2–3](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=2)

本笔记沿用会议目录中的 Voxel Grids 标题。作者版 PDF 题名为 *Dynamic GPU Sparse Grids and Voxel-sequential Processing in NanoVDB*，DOI 同为 10.1145/3842564。[原文第 1 页](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=1)

## 方法

### 先标记需要哪些节点，再一次分配整棵树

每轮更新从旧 Index-Grid 读出活跃集合，批量生成一棵可遍历的新树，然后在新拓扑上继续计算。论文支持膨胀、按掩码剪枝、两树求并，以及沿各轴按 2∶1 粗化或细化。以火焰为例，先膨胀一格供平流回溯读取，在固定拓扑上做平流与距离场重初始化，最后剪去越出窄带的体素。[第 5 页，第 3 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=5) [第 12 页，火焰界面跟踪](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=12)

![拓扑更新的六个可视步骤，从候选根块、临时位图和节点标记，到分配、连接及填入活跃体素。](/figures/siggraph-asia/2026/dynamic-gpu-voxel-grids-and-voxel-sequential-processing-in-nanovdb/fig04.png)

*图 4 · 对比下排的第 5、6 步。第 5 步已经能沿树找到叶节点，第 6 步才点亮底部的蓝格，决定叶内哪些体素活跃。绿色边框标出需要随算子变化的步骤。[原论文，第 6 页](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=6)*

1. **找候选块。** CPU 根据输入和操作估计可能覆盖输出的根块。每块覆盖 $4096^3$ 个位置，先多留一些，稍后剔除空块。GPU 侧只需为每个候选块准备两层临时位图，分别标记覆盖 $128^3$ 和 $8^3$ 个位置的节点是否存在，大小约为 4 KiB 和 16 MiB。[第 5–6 页，第 3.1 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=5)
2. **按位计算膨胀范围。** 叶内 512 个活跃标记只占 8 个 64 位字。对一个角上的体素做 $3\times3\times3$ 膨胀，最多会跨入 7 个相邻叶。整片叶的影响范围可用 27 位表示，包含自身和 26 个邻居。线程束把每片叶的 27 位转置成每个偏移方向一张位图，统一移位并按位或，再用 `atomicOr` 合并到全局位图。这样能减少分散写入造成的争用。[第 7–8 页，第 3.3 节、图 6](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=7)
3. **分配和填充。** 对位图做置位计数和前缀和，得到各层节点总数及偏移，一次申请连续缓冲区并连好父子关系。新叶从邻近旧叶收集掩码，移位合并出活跃体素。最后再做一次前缀和，确定每片叶在 sidecar 中的起始编号。[第 7–8 页，第 3.2–3.3 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=7)

**数值怎么跟着拓扑移动？** 假设旧数组中依次存放坐标 A、C 的温度，膨胀后顺序变成 A、B、C。`injectData` 只复制新旧集合共有坐标的值，所以 C 的温度会移动到第三个位置，B 保留调用者预设的初值。构造新树和搬运温度可以分开计时，也可以为多个场复用同一棵树。[第 8 页，第 3.4 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=8)

### 已知连续编号，如何找到空间邻居？

VoxelBlockManager（VBM）把连续的 $W$ 个活跃体素交给一个线程块，即使它们横跨多片叶。每块只存一个 32 位的首叶编号 `firstLeafID` 和一张 $W$ 位的 `jumpMap`。当块内第 $p$ 个位置是下一片叶的起点时，第 $p$ 位为 1。这要求叶节点非空，且相邻叶的活跃编号连续。[第 9 页，第 4.1 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=9)

记首叶编号为 $L_0$，第 $q$ 个跳转位为 $J_q$，按定义可写出块内位置与叶编号的关系，以及摊到每个活跃体素的元数据开销。

$$
L(p)=L_0+\sum_{q=1}^{p}J_q,\qquad b=\frac{32+W}{W}\ \text{bits}
$$

图 7 用 32 个位置演示这一关系。首叶为 100，跳转位在 10、19、28，故偏移 20 属于叶 102。实际实现要求 $W$ 是 64 的正整数倍，取 128 时开销为每体素 1.25 位。解码时仍要并行检查相关叶的 512 个槽位，将每个活跃体素的叶编号和叶内坐标写入共享内存。[第 9–10 页，图 7、第 4.2 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=9)

这笔解码成本能否收回，取决于后面的计算。五阶 WENO 重初始化对每个体素读取中心及三个轴正负方向各 3 个位置，共 19 个采样点。叶宽为 8，同一中心沿每个轴至多跨入一片相邻叶。预先找好最多 4 片叶，就能算出这 19 个位置的索引，避免为每个越界采样点重复查树。[第 10 页，邻域采样优化](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=10)

## 实验结果

### 火焰模拟中，哪一部分加速了 183 倍？

在 RTX PRO 6000 Blackwell 工作站版（96 GB）上，作者用 12 种分辨率的火焰窄带测量算子。下表取最大输入的 5.67 亿个活跃体素，基线从活跃坐标调用 `voxelsToGrid` 重建，膨胀时已跳过落在已有活跃体素上的采样点。耗时为单次调用中位数，显存为峰值，均越低越好。[第 12–13 页，图 11](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=13) [第 16 页，附录 A](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=16)

| 操作 | 本文耗时 | 相对坐标重建加速 | 本文显存 | 坐标重建显存 |
| --- | ---: | ---: | ---: | ---: |
| 26 邻域膨胀 | 2.0 ms | 183 倍 | 356 MiB | 48.2 GiB |
| 剪枝 | 8.4 ms | 12.1 倍 | 2.49 GiB | 16.9 GiB |

**2.0 ms 只计拓扑膨胀。** 如同时读写一份 32 位标量场，按输入和输出的体素数计算，流量约为 4.7 GB。即使跑满 1,792 GB/s 的峰值带宽，光搬这些值也要约 2.63 ms。剪枝需要读距离值来判断是否保留体素，因此不能照搬膨胀的带宽推算。[第 12 页，拓扑算子测试](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=12)

![火焰窄带中两种线程分配策略的 WENO5 单次迭代吞吐量随叶节点平均占用率变化的曲线。](/figures/siggraph-asia/2026/dynamic-gpu-voxel-grids-and-voxel-sequential-processing-in-nanovdb/fig09.png)

*图 9 · 横轴从左到右越来越稀疏。看占用率约 42% 的一对点，橙色的按叶分配方案降到每秒约 98 亿次体素更新，蓝色的 VBM 仍接近每秒 200 亿次。[原论文，第 12 页](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=12)*

WENO5 测试固定计算任务，比较按叶槽位分派线程并用 accessor 缓存最近访问叶，与按活跃体素分派并协作查邻居。后者单次迭代吞吐量最高是前者的 1.98 倍。另一个欧氏有符号距离场（ESDF）扫描实验中，膨胀后的叶已经很满，换用 VBM 仅提高 3%–6%。[第 12 页，图 9](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=12) [第 20 页，附录 B.3](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=20)

### 更细的体素和更快的融合能否兼得？

重建实验换用 48 GB 的 RTX 6000 Ada。KITTI 序列 02 的激光雷达 TSDF 融合采用 20 cm 体素时，本文用时 7.88 ms/帧，nvblox 用时 20.59 ms/帧，但本文峰值显存为 5.04 GB，高于 nvblox 的 3.08 GB。此时路面点让许多块接近填满，逐体素索引的额外成本显现出来。[第 18–19 页，表 3](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=19)

室内深度图给出另一种结果。在 Replica 的 8 个场景、每场景 2,000 帧、体素 10 mm 时，Open3D CUDA 只需 0.26 ms/帧，本文需要 5.23 ms/帧。缩小到 3 mm 后，本文仍能跑完全部场景，平均 44.50 ms/帧，Open3D 在全部场景崩溃，nvblox 显存耗尽。[第 20 页，表 5](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=20)

## 亮点与局限

**可复用的设计。** 从三角网格构造无符号距离场时，三角形与叶节点的相交测试也可以生成同样的拓扑位图。作者在另一台 RTX PRO 6000 Blackwell Max-Q 工作站上，把 280 万三角形的毛球模型转换为含 98.8 亿活跃体素的窄带距离场，耗时 3.24 秒，体素边长为 0.001，半带宽为 2 格。[第 13–14 页，图 12](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=14) [第 16 页，附录 A](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=16)

**作者指出的边界。** 更新期间新旧拓扑要同时驻留。每个候选根块有约 16 MiB 的临时位图，小问题也要承担这笔开销。VBM 更适合计算量大的稀疏邻域操作，简单梯度等受带宽限制的计算收益有限。跨分辨率算子尚未经过端到端应用验证，粗细网格之间的数值传递还需要归约与插值。[第 4 页，批量更新模型](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=4) [第 13–14 页，第 6 节](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=14)

**阅读判断。** 只凭平均叶占用率，难以预测某个新算子能否接近图 9 的收益。图 9 同时改变线程分配和邻叶访问策略，两者各自贡献多少，仍需单独测量。

## 延伸思考

**把线程分配和邻居查找拆开测，哪一项更值？** 固定火焰帧、活跃集合和 WENO5 算术，交叉组合两种线程分派方式与两种邻居查找方式。每组先核对更新后的距离场，再记录有效线程比例、每个活跃体素触发的查树次数、共享内存占用和整步耗时。额外改变一次拓扑更新后连续执行的 WENO5 迭代数，把 VBM 构建和 sidecar 迁移也计入总时间，就能测出哪种更新频率下值得启用 VBM。这是待验证的实验计划。

---

图 4 和图 9 截取自 Eftychios Sifakis、Francis Williams、Christopher Horvath、Rohan Sawhney、Mark Harris、Jonathan Swartz 和 Ken Museth 的 [NanoVDB 论文](https://research.nvidia.com/labs/prl/sifakis2026dynamic/dynamic_grids.pdf#page=1)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用，中文图注为本笔记撰写。

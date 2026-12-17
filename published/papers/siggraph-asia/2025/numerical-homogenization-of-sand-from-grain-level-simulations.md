---
title: Numerical Homogenization of Sand from Grain-level Simulations
authors:
- Yi-Lu Chen
- Mickaël Ly
- Chris Wojtan
institutions:
- Institute of Science and Technology Austria (ISTA)
conference: SIGGRAPH Asia
year: 2025
track: Journal
session: Animation, Simulation & Deformation
category: Simulation
tags:
- Granular Materials
- Material Point Method
- Discrete Element Method
- Homogenization
- Plasticity
paper: https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf
doi: 10.1145/3763344
project: https://visualcomputing.ist.ac.at/publications/2025/HomogenizedSand/
video: https://research-explorer.ista.ac.at/download/20628/20631/main_video.mp4
code: https://git.ista.ac.at/wojtan-group/yi-lu-chen/lgw-gggg
source: https://kesen.realtimerendering.com/siga2025Papers.htm
priority: 75
status: completed
summary: 作者把少量砂粒放进周期性试验盒，测出它们在受压、剪切和拉伸时的响应，再用这组数据驱动物质点法，重现从圆砂流散到带钩颗粒互锁成桥的行为。
publish: true
public_figures:
- /figures/sand/fig07.png
- /figures/sand/fig24.jpg
---

# Numerical Homogenization of Sand from Grain-level Simulations

## 一句话总结

作者把少量砂粒放进周期性试验盒，测出它们在受压、剪切和拉伸时的响应，再用这组数据驱动物质点法，重现从圆砂流散到带钩颗粒互锁成桥的行为。

## 研究背景

### 一座干沙桥能撑多久？

把砂粒压成拱桥，抽掉桥面下方的支撑。普通球形颗粒会从空隙间滑落，长着十二个弯钩的颗粒却能彼此勾住，让桥保留原来的形状。作者在[论文图 24](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=23)里展示了这个反差。即使接触模型只考虑摩擦，颗粒的形状也能让整堆材料表现出黏聚力。

逐粒追踪刚体碰撞的离散元法（DEM）能捕捉这种互锁，可是一座沙堡涉及的接触数量极多。物质点法（MPM）把砂堆视为连续介质，可以绕过大量碰撞检测。代价是模拟器需要事先知道材料有多硬、承受多大的剪切才会滑动。**给定一颗砂粒的形状和接触摩擦系数，怎样确定整堆砂的材料参数？**

## 方法

### 在一小盒砂里做三种试验

作者构造了一个代表性体积单元（RVE）。盒子的三对相对面采用周期边界，因此边缘的颗粒能与相邻副本中的颗粒发生接触。这样可以测量砂堆内部的响应，减少实体容器侧壁的干扰。

```mermaid
flowchart LR
    A["颗粒形状与接触参数"] --> B["周期单元中的刚体模拟"]
    B --> C["压缩试验"]
    B --> D["剪切与拉伸试验"]
    C --> E["弹性响应"]
    D --> F["屈服边界"]
    E --> G["MPM 模拟"]
    F --> G
```

1. **单轴压缩**用来测量材料压缩后的应力，拟合随变形变化的体积模量与剪切模量。
2. **双轴剪切**沿一个方向压缩、另一个方向等体积扩张。作者对颗粒速度施加修正，使接触求解器能感知潜在的相对滑动，从而测出静摩擦响应。
3. **单轴拉伸**检查已经互锁的颗粒在慢慢拉开时还能否承载。这个过程有助于识别形状带来的黏聚性。

每次小幅改变边界后，等颗粒运动和应力接近稳定，再用边界接触力及惯性修正计算平均应力。多次试验以各自的近零应力状态为基准，对齐变形程度，按体积加权平均。[第 4–6 页，式 7–8、图 3–4](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=4)

### 从应力点云找出屈服边界

设 Kirchhoff 主应力按 $\tau_1\geq\tau_2\geq\tau_3$ 排列，拉伸取正，压缩取负。作者把一次测量压缩为两个数。

$$
p_\tau=\frac{\tau_1+\tau_3}{2},
\qquad
d_\tau=\frac{\tau_1-\tau_3}{2}
$$

$p_\tau$ 是最大与最小主应力的中点，$d_\tau$ 衡量材料承受的最大剪应力。传统无黏聚 Mohr–Coulomb 模型用一个内摩擦角 $\Phi$ 描述压缩区的屈服直线 $d_\tau=-p_\tau\sin\Phi$。对于有弯钩的颗粒，这条直线无法描述不同压力下的互锁程度。

作者把直线换成由数据拟合的曲线 $h$，模型允许的应力满足

$$
\mathcal F(\tau)=d_\tau-h(p_\tau)\leq 0.
$$

这里要拟合**点云的上边缘**。同一压力下，一批样本可能离滑动还很远，取平均值会低估材料强度。作者提取上边缘后，用移动最小二乘平滑，再用分段三次多项式连接。对文中选定的非关联流动法则，曲线还需满足 $|h'(p)|\leq 3$ 等条件，保证塑性流动不会凭空产生能量。[第 7–8 页，图 7、式 11–12](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=8) · [第 12 页，定理 6.1](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=12)

![从左到右依次为原始应力点云、上边缘检测、移动最小二乘平滑和屈服曲线参数化。](/figures/sand/fig07.png)

*图 7 · 看第二幅图里的橙色点。它们沿着点云顶部连成折线，标出不同压力下材料能承受的最大剪应力。最右侧的平滑曲线就是模拟器使用的屈服边界。[原论文，第 8 页](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=8)*

### 让 MPM 在屈服时正确滑动

每个时间步先按照弹性计算试探变形。若对应应力超出边界，就用扩展切平面算法逐步修正。各向同性假设让算法只需更新变形梯度的三个奇异值。每次修正都检查它们的顺序，在需要保体积时再统一缩放。若跨过边界太远，就减半步长重试。这使同一个求解器能够处理多种非线性材料曲线。[第 10–13 页，图 8、算法 6](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=13)

## 实验结果

### 单颗砂粒的摩擦系数能预测整堆砂的倾角吗？

作者在旋转滚筒中模拟 10,543 个球，测量砂面开始崩滑时的角度 $\Phi_A$，并与周期单元推算的内摩擦角 $\Phi$ 比较。以下选取两种接触模型共同测试的三个粒间摩擦系数 $\mu$。

| $\mu$ | Hertz 接触 $\Phi$ | Hertz 接触 $\Phi_A$ | 线性弹簧 $\Phi$ | 线性弹簧 $\Phi_A$ |
| ---: | ---: | ---: | ---: | ---: |
| 0.2 | 18.7° | 21.3° | 21.8° | 20.7° |
| 0.4 | 24.9° | 28.9° | 27.8° | 25.8° |
| 0.6 | 27.1° | 31.5° | 30.9° | 27.7° |

*数据摘自[第 15 页，图 13](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=15)与[第 16 页，表 2](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=16)。*

两套模型都恢复了球形颗粒近似线性的屈服边界。在表中三个摩擦系数上，Hertz 接触的崩滑角高于推算值，线性弹簧却低于推算值。两种角度相差数度，作者认为自由表面的颗粒分辨率和滚筒转速值得进一步检查。

### 改变形状之后，砂柱从哪里开始倒？

- **扭工字形颗粒（Dolosse）**的内摩擦角达到 67.2°，却没有表现出明显黏聚性。它们可以堆得很陡，仍能通过沙漏。
- **六足颗粒（Hexapods）**在受压时更容易互锁。砂柱顶部的压力较低，颗粒先从顶部成团掉落。逐粒模拟与连续体模拟都出现了这个现象。
- **十二钩颗粒（Dodecafangs）**表现出法向和切向黏聚性。它们会堵住沙漏颈部，也能让撤去支撑的拱桥保持形状。

![撤去支撑后，球形、扭工字形和六足颗粒形成的砂桥塌落，右下角十二钩颗粒形成的紫色拱桥保持完整。](/figures/sand/fig24.jpg)

*图 24 · 对比下排两座桥。两组颗粒的摩擦系数都为 0.8，左侧六足颗粒从桥中央漏下，右侧十二钩颗粒靠互锁保住了拱形。[原论文，第 23 页](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=23)*

这些对比展示了**高摩擦和黏聚性可以分开出现**。各组实验的粒间摩擦系数也有差异，不能把所有形变差异都归因于几何形状。[第 16–18 页，图 16–21](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=18) · [第 22–23 页，沙漏和拱桥](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=22)

### 计算代价

在有解析解可供对照的 Drucker–Prager 砂柱测试中，新算法每帧耗时 3.98 秒，原投影法为 3.90 秒。模拟 3 秒后，两者对应物质点的位置差中位数约为 0.50 毫米。**这项对比只衡量塑性求解开销。** 此前的材料标定更耗时，六足颗粒在 $\mu=0.3$ 时完成全部均匀化试验用了 705 小时。[第 14 页，表 1、图 11](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=14)

## 亮点与局限

**亮点**是把微观形状的影响保留在可读、可编辑的材料曲线上。创作者可以先用[颗粒模拟代码](https://git.ista.ac.at/wojtan-group/yi-lu-chen/lgw-gggg)测量行为，再把结果交给[连续体模拟器](https://git.ista.ac.at/wojtan-group/yi-lu-chen/lgw-mmmm)反复使用。想夸张结团效果时，还可以调整曲线的尺度。图 18d 就是作者手动强化黏聚效果的版本。

**主要局限**是材料历史。六足颗粒在不同初始紧密程度下会形成不同的互锁结构，一条各向同性曲线很难记录局部取向和堆积方式。模型也忽略了水分、静电和磁力，不能直接解释湿沙搭桥的机理。[第 17 页，图 17](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=17) · [第 19 页，第 8 节](https://research-explorer.ista.ac.at/download/20628/20629/main_paper.pdf#page=19)

## 延伸思考

**同样密实的砂堆，经过不同的压实过程，强度会一样吗？** 可以固定六足颗粒的形状、摩擦系数和最终体积分数，让一组沿单轴压实，另一组从三个方向均匀压实，再分别沿不同方向剪切。如果两组材料的屈服曲线仍明显分离，就有理由在密度之外记录接触方向的统计量。这是从论文局限引出的实验设想。

---

正文插图原样摘录自 Yi-Lu Chen、Mickaël Ly 和 Chris Wojtan 的[原论文](https://doi.org/10.1145/3763344)图 7 和图 24。© 2025 作者，按 [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/) 使用。中文说明由本笔记另行撰写。

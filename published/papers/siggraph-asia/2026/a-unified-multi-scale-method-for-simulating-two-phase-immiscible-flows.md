---
title: A unified multi-scale method for simulating two-phase immiscible flows
authors:
- Joel Wretborn
- Alexey Stomakhin
- Christopher Batty
conference: SIGGRAPH Asia
year: 2026
track: Journal
category: Simulation
tags:
- Best Paper
- Two-Phase Flow
- FLIP
- GIMP
- Subgrid Modeling
- Pressure Projection
paper: https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf
doi: 10.1145/3842566
source: https://sa2026.conference-schedule.org/presentation/?id=papers_2156&sess=sess127
session: Fluid Phenomena & Simulation
award: Best Paper
priority: 65
project: https://alexey.stomakhin.com/research/unifluids.html
institutions:
- Wētā FX
- University of Waterloo
status: completed
summary: 作者用两套速度场和一个共享压力场模拟水与空气，根据局部体积分数与粒径连续调节相间作用力，让同一批水粒子在 400 米瀑布中从连续水幕自然过渡到飞散水雾。
publish: true
---

# A unified multi-scale method for simulating two-phase immiscible flows

## 一句话总结

作者用两套速度场和一个共享压力场模拟水与空气，根据局部体积分数与粒径连续调节相间作用力，让同一批水粒子在 400 米瀑布中从连续水幕自然过渡到飞散水雾。

## 研究背景

瀑布出口的水形成一整片薄幕，下降途中空气将它撕成水束，再打散成细雾。要在数百米的空间里解析每个亚毫米液滴的表面，即便采用自适应网格也很昂贵。若另开一个喷雾求解器，还得决定水在什么时候切换表示，如何交接质量和动量。交接不连续时，画面上就会出现水滴突然跳变。[原文第 1–2 页](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=1)

另一个选择是只记录网格里水和空气各占多少。但如果两者被迫共用一套速度，细水滴就缺少相对空气滑移的自由度。强烈混合之后，模型也难以让水和空气重新分层。本文保留两套速度，让局部相间作用力决定它们应该贴得多紧。[原文第 5 页](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=5) · [第 15 页，图 16](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=15)

## 方法

### 共享压力，分别计算两相速度

主相 $s$ 是希望看见的流体，环境相 $a$ 包围它。瀑布中主相是水，水下气泡中主相则是空气。两者共用稀疏交错网格，但只为主相维护带有质量和体积的拉格朗日粒子。令 $\phi^s,\phi^a$ 表示体积分数，$\mathbf u^s,\mathbf u^a$ 表示速度。混合物的体积通量满足不可压缩约束。

$$
\phi^s+\phi^a=1,\qquad
\nabla\cdot\left(\phi^s\mathbf u^s+\phi^a\mathbf u^a\right)=0.
$$

这样，即使一个网格里既有下落的液滴，又有向上运动的空气，也能分别表达两者的速度。[原文第 4 页，式 1–4](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=4)

### 用体积分数区分水面边缘和真正的喷雾

每步先平流粒子、处理固体边界，再用广义插值物质点法（GIMP）把粒子的体积、密度和动量写入网格。原始主相体积分数为

$$
\bar\phi_i^s=\frac{1}{V_i}\sum_q V_q w_{qi},\qquad
w_{qi}=\frac{1}{V_q}\int_\Omega\Lambda_q(\mathbf x)N_i(\mathbf x)\,\mathrm d\mathbf x.
$$

$V_q$ 是粒子体积，$V_i$ 是网格单元体积。粒子基函数 $\Lambda_q$ 与网格插值函数 $N_i$ 的重叠决定了粒子向单元分配多少体积。很小的粒子仍能对单元贡献一小部分体积，因此可以独立选择粒径和网格间距。[原文第 6–7 页，式 5–6、13–15](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=6)



*图 6 · 看 (c) 的两条轮廓线。红线用于修正本应充满水的区域，黄线用于识别可能属于喷雾的粒子。(d) 中远离水体的青色粒子参与亚网格阻力计算。[原论文，第 8 页](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=8)*

两种阈值处理不同的误差。

- **饱和区修正**。水体内部的粒子稍微分散，网格就可能误以为那里混进了空气。作者用默认阈值 $\phi^R=0.5$ 构造距离场，向固体边界外推并做形态学闭运算，平滑饱和区内的空隙，同时保留稀薄区域的原始体积分数。[第 7–8 页，式 18–20](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=8)
- **弥散区判定**。在粒子位置采样修正后的体积分数，把 $\phi^s(\mathbf x_q)<\phi^{UR}$ 的粒子标为弥散粒子，常用 $\phi^{UR}=0.3$。再将这些粒子的等效半径写回网格。没有弥散粒子贡献的单元取 $\alpha=1$，其余取 $\alpha=\min(\phi^s/\phi^{UR},1)$。因此，水面边缘一个含水量很低的单元，只有在附近也存在孤立粒子时才会引入喷雾模型。[第 9 页，式 25–27](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=9)

### 用一个有效半径连接两种运动

两相之间施加大小相等、方向相反的力。相间作用力密度与相对速度成正比，系数由线性阻力、二次阻力和简化的附加质量项组成。省略网格下标后，线性阻力可写为

$$
\begin{aligned}
\mathbf f^{a\to s} &= D(\mathbf u^a-\mathbf u^s),\quad D=D^L+D^{NL}+D^{VM},\\
r &= \alpha r^R+(1-\alpha)\psi^r r^{UR},\\
D^L &= \phi^s\phi^a\frac{9\mu}{2r^2}.
\end{aligned}
$$

其中 $\mu$ 是黏度，$r^{UR}$ 来自弥散粒子的局部半径，$\psi^r$ 允许一颗模拟粒子代表一群更小的液滴。分层区域取 $r^R=\sqrt{9\gamma\mu/(2\rho)}$，其中 $\rho$ 为混合密度，$\gamma$ 为松弛时间。代入后得到 $D^L=\phi^s\phi^a\rho/\gamma$。作者用 $\gamma=10^{-4}\Delta t$ 强化分层界面两侧的速度耦合。进入弥散区域后，粒径开始影响阻力，越小的液滴越容易跟着气流走。[原文第 8–10 页，式 21–30](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=9)

二次阻力由 $1-\alpha$ 控制，主要影响快速运动的喷雾。附加质量项则考虑气泡加速时也要推动周围的水，限制轻相的异常加速。作者忽略相对加速度中的对流项，将时间导数分成显式和隐式两部分。[原文第 10 页，式 30–34](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=10)

### 一次投影同时更新两相

先施加重力、表面张力及附加质量的显式部分，再将相间耦合与压力放入同一个线性系统。每个网格面上的两相速度可局部消元，最终只需求解一个变系数的对称正定压力泊松方程。作者采用代数多重网格预条件的共轭梯度法，回代恢复两套速度，再以 0.95 的 FLIP 混合系数更新粒子。弥散区域的二次阻力系数依赖速度，这一部分采用半隐式处理。[原文第 11–12 页，式 35–45](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=11)

## 实验结果

### 强烈混合后能否重新分层



*图 16 · 沿每列向下看，蓝色约为每体素 8 个粒子，绿色表示更稀疏。末行的 (a)、(b)、(d) 仍有大面积绿色区域，(c) 和 (f) 已恢复较连续的蓝色水体。[原论文，第 15 页](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=15)*

六种方法使用相同的 FLIP 混合系数。比较 (e) 与 (f) 尤其重要。关闭弥散模型、仅保留独立的两相速度时，水和空气已经能够重新分层。开启完整模型后，水体在撞击时还能产生细小飞溅。这个对照把**重新分层的能力**与**喷雾的运动细节**区分开来。[第 14–15 页，第 8 节](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=14)

| 图 16 的配置 | 表 3 报告的运行时间 |
| --- | ---: |
| (c) 锐界面 | 49 分钟 |
| (d) 弥散界面 | 44 分钟 |
| (e) 双流体，关闭弥散区判定 | 83 分钟 |
| (f) 完整双流体模型 | 76 分钟 |

四组均为 241 帧，网格间距 1 厘米，约 296 万粒子。活跃网格单元数和插值设置有差异，集群节点也有差异，单次总耗时不能分离出某个模块的独立开销。论文对重新分层的评价以图像为主，未给出统一的混合误差曲线。[原文第 13 页](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=13) · [第 20 页，表 3](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=20)

### 规模与失败案例

- **400 米瀑布**。使用 25 厘米网格，粒子半径范围为 1.25–7.75 厘米，弥散半径倍率为 0.01。表 3 列出约 2.77 亿粒子、3.90 亿网格单元，三台机器共模拟 445 帧，耗时 18 小时 41 分钟。细雾来自亚网格作用力模型和粒子拆分，这个网格并未逐滴解析雾滴表面。[第 1 页，图 1](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=1) · [第 16 页，图 17](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=16) · [第 20 页，表 3](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=20)
- **去掉体积分数修正**。水体内部大量冒出虚假气泡。仅跳过边界外推和闭运算，气泡主要出现在边界附近。分层耦合过弱时还会出现液体体积损失。[第 14 页，图 15](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=14)
- **去掉附加质量**。作者报告，对空气中的水滴影响较小，但对水中的轻气泡至关重要。图 14 的气泡柱在关闭该项后立即失稳。[第 16 页，参数讨论](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=16)

## 亮点与局限

**值得借鉴的设计**是把表示精度和作用力模型分开。网格决定求解压力的空间分辨率，模拟粒子记录物质量，阻力公式中的有效半径描述这份物质可以有多细。图 9 在相同网格和粒子数下，仅改变有效半径倍率，就能让同一组模拟粒子表现出大液滴或细喷雾的运动特征。[原文第 10 页，图 9](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=10)

**作者报告的局限**。体积分数修正是启发式的，在分层区和固体边界附近，会放宽粒子体积与网格表示之间的严格对应关系。对比锐界面方法，薄于一格的界面靠近斜边界时还可能出现速度噪声。提高插值阶数或细化体积分数网格能减轻这一问题。粒子拆分规则也需要依场景调节，缺少基于流体性质的雾化判据。[原文第 15–16 页](https://cs.uwaterloo.ca/~c2batty/papers/Wretborn2026b/multiscale-flows.pdf#page=15)

**阅读判断**。提高粒子数时，单个粒子的体积通常会变小，进而改变弥散相的阻力。若直接把高粒子数结果当成低粒子数结果的参考解，可能把模型参数的变化误判为数值收敛。

图 6 和图 16 原图均标注 © Wētā FX，摘自 Joel Wretborn、Alexey Stomakhin 和 Christopher Batty 的[原论文](https://doi.org/10.1145/3842566)，中文图注另写。

## 延伸思考

**把采样密度和物理液滴半径分开，能否让喷雾在粒子拆分后保持一致的运动？** 固定水量、网格、时间步和初始速度，将每个孤立粒子均分为 8 份。等体积球的半径会减半。第一组维持原有 $\psi^r$，第二组令 $\psi^r$ 加倍以保持有效半径，第三组保留原始粒子作为参照。

先在稀薄、以弥散流为主的区域比较平均滑移速度、下落距离和横向扩散宽度，再把同一策略移到瀑布破碎区，额外记录 $\alpha$ 分布和重新分层所需时间。这样可以区分粒径变化带来的阻力差异，以及粒子分布变化引起的流态判定差异。

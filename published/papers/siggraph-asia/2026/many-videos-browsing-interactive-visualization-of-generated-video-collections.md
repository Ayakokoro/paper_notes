---
title: 'Many-Videos Browsing: Interactive Visualization of Generated Video Collections'
authors:
- Jotaro Sakamiya
- George Xu
- Anran Qi
- I-Chao Shen
- Nadav Z. Cohen
- Yuki Koyama
- Takeo Igarashi
conference: SIGGRAPH Asia
year: 2026
track: Conference
session: Language Models and Video Generation
category: Interaction
tags:
- Video Browsing
- Interactive Visualization
- Motion Trajectories
- Dynamic Time Warping
- Image-to-Video
paper: https://jdily.github.io/resource/mvb/mvb_final.pdf
project: https://josaqqq.github.io/many-videos-browsing-project-page/
video: https://www.youtube.com/watch?v=CJziAlNWeRs
source: https://sa2026.conference-schedule.org/presentation/?id=papers_1484&sess=sess138
doi: 10.1145/3829340.3842229
status: completed
summary: Many-Videos Browsing 把相同首帧生成的多段视频叠到一张运动地图上，让用户通过轨迹、速度和区域筛选动作，尤其便于找到少见的运动。
publish: true
public_figures:
- /figures/siggraph-asia/2026/many-videos-browsing-interactive-visualization-of-generated-video-collections/fig05.png
- /figures/siggraph-asia/2026/many-videos-browsing-interactive-visualization-of-generated-video-collections/fig09.png
---

# Many-Videos Browsing: Interactive Visualization of Generated Video Collections

## 一句话总结

Many-Videos Browsing 把相同首帧生成的多段视频叠到一张运动地图上，让用户通过轨迹、速度和区域筛选动作，尤其便于找到少见的运动。

## 研究背景

给定同一张蝴蝶停在花丛边的图片，用相同提示词生成一百条视频。大部分缩略图都差不多。要找出“先往下绕过花朵，再突然加速向上飞”的那一条，逐条播放很慢，文本检索也难精确表达绕行位置和节奏。

论文抓住了这类素材的特殊条件。视频共享第一帧，画面里的同一只蝴蝶有共同的起点。把之后的位置投影回这一帧，原本要在时间轴上反复观看的差异，就能在同一平面直接比较。若两条路线相似，还可以看速度曲线。[第 1–4 页，图 1–3](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=1)

## 方法

### 把视频集合变成一组从同处出发的轨迹

1. 在共享首帧上用 SAM 做多尺度分割，得到物体与局部部件。对每个掩码求中轴，选取内接圆半径最大的骨架点作为代表点。这样可以避开边界，细长或凹形物体也能在掩码内部找到一个起点。
2. 对每条视频跟踪这些点。记视频 $v$ 中对象 $i$ 的二维位置序列为 $X_i^v$。同一对象在所有视频里的轨迹都从同一个位置出发。
3. 用速度曲线补充二维路径，并用折线简化减少轨迹抖动。用户可以在整体和局部之间切换，也能通过额外的发现面板查找首帧之后才出现的物体。[第 4–6 页，图 4–7](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=4)

### 先显示最不一样的运动

若把几百条轨迹同时画出来，拥挤处会遮住细节。论文用动态时间规整（DTW）比较两条路径，允许相似动作在不同时间发生。两个视频的差异取遍所有对象后最大的那一项

$$
d(v,u)=\max_{i\in O_{\rm init}}\operatorname{DTW}(X_i^v,X_i^u).
$$

先随机选一条视频。设已经选出的集合为 $S$，下一条选取与其最近邻仍相距最远的候选

$$
v^\star=\arg\max_{v\in\mathcal V\setminus S}\min_{u\in S} d(v,u).
$$

例如，背景里只有一个小物体突然转向，也能让该视频较早展示。这个顺序有利于浏览多样性。若要估计“转向有多常见”，需要回到完整集合看频率，不能只数最早显示的几条。[第 5 页，代表轨迹选择](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=5)

![同一只蝴蝶的多条飞行轨迹、速度曲线和用户输入的筛选笔画。](/figures/siggraph-asia/2026/many-videos-browsing-interactive-visualization-of-generated-video-collections/fig05.png)

*图 5 · 比较下排 e、f、g。橙线既能画在画面里指定路线，也能画在速度图上指定节奏。绿框和红框分别约束要经过和要避开的区域。[原论文，第 5 页](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=5)*

## 实验结果

**主实验**采用被试内设计，12 位参与者都使用 MVB 和文本检索界面。两种界面共享循环播放的视频网格。研究准备了两组单物体和两组多物体素材，每组 100 条、每条 60 帧，去除了明显相机运动。每道题限时三分钟。[第 6 页，§5.1](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=6)

![蓝色为文本检索，橙色为 MVB，分别对比理解、比较、寻找典型运动和寻找罕见运动的正确率与耗时。](/figures/siggraph-asia/2026/many-videos-browsing-interactive-visualization-of-generated-video-collections/fig09.png)

*图 9 · 先看左右图的第四组，再看第三组。寻找罕见动作时，橙色正确率更高且耗时更短。寻找常见动作时，两项差异都没有达到统计显著。[原论文，第 8 页](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=8)*

| 任务 | MVB 相对文本检索的结果 |
| --- | --- |
| 理解一批视频里有哪些运动 | 用时显著缩短 |
| 比较运动 | 正确率显著提高 |
| 找到典型动作 | 正确率和用时均无显著差异 |
| 找到罕见动作 | 正确率提高，用时缩短，均达到显著水平 |

作者采用配对 $t$ 检验，总体工作负荷也有所降低，$t(11)=2.945$，$p=0.013$。典型运动任务仍需逐个确认外观，轨迹可视化提供的帮助较有限。[第 7 页，§5.2](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=7)

**组件实验**另有 6 位参与者，每个条件 3 人。寻找逐渐减速的篮球时，两组都能找到，提供速度曲线后平均时间从 50.0 秒降到 32.3 秒。寻找新出现的绿色水果时，带发现面板的 3 人全部完成，移除面板的 3 人均超时。样本很小，这两项适合作为后续实验的线索。[第 7 页，§6](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=7)

## 亮点与局限

**界面设计的取舍。** DTW 允许不同速度的相似路径对齐，适合先按形状归纳运动。速度图把被对齐过程弱化的节奏差异单独交还给用户。这也解释了为什么画一条曲线有时比反复修改提示词方便。

**作者报告的成本。** 在 RTX 4080 上处理一张首帧的多尺度分割约需 20–30 秒，在一条 60 帧视频里跟踪 34 个点约需 1.13 秒。生成素材的开销更大。文中另举 Wan2.2 的例子，用 4 张 A100 40GB 生成 100 条 832×480、81 帧的视频约需 4.5 小时。这个例子与主实验的帧数不同。若候选运动几乎重叠，浏览收益也会缩小。[第 4 页](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=4) · [第 9–10 页，图 15](https://jdily.github.io/resource/mvb/mvb_final.pdf#page=9)

**需要额外验证的边界。** 单点难以描述原地旋转和关节形变。多个对象中只要有一个点跟踪漂移，最大距离就可能把错误轨迹优先展示。带大幅运镜的视频也可能把全局相机运动误当成对象差异。这些是从表示方法推导出的风险，主实验没有给出相应误差率。

## 延伸思考

**怎样区分真实的罕见运动与跟踪失败？** 在已知轨迹的视频集合中加入少量遮挡、漂移和相机平移。比较原始最大距离、按跟踪置信度加权的距离，以及去掉相机运动后的距离。固定只显示前十条代表轨迹，记录真实稀有动作召回率、错误轨迹占比与用户找到目标的时间，检验降低误报是否也会抹掉真正的异常动作。

图 5 和图 9 截取自 Jotaro Sakamiya、George Xu、Anran Qi、I-Chao Shen、Nadav Z. Cohen、Yuki Koyama 和 Takeo Igarashi 的 [Many-Videos Browsing 论文](https://doi.org/10.1145/3829340.3842229)，© 2026 作者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。中文图注为本笔记撰写。

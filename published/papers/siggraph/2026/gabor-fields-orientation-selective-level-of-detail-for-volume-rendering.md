---
title: 'Gabor Fields: Orientation-Selective Level-of-Detail for Volume Rendering'
authors:
- Jorge Condor
- Nicolai Hermann
- Mehmet Ata Yurtsever
- Piotr Didyk
institutions:
- Università della Svizzera italiana
conference: SIGGRAPH
year: 2026
track: Journal
category: Rendering
tags:
- Volume Rendering
- Gabor Kernels
- Level of Detail
- Frequency Analysis
- Path Tracing
paper: https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf
project: https://arcanous98.github.io/projectPages/gaborVolumes.html
code: https://github.com/Arcanous98/gabor_fields
doi: 10.1145/3811369
priority: 90
status: completed
summary: Gabor Fields 用高斯核保留体积轮廓，用带方向的波纹补足细节，让渲染器按观察距离和光线方向跳过贡献很小的部分。
publish: true
public_figures:
- /figures/gabor-fields/fig02.png
- /figures/gabor-fields/fig03.png
---

# Gabor Fields: Orientation-Selective Level-of-Detail for Volume Rendering

## 一句话总结

Gabor Fields 用高斯核保留体积轮廓，用带方向的波纹补足细节，让渲染器按观察距离和光线方向跳过贡献很小的部分。

## 研究背景

### 同一团烟，远看和近看各需多少细节？

镜头拉远时，烟柱边缘的小涡旋会缩到一个像素以内。继续逐个计算这些涡旋很费时，采样不足还会让画面闪烁。体素网格可以预存几级模糊版本，随距离切换。用一群高斯椭球表示烟雾时，这件事就难了。

小高斯核的频谱也在零频附近有很强的响应。直接删除它，连烟雾的平均密度都会改变。扩大每个高斯核可以平滑细节，却会增加核之间的重叠，让一条光线遇到更多图元。论文图 2 中，解析滤波后的最粗一档渲染耗时达 1,754 毫秒，Gabor 筛选在同一档为 10 毫秒。这个例子说明，**画面越模糊，计算量未必越小**。

![三种细节层次策略的烟柱投影和功率谱。每行从左到右减少细节，分别采用 Gabor 筛选、高斯解析滤波和高斯筛选。](/figures/gabor-fields/fig02.png)

*图 2 · 先看最右一列。前两行都保住了烟柱的轮廓，红色频谱也都缩到中心。第三行直接删除小高斯核，烟柱几乎消失，频谱外围却仍有亮点。[原论文，第 5 页](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=5)*

## 方法

### 用一组图元同时表示轮廓和纹理

记归一化的三维高斯核为 $G(x;\mu,\Sigma)$。把它乘上一列平面波，就得到各向异性 Gabor 核。

$$
g(x)=G(x;\mu,\Sigma)\cos\!\big(\omega^\top(x-\mu)\big)
$$

$\omega$ 决定振荡的方向与快慢。取 $\omega=0$ 时，核退化为普通高斯。提高频率后，频谱分成以 $+\omega$ 和 $-\omega$ 为中心的两个峰。于是可以把整体密度交给零频核，把局部的增减交给非零频核。每个残差核都带有可供筛选的方向与频率信息。[原文式 6、附录式 61](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=19)

```mermaid
flowchart LR
    A["体素密度场"] --> B["高斯核拟合低频"]
    B --> C["Gabor 核补足残差"]
    C --> D["按频率和方向分组"]
    D --> E["逐条光线筛选并积分"]
```

训练先对体素密度场构建高斯金字塔，拟合最模糊的一层，再联合拟合剩余细节。作者从不同方向渲染投影图，用 L1 与 SSIM 损失约束重建，用正则项限制过高频率与过大尺度。优化共 300 轮，每 30 轮重新分配一次几乎不贡献密度的图元。[第 8–9 页，式 22–33](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=9)

### 光线沿哪个方向穿过波纹？

设想一条光线横穿许多明暗交替的条纹。沿线积分时，残差的正负两部分会彼此抵消。若光线一直沿同一条纹前进，这种抵消就弱得多。用射线与频率向量夹角 $\theta$ 定义 $a=|\cos\theta|$，论文采用以下重要性权重，其中 $f_0$ 表示峰值频率。

$$
w(a)=\exp\!\left(-\frac{f_0^2a^2}{2}\right)
$$

当射线平行于频率向量时，$a=1$，权重随频率快速下降。垂直时，$a=0$，权重为 1。这给了渲染器一个机会，在做求交测试前就跳过整组图元。[第 7 页，图 3–4、式 17](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=7)

![三组不同频率的二维 Gabor 核及其功率谱。频率逐列增大，两个谱峰的距离随之增大。](/figures/gabor-fields/fig03.png)

*图 3 · 上排的条纹从左到右越来越密，下排的两个亮斑也随之远离原点。从原点看去，亮斑覆盖的半角从 90° 缩至 28.5°，解释了高频核为何更适合按方向筛选。[原论文，第 7 页](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=7)*

### 节省的时间来自哪里？

作者在 Mitsuba 3 中使用 OptiX 可见性掩码，对每一条光线选择要访问的图元组。一个实用策略是始终保留低频高斯层，再抽取部分高频层，按抽样概率修正其贡献。随后只对入选的图元求交，利用解析线积分累积光学厚度。提前筛选还能省去遍历加速结构的时间。[第 8 页，第 4.6 节](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=8)

## 实验结果

### 同样数量的图元能保留多少细节？

下表摘取投影重建实验。每行的两种表示使用相同数量的图元，PSNR 越高越好。

| 场景 | 图元数 | 高斯 PSNR | Gabor PSNR | 提升 |
| --- | ---: | ---: | ---: | ---: |
| Dust Devil | 24,576 | 49.12 dB | 52.54 dB | 3.42 dB |
| Smoke | 16,384 | 47.20 dB | 50.08 dB | 2.88 dB |
| Explosion | 24,576 | 51.47 dB | 53.12 dB | 1.65 dB |
| WDAS Cloud（1/8） | 24,576 | 46.92 dB | 47.15 dB | 0.23 dB |

六个场景的平均 PSNR 从 47.44 增至 49.39 dB。单个 Gabor 核多存一个调制参数，因此同等图元数下仍有存储开销。例如 Smoke 的高斯表示占 0.62 MB，Gabor 占 0.69 MB，原体素网格为 10.53 MB。[第 11 页，表 3–4](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=11)

### 快多少，又付出了什么代价？

在 WDAS Cloud 多次散射实验中，三种设置都使用 RTX 6000 和每像素 512 个样本，以 4,096 个样本的收敛图为参考。FLIP 为感知误差，越低越好。

| 对同一 Gabor 场采用的策略 | 耗时 | FLIP | RMSE |
| --- | ---: | ---: | ---: |
| 完整积分 | 977 秒 | 0.014 | 0.0078 |
| 主路径随机选取频带 | 623 秒 | 0.022 | 0.0094 |
| 进一步让阴影射线只访问低频层 | 522 秒 | 0.031 | 0.0134 |

最激进的设置节省了约 47% 的时间，感知误差也升至原来的两倍以上。另一个实验把 176 只体积兔子的有效图元数从 5,857,280 降至 759,164。这里的 7.7 倍是图元数量的比例，实际耗时还受场景遍历和积分成本影响。[第 12–13 页，图 10–11](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=12)

### 消融实验

在 Bunny 上，去掉尺度正则项只损失 0.08 dB，渲染却从 24.1 毫秒变成 37.7 毫秒。若只按图像误差挑选模型，就很容易忽略图元变大带来的求交开销。[第 10 页，表 2](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=10)

## 亮点与局限

**亮点**是同一份数据可以服务多个画质目标。镜头拉远时删减高频，视线离开注视中心时减少细节，运动模糊时还可以利用运动方向筛除会相互抵消的波纹。每次都能沿用原有图元。[第 13–14 页，图 12–14](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=13)

**随机筛选会引入偏差。** 即使对光学厚度 $\tau$ 的估计无偏，透射率 $T=e^{-\tau}$ 仍受指数函数凸性影响。由 Jensen 不等式可得 $\mathbb E[e^{-\hat\tau}]\ge e^{-\mathbb E[\hat\tau]}$。这意味着随机估计可能让介质显得过于通透。多次散射中，这个问题还会影响后续路径。[第 7–8 页，式 18–20](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=7)

**拟合和部署也有边界。** 作者报告在 RTX 4090 上完整拟合需要约 0.1–2 小时。过度平滑底层会让轮廓出现光晕，边缘还可能产生少量负密度。此外，作者的高度优化体素基线在一些场景中依然更快。[第 14–15 页，第 8 节](https://arcanous98.github.io/assets/data/papers/gabor_fields_arxiv_final.pdf#page=15)

## 延伸思考

**镜头运动时，逐帧看不出的误差会不会闪烁？** 可以固定一团烟，分别让相机沿直线靠近和绕烟旋转。前者主要触发频率层级变化，后者更容易触发方向筛选。在相同渲染时间下，对比固定阈值、逐帧独立采样和沿运动轨迹复用随机数三种策略。除了单帧 FLIP，还可以对比相邻帧与参考序列的亮度变化差。这个实验设想可帮助判断，哪些筛选方式适合单张预览，哪些能用于连续镜头。

---

正文插图截取自 Jorge Condor、Nicolai Hermann、Mehmet Ata Yurtsever 和 Piotr Didyk 的 [Gabor Fields 论文](https://doi.org/10.1145/3811369)图 2 和图 3，中文图注为本笔记撰写。论文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可，前两位作者贡献相同。

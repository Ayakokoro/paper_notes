# Paper Notes

[在线阅读](https://ayakokoro.github.io/paper_notes/) · [SIGGRAPH Asia 2026 导读](https://ayakokoro.github.io/paper_notes/reports/siggraph-asia-2026.html) · [8DNA 中文精读](https://ayakokoro.github.io/paper_notes/papers/siggraph/2026/8dna.html) · [部署记录](https://github.com/Ayakokoro/paper_notes/actions)

收录 SIGGRAPH、SIGGRAPH Asia 和 EGSR 论文。中文精读由 Codex 辅助整理，公式、实验数据和结论请以原论文为准。插图出处、作者与许可见各篇笔记。收藏与显示偏好存放在当前浏览器里。

## 本地阅读

个人用的图形学论文库。双击同目录下的 **`start.bat`**，或在 PowerShell 中运行 `pnpm.cmd docs:dev`，在浏览器中访问 [本地论文库](http://127.0.0.1:5173/)。使用命令行启动时，以终端显示的端口为准。窗口需保持打开，按 Ctrl+C 可停止服务。

- [8DNA 中文精读](published/papers/siggraph/2026/8dna.md) 展示完整模板。点击左侧“精读笔记”查找其他已完成笔记。
- 使用 Ctrl+K 可以搜索标题、作者、机构、标签、DOI 和中文笔记全文。多个关键词用空格分开，可以叠加年份、发表轨道、会议和研究方向。
- 点击论文打开详情。精读页可点目录跳转、放大插图、打开本地 PDF。点击图片查看带图注的大图，再点击想看的部位可放大到原始像素。用“查看原文页”核对 PDF，按 Esc 退出。未分析的论文页提供该篇对应的精读命令。
- 书签、视图和配色偏好保存在当前浏览器的站点存储中。更换主机名或端口会换一套偏好。笔记内容全部保存在 Markdown 中。

## 初始化新环境

需要 Node.js LTS、pnpm 和 uv。当前项目已安装依赖，网页中复制出的命令会直接使用项目目录里的 Windows Python 虚拟环境。迁移到其他电脑时，在项目根目录执行以下命令。

```powershell
uv sync --frozen
pnpm.cmd install --frozen-lockfile --ignore-scripts
if (!(Test-Path docs/papers)) { Copy-Item -LiteralPath published/papers -Destination docs/papers -Recurse }
if (!(Test-Path docs/public/figures)) { Copy-Item -LiteralPath published/public/figures -Destination docs/public/figures -Recurse }
pnpm.cmd docs:dev
```

如果使用 pip 安装了 uv 但终端找不到命令，可把 `uv sync --frozen` 换成 `python -m uv sync --frozen`。

阅读笔记无需登录 Codex。抓取目录和下载原文需要联网。生成新笔记时需要已登录的 Codex CLI，脚本也能查找 Windows 上 VS Code 扩展附带的 codex.exe。用 ChatGPT 账号登录时使用对应账户额度，无需 API Key。**生成精读会把 PDF 提取的文本、最多三页截图和两张候选原图交给 Codex 服务处理**。只处理你可以发送的材料。浏览网站、搜索、同步目录和仅下载都不会调用模型。

## 按年份增量导入

每次调用只处理一个会议和一个年份。下面的命令导入 2025 年三个会议，可将年份改成目标年份。先加 `--dry-run` 预览。每次正式运行只新增不存在的条目，同一会议和年份下按 DOI 和规范化题名查重，保留已写入的笔记。若同步很多篇，可先关闭开发服务器，导入后再启动。

```powershell
foreach ($venue in 'siggraph', 'siggraph-asia', 'egsr') {
    ./.venv/Scripts/python.exe -X utf8 scripts/crawl.py --venue $venue --year 2025
}
```

导入脚本使用 [Ke-Sen Huang 的年度索引](https://kesen.realtimerendering.com/)。预置的 SIGGRAPH 2025 条目还根据 [Crossref](https://www.crossref.org/) 唯一匹配的题名补充了部分 DOI 和发表轨道。页面计数反映本地收录情况。默认跳过明确标识的往届期刊展示和工业报告，`--include-presentations` 可纳入。没有标明轨道时保留 Unknown。索引更新可能滞后或存在重复、缺漏，部分年份的网页结构也可能不同。研究方向依照场次名和标题中的关键词初步划分，可以直接修改 Markdown 文件头。2026 年预置了部分 SIGGRAPH 条目。

## 用 Codex 精读

下列命令分别预览待处理项、仅下载原文，以及精读一篇。生成脚本按文件名排序，默认一次最多处理一篇，确认效果后可用 `--limit 5` 等控制批量大小。精读自动跳过 `completed`。用网页中的“复制命令”或传入 `--slug` 可指定文件名（去掉 .md）。

```powershell
./.venv/Scripts/python.exe -X utf8 scripts/analyze.py --venue siggraph --year 2026 --category Rendering --limit 5 --dry-run
./.venv/Scripts/python.exe -X utf8 scripts/analyze.py --venue siggraph --year 2026 --slug points-as-tori-fast-pointwise-signed-distance-for-point-clouds --download-only
./.venv/Scripts/python.exe -X utf8 scripts/analyze.py --venue siggraph --year 2026 --slug points-as-tori-fast-pointwise-signed-distance-for-point-clouds
```

脚本先尝试本地 PDF，再查公开 PDF 链接或项目页中的候选链接。下载失败时，按下面的相对路径手动放入有权访问的 PDF，重新执行即可。扫描件需要先做 OCR。分析时，PyMuPDF 提取带页码的全文与选定页面，Codex 在只读模式下返回结构化数据，脚本校验六个栏目后才写回。失败时检查报错并重跑。实验数据、公式和引文仍需对照原论文核实。

## 精读配图

生成新笔记时，脚本在 PDF 中定位带编号的英文图注（如 Fig. 2. 或 Figure 2:），按栏宽、相邻段落和图形边界提取候选区域，保留图中的箭头、图例和文字。方法部分优先选流程图或关键原理，实验部分优先选对比或消融。Codex 在同一次精读中判断候选图能否帮助理解，在相关段落旁写入中文图注。程序用 PDF 中的图号和页码生成链接，只保存被采用的图。

自动识别适合图注在下方的常见单栏或双栏论文。扫描版、图注在侧边或排版复杂时可能漏图或截断，建议点开原页核对。无法可靠定位时仍可生成纯文字笔记。已经完成的笔记不会自动重写。

## 文件和模板

- `docs/papers/<会议>/<年份>/<文件名>.md` 保存 YAML 元数据与精读正文。
- `pdfs/<会议>/<年份>/<文件名>.pdf` 是本地原文，和 Markdown 同名。放入新 PDF 后可重启站点刷新链接。
- `docs/public/figures/` 存论文配图。预览图取自相应笔记的作者项目页或原论文，供本地研究阅读。无配图条目使用程序生成的线框装饰。
- `prompts/summary.md` 控制中文笔记的深度、格式和证据要求。
- `docs/.vitepress/theme/` 控制布局和样式。VitePress 构建时扫描笔记并生成索引，不需要维护数据库或手写 JSON。

手写内容放在文末的 `## 个人笔记` 下。自动分析只处理空白或仅含标题与个人笔记的未完成条目，若有其他正文将跳过。修改已完成的笔记直接保存即可。建议备份 Markdown 和原始 PDF，避免仅复制静态网站。

## 验证和静态构建

```powershell
./.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests
pnpm.cmd docs:build
pnpm.cmd docs:preview
```

开发服务器运行时，可以用 `node tests/browser.mjs` 做浏览器测试。静态预览由本机 Python 在 4173 端口提供。测试默认使用 Windows 本机 Edge 或 Chrome，也可设置 `BROWSER_PATH` 和 `BASE` 指向浏览器与待测服务器。测试通过模拟 Codex 响应验证脚本，浏览器测试仅浏览页面，都不消耗模型额度。

静态文件输出到 `docs/.vitepress/dist/`，包括匹配的本地 PDF。适合本地查看，请勿直接公开整个构建目录。

## 发布到 GitHub Pages

本地在 `docs/papers/` 写笔记，原始图片放在 `docs/public/figures/`。这两个目录与 `pdfs/` 均由 Git 忽略，请单独备份。公开仓库和网站仅使用导出的 `published/` 副本。请勿在副本中直接编辑，下一次导出会刷新内容。

| 本地 Markdown 文件头 | 公开内容 |
| --- | --- |
| 未设置发布标记 | 仅论文目录信息，包括标题、作者、标签和链接 |
| `publish_summary: true` 且尚未完成精读 | 目录、中文摘要导读和来源网址 `summary_source`。后续完成精读需要单独确认发布 |
| `publish: true` 且 `status: completed` | 目录、摘要与精读正文，遇到“个人笔记”标题即截断 |
| `publish: false` | 整条记录从下次导出移除，旧提交仍保留历史 |

[SIGGRAPH Asia 2026 专题](published/reports/siggraph-asia-2026.md)是独立整理的公开快照。更新或撤回其中的文字时也要编辑专题文件。

把私人内容集中放在文末的 `## 个人笔记` 下。仅在有权公开发布时，将封面或正文图的站内路径加入文件头的 `public_figures` 数组，并在正文注明来源、署名、许可和改动。未列入的论文配图只保留原文页链接和说明。不要在元数据或正文中放私密信息。

```yaml
publish: true
public_figures: [/figures/8dna/fig07.png]
```

日常更新只需在项目目录运行 `pnpm.cmd pages:publish`。它会导出公开副本、构建静态网页，将 `published/` 提交到 `main` 并把网页推送到 `gh-pages`。GitHub Pages 使用该分支根目录和 `.nojekyll` 发布。仅推送 `main` 不会更新网站。发布不会调用 Codex 或运行爬虫。

如需提前检查，运行以下命令。第一条会刷新本地副本和构建目录，不提交、不推送。预览地址为 [本机公开版](http://127.0.0.1:4174/paper_notes/)。

```powershell
pnpm.cmd pages:publish --dry-run
git status --short -- published
pnpm.cmd pages:preview
```

确认页面后按 Ctrl+C 结束预览，再发布。站点代码若有变更，先单独检查并提交到 `main`，保持本地与远程同步。不要强制添加被忽略的源笔记和 PDF。

```powershell
pnpm.cmd pages:publish
```

只想查看 GitHub 上的公开副本时，安装 Node 依赖后运行 `pnpm.cmd pages:build` 和 `pnpm.cmd pages:preview` 即可。预览时可在另一终端设置 `$env:PUBLIC_SITE='true'` 后运行 `node tests/browser.mjs`，覆盖子目录下的导航、搜索、插图和原文链接。

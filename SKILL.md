---
name: om-draft-writer
description: 为机动车辆（摩托车/ATV/UTV/SSV 等）用户手册撰写或续写小节初稿。默认交付 pptx「制作指示稿」——A4 横向、双栏连续流、一步一列（步骤句+该步截图+图下引用名称）、配图独立文件夹+清单，供 DTP 排版，不提交客户；用户明确要求 Word 时才出 .docx 原生稿。适用于"撰写/续写/改写某小节""按 base 母本改稿""参考竞品写""带配图说明""做制作指示稿"。不用于全项目资料盘点与参数核对（走 om-source-audit），也不用于对既有稿件的终审校对（走 manual-review-checker）。跨 agent 工具通用，仅依赖本机 Python 与 Office。
---

# 机动车辆用户手册小节初稿撰写

按以下七步为机动车辆用户手册撰写单个小节初稿：选项目包 → 定编号 → 提取竞品 → 核查本车 → 选图制图 → 撰写正文 → 生成并验收 Word。

技能本体不含任何客户/车型数据：所有项目事实（资料路径、术语表、样式参数）来自**项目包**，见第 0 步。

## 载体路由（先定交付物，再动笔）

| 用户要求 | 载体 | 依据 |
|---|---|---|
| 未指定 / 说"写某小节""做初稿""出制作指示稿" | **pptx 制作指示稿（默认）** | `references/pptx-indicator-draft.md` + `assets/pptx_flow_template.py` |
| 明确说"要 Word / docx / 交客户的原生稿" | .docx | 本文第 5–7 步 + `assets/docx_style_template.py` |

pptx 指示稿是给 DTP 的中间稿：文字即最终中文定稿来源，图下黄底红字标注图片文件名，不编图号，章节号未定用 `XXX`。

## 与另两个技能的边界

- 全项目资料盘点、参数核对、冲突清单 → `om-source-audit`（不要在本技能里重做）
- 对既有稿件的校对/终审 → `manual-review-checker`
- 判定不了问用户，不猜。

## 前置要求

- Windows；Python 需 `pymupdf`、`openpyxl`、`Pillow`、`python-docx`（首次使用先跑 `scripts/check_env.py` 自检）。
- docx 验收优先用 officecli（独立 CLI，`officecli validate` / `officecli view <file> issues`）；officecli 不可用时按第 7 步降级阶梯执行。视觉检查：`scripts/convert_docx_pdf.ps1` 转 PDF 后逐页 Read 页面图。
- 开工前必读所选项目包的 `sources-map.md`（定位资料）与 `terminology.md`（术语硬约束）；结构与警告规范见 `references/writing-style.md`。
- 强事实约束（通用原则）：忠实于大纲、配置表、工艺文件与竞品原文，禁止编造；证据不足的参数在正文用 `XXX` 占位写成可读句（正文不写「待确认」字样），并在文末汇总待确认事项表。竞品数值（负载、容量等）不得套用为本车参数。

## 工作流

### 0 定位并加载项目包

- 项目包 = 项目工作区下的 `om-project/` 目录，含三个文件：
  - `sources-map.md` — 项目资料路径与竞品 PDF 页码表（必读）
  - `terminology.md` — 本项目术语锁定表（必读，没有则按 `references/terminology-method.md` 先建立）
  - `style-params.md` — 版式参数覆盖项（可选；缺省用 `references/writing-style.md` 默认值）
- 定位顺序：当前工作区 `om-project/` → 用户提供路径 → 询问用户。找不到项目包时不要凭空猜测资料位置，直接询问。
- 从 `sources-map.md` 获取项目主目录、大纲/配置表/工艺文件路径、竞品清单、素材目录、交付位置与图号现状。
- 空白项目包模板：`templates/project-pack/`；为新客户建立术语表的完整方法见 `references/terminology-method.md`。

### 1 定编号与定位

- 用 openpyxl read_only 读最新《目录大纲》xlsx，确认本小节标题与编号；编号未定稿时沿用已交付章节的占位体系（如 `5.XX`、`5.XX.1`），图号从已交付稿最大图号 +1 连续编号。
- 用户口述编号与大纲不符时以最新大纲为准，低风险推断直接在交付说明中一句话交代。

### 2 提取竞品章节

- 按项目包 sources-map.md 中竞品 PDF 页码，用 `scripts/extract_pdf_pages.py` 提取目标页文字并渲染 PNG 查看图示。
- 提取要点：部件名称、位置、开启/使用/收纳操作、负载限制、警告事项。
- 竞品术语按项目包 terminology.md 的改写规则转换为本车对应件（如 ATV→UTV：骑行前检查→行驶前检查、车把→方向盘）。

### 3 核查本车配置

- 用 openpyxl read_only 扫《配置表》与总装/部装工艺 xlsx，确认本小节部件的零件号、数量、装配位置。
- 配置表中"期望/建议"类条目（如"最好放个储物箱"）不等于已配置：正文须标"以实车为准/待工程确认后补充"，不得写成已具备的功能。

### 4 选图制图

- 素材来源以项目包 sources-map.md 登记的目录为准：宣传照片（`.jfif` 先用 `scripts/jfif_to_png.py` 转 PNG 再 Read）、车辆 3D 截图（png，优先选用）。
- 先用 `scripts/make_figure_grid.py` 生成缩略拼图整体筛查，再裁剪定位细节；用 `assets/figure_label_template.py` 的 label/leader 函数加编号圆圈与引导线。
- 标注后必须 Read 检查：标注点位置准确、引导线不遮挡主体、文字标签不出界。
- 无本车素材时，可裁剪竞品 PDF 页示意图作参考，图下加"（参考示意图，正式版须替换为本车照片或三维图）"。

### 5 撰写正文

- 复制 `assets/docx_style_template.py` 为 build 脚本：改 WORK/FIG/OUTPATH 与正文；样式参数（字体、字号、警告色、缩进）以项目包 style-params.md 为准，无覆盖项用模板默认值。
- **载体为 pptx 指示稿时**：不用 docx 模板，改复制 `assets/pptx_flow_template.py`，只改 `FIGDIR`/`OUT`/`STREAM` 三处；内容按"一步一列"组织（每步一句 + 该步截图），警示块用 `W([("warn_t","注意"),("warn_i","…")])`，章节号写 `XXX`，正文不写"（图N）"。配图先复制到 `<章节名>_配图/` 并跑 `scripts/make_figure_index.py` 生成清单。
- 结构：H1 小节 → 引言段 → H2 分节（位置总览 → 各部件独立小节 → 使用注意事项）→ 文末"待确认事项"表。
- **步骤编号每个小节从 1 起**：小节（H2）内的 step_item 编号独立起编，不接上一小节续号（如 7.3.2 从 1. 开始，不接 7.3.1 的 7.、8.）；跨小节连续的只有图号。生成后须核一遍每小节首步是否为 1。
- 正文、警告块、图注格式见 `references/writing-style.md`；术语严格按项目包 terminology.md。

### 6 生成与验收

1. 运行 build 脚本生成 docx。
2. 验收（降级阶梯，按序尝试）：
   - a. officecli 可用 → `officecli validate <docx>` + `officecli view <docx> issues`，修复全部报错（表格 OOXML 顺序问题用模板内 fix_tcpr_order / fix_tr_props）。
   - b. officecli 不可用 → 用 python-docx 重新打开文档做结构自检（标题层级、图号连续性、术语表禁用词扫描、待确认表存在性）。
   - c. 全部失败时至少完成第 3 步视觉检查，并在交付说明中注明未做结构校验。
3. 用 `scripts/convert_docx_pdf.ps1` 转 PDF（需本机 Word），逐页 Read 页面图检查排版（空白页、文字溢出、中文乱码、图注错位、标注缺失）。
4. **pptx 指示稿验收**：PowerPoint COM 导出每页 PNG 后逐页目视（文字溢出、图片压字、引用名是否黄底红字、警示块红色且名称无冒号）；机器自检：正文无"（图"、引用名与配图清单一一对应、无残留旧编号。
5. 交付：最终回复 ≤300 字、≤8 行，说明编号处理与待确认项。

## 参考文件（按需读取）

- `references/pptx-indicator-draft.md` — **pptx 制作指示稿规范**（横向双栏流排、一步一列、引用名样式、不加制作说明页、配图契约、常见坑）
- `references/writing-style.md` — 正文结构、警告块（危险/警告/注意/注释，红色、名称不带冒号）、图注与表格规范
- `references/terminology-method.md` — 如何为新项目/新客户建立术语锁定表（方法论）
- `templates/project-pack/` — 项目包空白模板（sources-map / terminology / style-params）

## 模板资产（不可直接执行，作为代码蓝本复制后填内容）

- `assets/pptx_flow_template.py` — **pptx 指示稿排版引擎**（A4 横向 · 双栏连续流 · 图片自适应缩小 · 黄底红字引用名 · 不加制作说明页）
- `assets/docx_style_template.py` — python-docx 样式系统模板
- `assets/figure_label_template.py` — PIL 编号标注（label/leader）函数模板

## 脚本

- `scripts/check_env.py` — 依赖自检（pymupdf/openpyxl/Pillow/python-docx/officecli/Word COM）
- `scripts/extract_pdf_pages.py` — PDF 指定页提取文字 + 渲染 PNG
- `scripts/extract_pptx_media.py` — 从客户 pptx 按页提取内嵌图（自动排除背景图，低分辨率告警）
- `scripts/make_figure_index.py` — 生成/校验配图清单 CSV（DTP 找图）
- `scripts/jfif_to_png.py` — jfif 转 PNG
- `scripts/make_figure_grid.py` — 图片缩略拼图整体筛查
- `scripts/convert_docx_pdf.ps1` — Word COM 将 docx 转 PDF（Windows，需本机安装 Word）

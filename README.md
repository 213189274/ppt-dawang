# PPT大王 Skill

## PPT大王 1.5.0 · 案例驱动的演示工作台

[网页源码](docs/index.html) · [接入自己的文件与 SQLite](references/connect-sources.md) · [页面决策与返工检查](references/case-gate.md) · [按场景制作](references/case-practice.md)

- **快速创作**。打开工作台的「这一次，讲什么？」。导入 DOCX、PPTX、PDF 或文字材料，比较三种五页方案，按原文展开，替换配图、改文字和导出。浏览器用规则给出初稿，背景与照片合成，正文为原生文本。
- **Image 先行**。材料或旧稿出效果图，按反馈改图。确认指定稿后再分层重建文字、图形、图表和独立图片。
- **专项精修**。核心技术与攻关历程、原稿续修、换模板、局部重设计、竞赛重排、素材拆件、逐页口述稿与手卡、图像检测压缩、配套文书。
- **我的案例库**。无现成库也能使用。索引与原件保留在各自电脑。可按案例原图和逐页笔记建立本机检索权重与邻页关系，不在仓库中分发团队案例、个人路径或账号凭据。

在项目根目录安装依赖并启动本机版。

```shell
python -m pip install -r requirements-library.txt
python scripts/workbench.py
```

网页由 docs 目录独立提供。在线版可将任务包交给 ChatGPT、Claude、DeepSeek、Hermes Agent 或 WorkBuddy。本机版可选已登录的 Codex、Claude Code、Hermes Agent、CodeBuddy CLI，或使用 DeepSeek 文本接口、逐页 Image API。需要系统支持 Tk 确认窗口。提交后会请求确认，使用当前登录及可用工具处理选定的材料，可能计入账户用量。Image 可用性取决于实际客户端。未确认不会向模型提交任务。按 Ctrl+C 停止本机服务。

[竹里有光 · 试挂餐灯](docs/weave3.jpg) 展示了如何用座位、桌面和墙上的投影解释试挂要看什么。三套展示案例采用 Image 整页效果图，下载时保留画面，另在演讲者备注写入对应文案。需要可编辑文件时先确认样稿，再选择分层还原。

示例项目及插图用于演示，不代表真实成果。浏览器依赖 PptxGenJS、JSZip 和 PDF.js，许可证见 docs/vendor。


**1.5.0 · 2026-12-14**

按材料制作、改版和精修演示文稿。把赛道要求、真实图证、页面结构和配套文稿放在一起核对。安装后使用 `$ppt-dawang` 调用，也可直接描述任务。

- [材料与场景制作手册](references/material-playbook.md) 涵盖商业计划、申报、调研、科研答辩、教学、职规赛、项目汇报、讲稿和证明材料。
- [本地案例库](references/library.md) 支持导入 HTML 和本地配图、按材料与场景检索、记录内页用途和版式。公开包只含方法与工具，个人案例留在本地。
- [讲稿同步](references/script-sync.md) 可对照新版 PPT 调整已有 Word 稿，附图片质量检查与分级压缩工具。

### 示例

> 按这份项目策划书做一套创业路演 PPT。先找同类项目的调研、产品和运营内页，按我提供的走访记录和试销台账重新构图。预测与已完成数据分开，同时给出逐页口述稿。

## 包内有什么

- `SKILL.md`：触发条件、执行顺序、硬约束及按需阅读入口。
- `references/`：完整流程、三条工作线、设计与证据规则、项目适配、质量门槛、回归测试。
- `templates/`：项目合同、逐页映射、要求记录、素材与数据记录、智能体任务单、交接与验收模板。
- `scripts/`：原稿保护/工作区初始化脚本、只读PPTX预检脚本。
- `tests/`：脚本自测与对话场景验收。

## 如何使用

安装后可通过 `$ppt-dawang` 调用「PPT大王」。

在能够加载自定义Skill的工作环境中，交给该环境按其支持的方式加载此文件夹。不同宿主的导入方式可能不同；**提供此包不等于已经安装到你的账号，也不会自动恢复旧智能体或同步到其他设备。**

在新对话中也可以上传本压缩包和待修改PPT，明确要求先读取`SKILL.md`，再按它执行。仅上传文件本身不代表宿主一定会自动加载Skill。

可直接发送：

> 使用《PPT大王》Skill修改这套PPT。先读取SKILL.md，以我确认的可编辑版本为母版，以最新图片版核对页序；按本轮逐页要求修改，不从头制作，不使用AI生图。保留已确认字体、照片与艺术字，检查后同步交付可编辑版和50MB以内的图片版。能调用子智能体时按包内三条工作线分工，不能调用就由主执行者执行并说明实际状态。

## 默认锁定的经验

普通标题沿用清晰的微软雅黑加粗；封面与尾页艺术字独立保留。改字体不回退文案，改标题不叠加标签，改照片不顺带更换其他素材。页序按内容匹配，同一可编辑主稿导出两个版本。所有图片证据用真实素材，数据不以缺失为由编造；估算与实测分开呈现。

项目明确要求优先，按作用范围更新合同，不从其他项目继承页数、标识、配色或能力模型。

## 三条工作线

按需分工为数据核验、内容审校和视觉编辑，详见 [分工说明](references/agent-roles.md)。

## 可选脚本

建议 Python 3.11 或更高版本。原稿预检和初始化只需标准库。图像和案例库工具需要 Pillow，Word 同步需 lxml，依赖见 requirements-library.txt 和 requirements-sync.txt。

```bash
# 复制原稿并建立隔离工作区。目标目录必须不存在。
python3 scripts/init_revision.py \
  --source "/path/to/source_editable.pptx" \
  --order-reference "/path/to/order_reference.pptx" \
  --project-dir "/path/to/new_revision_workspace"

# 结构检查，不改PPT。
python3 scripts/pptx_preflight.py "/path/to/final_editable.pptx" \
  --report "/path/to/qc/editable.json"

# 图片版检查；50MB为50,000,000字节。
python3 scripts/pptx_preflight.py "/path/to/final_images.pptx" \
  --report "/path/to/qc/images.json" --max-mb 50 \
  --compare "/path/to/final_editable.pptx"

# 自测只使用临时构造的结构样本，不修改用户PPT。
python3 -m unittest discover -s tests -v
```

`pptx_preflight.py`核对压缩包结构、可见页顺序、文本/图片对象、声明字体、基础越界候选、内部文件引用、字节数及两版页数/页面尺寸。它**不渲染、不判定事实正确、不检查字体安装，也不能自动认定所有重叠、图像清晰度和可编辑性合格**。详细能力及边界见`references/quality-gates.md`。


## 开源许可证

本仓库按 [MIT 许可证](LICENSE) 开源。

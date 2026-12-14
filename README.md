# PPT大王

[打开网站](https://213189274.github.io/ppt-dawang/) · [在线试用](https://213189274.github.io/ppt-dawang/#studio) · [下载完整 Skill](https://github.com/213189274/ppt-dawang/archive/refs/heads/main.zip) · [接入本地案例库](references/connect-sources.md)

有一份项目材料，先看它适合怎样讲。手上已经有 PPT，可以指定保留哪些页、哪些图，只改需要改的地方。

[![PPT大王网站首页，第一套作品为竹里有光](examples/home.jpg)](https://213189274.github.io/ppt-dawang/)

## 三套作品，从封面看到最后一页

[在网站逐页看大图](https://213189274.github.io/ppt-dawang/#story)。每套五页，都是 Image 逐张设计的图片版 PPTX，正文另存于演讲者备注。人物、设备、项目记录和图表读数均为演示素材。需要改动文字、图表或实物图时，先选定效果稿，再分层重建。

| 01 · 竹里有光 | 02 · 稻田巡诊 | 03 · 深蓝滑翔 |
| --- | --- | --- |
| [下载竹编灯具提案](https://github.com/213189274/ppt-dawang/raw/refs/heads/main/examples/weave.pptx) | [下载田间服务方案](https://github.com/213189274/ppt-dawang/raw/refs/heads/main/examples/field.pptx) | [下载观测方案](https://github.com/213189274/ppt-dawang/raw/refs/heads/main/examples/ocean.pptx) |
| ![竹里有光](docs/weave.jpg) | ![稻田巡诊](docs/field.jpg) | ![深蓝滑翔](docs/ocean.jpg) |
| ![疏密与光线](docs/weave1.jpg) | ![从田块找到叶片与根系](docs/field1.jpg) | ![不同深度的水温](docs/ocean1.jpg) |
| ![选篾定形收边](docs/weave2.jpg) | ![从航拍到填单](docs/field2.jpg) | ![滑翔原理](docs/ocean2.jpg) |
| ![试挂餐灯](docs/weave3.jpg) | ![三份记录对照](docs/field3.jpg) | ![测温与水深](docs/ocean3.jpg) |
| ![三种灯罩比较](docs/weave4.jpg) | ![回访检查](docs/field4.jpg) | ![海试复查](docs/ocean4.jpg) |

**为什么这样画？** 餐灯挂多高，要坐到餐桌旁看视线。田块出了问题，要把航拍位置、近景和回访单对上。解释滑翔机为什么能前进，就沿航迹看浮力和机翼怎样起作用。[阅读三套案例的逐页设计说明](references/image-examples.md)。

## 网站怎么用

| 选一份材料 | 比较讲法 |
| --- | --- |
| [![选择作品与内页](examples/works.jpg)](https://213189274.github.io/ppt-dawang/#story) | [![识别工艺提案并试排](examples/studio.jpg)](https://213189274.github.io/ppt-dawang/#studio) |
| 点「试用这份材料」，直接载入当前作品。也可以导入自己的文档或旧 PPT。 | 识别材料后可以改类型。点开不同方向，查看每页标题、正文和构图。案例试用会按三种顺序讲同一套图。 |

**推荐用 Image 逐页设计。** 先校对本次材料，把能讲清楚的标题和正文写好，再逐页匹配参考、设计整页。确认效果后进入「认可稿分层还原」。有真实证据时使用原件。原图、示意图、计划和已实现的结果要分清。

<details>
<summary>查看工作台截图和 15 个入口</summary>

![工作台截图](examples/tools.jpg)

| 手上有什么 | 可以做什么 |
| --- | --- |
| 一份原始材料 | 这一次，讲什么？ · 按选定方向制作完整 PPT |
| 需要先试效果 | 材料或旧稿出效果图 · 按反馈改效果图 · 认可稿分层还原 |
| 一份已有 PPT | 原稿接续精修 · 整套换模板 · 局部重设计 |
| 技术与竞赛素材 | 核心技术与攻关历程 · 竞赛叙事与赛道重排 · 独立素材与分层拆件 |
| 准备提交和答辩 | 逐页讲稿与手卡 · 图片体检与压缩 · 配套材料制作 |
| 一批参考文件 | 我的案例库 |

</details>

## 选哪种方式

- **直接打开网页**，可以快速排版、预览和导出，或复制任务、下载任务包给模型。浏览器不会自动取得桌面应用的登录权限。
- **启动本机工作台**，可接入自己的文件夹、PPT 和 SQLite，按材料、场景和页面用途检索。没有现成库也能使用。网页展示案例编号，出处留在本机资料中。
- **选择本机模型**，可通过已安装并登录的 Codex、Claude Code、Hermes Agent 或 WorkBuddy 的 CodeBuddy CLI 处理任务。DeepSeek 文本接口可生成逐页稿，Image API 用于逐页出图。不同客户端的可用工具由实际环境决定。



在项目根目录安装依赖并启动本机版。

```shell
python -m pip install -r requirements-library.txt
python scripts/workbench.py
```

网页由 docs 目录独立提供。需要系统支持 Tk 确认窗口。提交后会请求确认，使用当前登录及可用工具处理选定的材料，可能计入账户用量。Image 可用性取决于实际客户端。未确认不会向模型提交任务。按 Ctrl+C 停止本机服务。

[竹里有光 · 试挂餐灯](docs/weave3.jpg) 展示了如何用座位、桌面和墙上的投影解释试挂要看什么。三套展示案例采用 Image 整页效果图，下载时保留画面，另在演讲者备注写入对应文案。需要可编辑文件时先确认样稿，再选择分层还原。

示例项目及插图用于演示，不代表真实成果。浏览器依赖 PptxGenJS、JSZip 和 PDF.js，许可证见 docs/vendor。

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

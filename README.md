# PPT大王

**[浏览实作案例集](https://213189274.github.io/ppt-dawang/#collection)** · 比赛、科研、设计各含两张示例页与一张手卡，可放大、带入对话或导出图片版 PPTX。仅发布已审阅的公开示例，个人任务与本机案例不自动上传。通过审核的新增案例按相同格式追加到 docs/collection.js，保留原有记录及素材。

**2.3.0** · [独立部署在线服务](cloud/README.md) · [本机工作台](#local-workbench) · [多密钥与模型选择](#api)

## [▶ 进入 PPT 大王官网，立即开始创作 ↗](https://213189274.github.io/ppt-dawang/)

[模型设置](https://213189274.github.io/ppt-dawang/#settings) · [在线试用](https://213189274.github.io/ppt-dawang/#studio) · [下载完整 Skill](https://github.com/213189274/ppt-dawang/archive/refs/heads/main.zip) · [接入本地案例库](references/connect-sources.md)

[手机版与折叠屏](#手机与折叠屏预览) · [API 接入](#api) · **[本机部署与自动匹配](#local-workbench)** · [功能与案例对照](references/function-map.md) · [运行与检查命令](references/commands.md)

**首稿就按同套页面做足内容和配图。** 改稿默认读原件、比较相邻页和同类页。已生成的图默认不选，可整组弃用后从原稿重做。上传文件先到本机，确认制作时交给对应模型处理。能读取 PDF、PPTX、DOCX、XLSX、图片与常用文本，超长材料会标明节选范围。需要照片优先用实拍，写实示意不充当项目证据。

**成品必须逐页对照同类案例。未达标先返工，未通过不交付。** 先按用户材料独立设计，再检查事实、证据、版式、可读性和可编辑性。效果图只作为过程稿。[查看交付标准](references/delivery-review.md)

有一份项目材料，先看它适合怎样讲。手上已经有 PPT，可以指定保留哪些页、哪些图，只改需要改的地方。

[![PPT大王首页 · 竹里有光](examples/home.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/home.jpg)

### 先选用途，再看案例和制作要求

在创作对话旁切换 **竞赛答辩、科研学术、设计展示**。也可以直接说“按科研汇报做”。未指定用途时，工作台会尝试从材料推断。用途会影响检索和制作指令。查看[三类用途下的 15 个功能和验收方法](references/three-directions.md)。

| 用途 | 提供什么 | 重点检查 |
| --- | --- | --- |
| 竞赛答辩 | 赛名、赛道、评分表、团队做过的事 | 每个判断能否对应团队行动和证据 |
| 科研学术 | 研究问题、计划或已完成工作、数据和图表 | 计划与实测分开，保留样本、单位和局限 |
| 设计展示 | 原作、材质细节、使用场景 | 构图、工艺和动作是否讲清设计取舍 |

**本机工作台** 默认由已登录的 Codex 调用 GPT Image。拖入材料后先核对整段提示词和参考，移除的图不会作为本次参考发送。点确认制作后逐页看图，选中后导出图片版 PPTX 或 PDF，需要编辑时再做分层复核。检索案例、讨论、压缩和已确认稿的还原不会重复调用生图。

**公开网页** 支持向所选客户端转交要求。部署在线服务并登录后，可为对话和图片分别选择自己的 API 密钥。图片接口包括 OpenAI Image 与火山方舟 Seedream。透明素材应选支持透明背景的接口。静态站不代管账户或 API 密钥。

**本机案例库** 按用途、材料、赛事或项目、场景逐层筛选。证据不足的项目标为待核实。每次启动重建本机 SQLite 索引，记录剔除项。重新导入时跳过本机已登记的排除哈希。不要把个人案例、对话、训练权重和配置提交到仓库。

工作台开启时启动离线分析，此后每 24 小时复查。材料充足时每天准备三套案例供练习。可选安装 NumPy，用已审阅的页型笔记训练构图建议模型，按整套案例分离训练集和测试集。未通过审阅的预览只做图像统计，不计为正例。此过程不调用付费模型，不能代替成品审阅。

主对话与各功能页可边说边看转录，再自己发送。Windows 离线听写跟随系统默认输入，网页听写需要浏览器支持并授权麦克风。

### 先看提示词，再决定是否制作

官网和本机版共用主对话和 13 个独立制作功能，另有案例库。把文件拖进输入框，先看整段推荐提示词。可以采用后修改，也可以自己写。点 **确认制作** 才会向模型提交。输入 @ 可以调用其他功能。每个功能可开多条对话，在本页切换时保留材料、草稿和结果，本机工作台最多同时处理 3 项任务。

[![本机对话创作](examples/conversation.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/conversation.jpg)

**任务和对话** 提交后点顶部「任务」看进度。完成或出错会弹出入口，直接回到对应对话。窄屏同样可用。点标签旁的 × 可删除对话，原文件和已下载的文件保留。运行期间禁止删除。切换页面保留对话，本机已提交的内容和结果会保存到本机历史。

**讲稿、手卡和配套材料** 手卡、任务书、策划书、宣传册支持正文预览、Word 和 PDF 导出。手卡 PDF 为 A4 双卡，带裁切线。制作时同时请求图稿，未收到图片会提示补做。文稿 PDF 采用打印图像，需要改字时用 Word。

**出图后**，点击缩略图查看大图，勾选保留的页面。在同一对话里说清要改哪页、保留什么。可直接导出图片版 PPTX 和 PDF。确认后才交给所选模型分层还原。可编辑版须有实际文件、逐页渲染和对照记录，检查通过后才显示下载按钮。若失败，保留已生成的图并提示原因。

**图片分层还原** 选定设计图后，支持读图的模型提供文字、照片、形状和表格的位置。本机用 python-pptx 制作复核稿，用 LibreOffice 渲染，逐页勾选核对后才可导出。复核稿仍需检查字体、图片切边、重影和数据。原 PPTX 接续精修仍走原件流程。若只收到文字，可沿用效果图在原对话重试分层。图片体检与压缩由本机脚本处理，支持连续添加多份 PPTX，逐份输出副本和检查报告。默认每份目标为 50 MB，单份损坏不会中止其他文件的检查。

**官网**可直接试用公开材料、选择功能和整理任务。当前 GitHub Pages 尚未接入服务器，选择客户端后可复制任务并打开对应网站。登录、跨设备历史和在线 API 制作需要先[部署服务](cloud/README.md)。

[![制作页](examples/task.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/task.jpg)

<details>
<summary>查看在线版的多软件偏好设置</summary>

[![在线版模型设置](examples/preferences.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/preferences.jpg)

</details>

## 手机与折叠屏预览

以下为浏览器按屏幕比例模拟的页面，未做真机测试。点击图片可查看高清原图。展开屏幕后可在同一对话中查看参考、修改要求和选用设计图。

### 手机端 · 首页、制作和模型设置

[![手机首页](examples/mobile-home.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/mobile-home.jpg)

<details>
<summary>手机制作页 · 点击展开</summary>

[![手机制作页](examples/mobile-task.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/mobile-task.jpg)

</details>

<details>
<summary>手机设置页 · 点击展开</summary>

[![手机设置页](examples/mobile-settings.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/mobile-settings.jpg)

</details>

### [华为 Mate X6](https://consumer.huawei.com/cn/phones/mate-x6/specs/) · 二折叠

[![展开使用](examples/x6-inside.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/x6-inside.jpg)

<details>
<summary>折叠外屏 · 点击展开</summary>

[![折叠外屏](examples/x6-outside.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/x6-outside.jpg)

</details>

### [华为 Mate XT 非凡大师](https://consumer.huawei.com/cn/phones/mate-xt-ultimate-design/specs/) · 三折叠

[![三屏展开](examples/xt-triple.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/xt-triple.jpg)

<details>
<summary>双屏状态 · 点击展开</summary>

[![双屏状态](examples/xt-double.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/xt-double.jpg)

</details>

<details>
<summary>单屏状态 · 点击展开</summary>

[![单屏状态](examples/xt-single.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/xt-single.jpg)

</details>

## 三套作品，从封面看到最后一页

首页点「全屏放映」可从封面开始播放，手机上点翻页箭头旁的四角图标。也可以打开作品，选中内页再放映。用左右方向键、滑动或屏幕下方的箭头翻页。点「退出放映」返回作品页。浏览器不支持系统全屏时，放映会铺满网页。

[在线翻页](https://213189274.github.io/ppt-dawang/#story) · [逐页设计说明](references/image-examples.md) · 点击图片查看原图。每套五页，打开封面下方的「查看四张内页」即可逐张阅读。

### 01 竹里有光 · 工艺设计

[竹编灯具设计提案 · 下载 PPTX](https://github.com/213189274/ppt-dawang/raw/refs/heads/main/examples/weave.pptx)

[![竹里有光](docs/weave.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/weave.jpg)

<details>
<summary>查看四张内页 · 竹里有光</summary>

**02 · 竹篾编得疏密不同，光就不一样**

[![竹篾编得疏密不同，光就不一样](docs/weave1.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/weave1.jpg)

**03 · 收口时，怎么让灯罩不变形？**

[![收口时，怎么让灯罩不变形？](docs/weave2.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/weave2.jpg)

**04 · 试挂餐灯时，坐下看看会不会挡住对面的人**

[![试挂餐灯时，坐下看看会不会挡住对面的人](docs/weave3.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/weave3.jpg)

**05 · 同样的灯泡，换三种灯罩试试**

[![同样的灯泡，换三种灯罩试试](docs/weave4.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/weave4.jpg)

</details>

### 02 稻田巡诊 · 农业项目

[从空中巡田到地面复核 · 下载 PPTX](https://github.com/213189274/ppt-dawang/raw/refs/heads/main/examples/field.pptx)

[![稻田巡诊](docs/field.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/field.jpg)

<details>
<summary>查看四张内页 · 稻田巡诊</summary>

**02 · 水稻叶色变浅，先查哪儿？**

[![水稻叶色变浅，先查哪儿？](docs/field1.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/field1.jpg)

**03 · 无人机找位置，农技员查原因**

[![无人机找位置，农技员查原因](docs/field2.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/field2.jpg)

**04 · 同一块田，三份记录怎么对得上？**

[![同一块田，三份记录怎么对得上？](docs/field3.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/field3.jpg)

**05 · 再去巡田，先看上次没解决的问题**

[![再去巡田，先看上次没解决的问题](docs/field4.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/field4.jpg)

</details>

### 03 深蓝滑翔 · 工程技术

[水下滑翔机观测方案 · 下载 PPTX](https://github.com/213189274/ppt-dawang/raw/refs/heads/main/examples/ocean.pptx)

[![深蓝滑翔](docs/ocean.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/ocean.jpg)

<details>
<summary>查看四张内页 · 深蓝滑翔</summary>

**02 · 海面温度相近，水下也一样吗？**

[![海面温度相近，水下也一样吗？](docs/ocean1.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/ocean1.jpg)

**03 · 滑翔机怎样一边下潜，一边前进？**

[![滑翔机怎样一边下潜，一边前进？](docs/ocean2.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/ocean2.jpg)

**04 · 怎么把每次测温和水深对上？**

[![怎么把每次测温和水深对上？](docs/ocean3.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/ocean3.jpg)

**05 · 海试结束，怎样复查这批数据？**

[![海试结束，怎样复查这批数据？](docs/ocean4.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/docs/ocean4.jpg)

</details>

以上均为 Image 逐页设计的图片版 PPTX，正文保存在演讲者备注中。人物、设备、记录和读数均为演示素材。文字或图表需要单独编辑时，可按认可的效果稿分层重建。

[查看 15 项功能的制作规则和对应内页](references/function-map.md)

## 网站怎么用

### 选一份材料

[打开案例展示](https://213189274.github.io/ppt-dawang/#story)，点「试用这份材料」，或导入自己的文档和旧 PPT。

[![从封面到试挂内页](examples/works.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/works.jpg)

### 从哪一步开始

在「试用这份材料」里选择主对话或具体功能。想改版式就选「局部重设计」，想准备上台就选「逐页讲稿与手卡」。系统会新开对话，按需要带入公开案例的文本、图片或 PPTX。检查附件，写好要求，再确认制作。

[![选择制作入口](examples/studio.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/studio.jpg)

<details>
<summary>查看工作台功能列表</summary>

[![工作台功能列表](examples/tools.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/tools.jpg)

| 手上有什么 | 可以做什么 |
| --- | --- |
| 一份原始材料 | 这一次，讲什么？ · 按选定方向制作完整 PPT |
| 需要先试效果 | 材料或旧稿出效果图 · 按反馈改效果图 · 认可稿分层还原 |
| 一份已有 PPT | 原稿接续精修 · 整套换模板 · 局部重设计 |
| 技术与竞赛素材 | 核心技术与攻关历程 · 竞赛叙事与赛道重排 · 独立素材与分层拆件 |
| 准备提交和答辩 | 逐页讲稿与手卡 · 图片体检与压缩 · 配套材料制作 |
| 一批参考文件 | 我的案例库 |

</details>

<a id="local-workbench"></a>

## 本机工作台 · 2.3.0

| 入口 | 怎么使用 | 材料与结果 |
| --- | --- | --- |
| 本机工作台 | 视觉设计使用本机 Codex 登录的 GPT Image，其他任务按功能选择 | 可读取自己的案例库，提交后由所选工具处理本轮材料 |
| GitHub Pages | 在对话里准备任务，复制到所选客户端 | 另附原件，结果在目标客户端查看 |
| [独立在线服务](cloud/README.md) | 关联服务器后，用户登录并选用个人 API 密钥 | 服务端按账号保存已提交对话、附件和输出，可恢复或删除 |

### 2.3 版的对话工作台

- 主对话和制作功能共用输入框。点麦克风说普通话，再校对和发送。浏览器可能使用联网语音服务。若无法启用麦克风，Windows 可按 Win + H，手机可用键盘听写。
- 「本机历史」在主对话列出全部记录，功能页按真实入口和明确调用的功能筛选，无记录就隐藏。同一对话的多轮修改只计一次。支持搜主题、要求和文件名。
- 在已连接桌面项目的本机 GPT 任务中，出现「发送补充」后可追加文字和新附件。接收状态来自当前任务回执。其他客户端、API 和静态官网没有这条实时通道。
- 工作台先从 PPTX 读取原稿图，保留页码和图名，最多直接附上 12 张图片索引。优先核对原件。视觉任务先逐页生成完整设计图。勾选认可页之后再按图还原图层。需要 Pillow、python-pptx、pypdfium2 和 LibreOffice。原件中没有对应照片时不补造实拍。
- 失败时保留已完成的页和输入，在当前对话看原稿图并继续。生成、核对与用户验收分别记录。修改偏好和失败检查按固定规则在本地归纳。不会改动 GPT 模型。

**各功能调用的方法** 见[功能对照表](references/function-routes.md)。本机可运行 python scripts/practice.py，从本机索引和上传稿中准备三套案例供逐页复盘。需要已有案例和单独安排的审阅任务，不会自动训练模型。

**Windows 离线听写可选。** 从 Vosk 的 Windows x64 Python 包 0.3.45 中提取 vosk 目录内的 DLL，放到用户目录下的 .ppt-dawang/voice/vosk。将 [中文小模型](https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip) 解压到 .ppt-dawang/voice 下，保留 vosk-model-small-cn-0.22 目录。刷新本机页，点语音输入并允许麦克风，点停止后转写。此模式录音只送到本机端口，不写入历史。未安装时使用浏览器的语音服务。

**桌面项目同步可选。** 先在 Codex 中添加已有的本机项目，在启动前将环境变量 `PPT_DAWANG_PROJECT` 设为该项目的绝对路径。使用默认本机数据目录和支持项目会话的 Codex CLI。安装版也可识别用户文档下的 ChatGPT/PPT大王项目。工作台在任务期间保存过程，完成后尝试在 Windows 上打开项目会话。若桌面正占用已完成的会话，续做可能创建保留上下文的分支。侧栏刷新时间由客户端决定。

**本机数据。** 已提交任务、附件和结果存放在用户目录的 `.ppt-dawang` 下。草稿使用浏览器 IndexedDB。启用项目同步后，对话索引和 Markdown 记录另存到所选项目，本机经验写入 `references/local-lessons.md`。请使用私人项目，不要将这些文件提交到公共仓库。移除历史记录会清理工作台条目和对应对话文档，任务文件和桌面应用的会话独立保留。模型仅在确认后收到本次材料，原稿图片预览属于本次材料。

### 在自己的电脑上运行

1. [下载完整项目](https://github.com/213189274/ppt-dawang/archive/refs/heads/main.zip)，解压后进入能看到 `SKILL.md` 的目录。推荐使用 Python 3.11 或更高版本。
2. 需要 GPT 直接制作时，先安装并登录 [Codex CLI](https://developers.openai.com/codex/cli/)。在终端用 `codex login status` 检查登录状态。只打开 ChatGPT 桌面应用不能保证命令行也已经登录。
3. 如需将图片分层还原，请安装 LibreOffice，并确保能找到 soffice。Windows 支持默认安装目录。在项目目录运行以下命令。Windows 上也可在安装依赖后双击 `start-workbench.cmd`。

```shell
python -m pip install -r requirements-library.txt
python scripts/workbench.py
```

浏览器会打开本机地址，默认地址为 [127.0.0.1:5760](http://127.0.0.1:5760/#studio)。重复打开优先使用已启动的本机服务。其他程序占用端口时会提示。保持终端运行，结束时按 Ctrl+C。直接打开网站或双击 HTML 不会启动本机服务。

### 从第一份材料开始

1. 在「模型设置」选择客户端或配置 API。在主对话或独立功能中拖入文件。上传只解析和匹配，先看整段建议，决定采用、改写或自己写。
2. 本机视觉制作固定使用 GPT Image。检查匹配结果，移除不需要的案例。点击制作会一并发送保留的参考图。公开版可自行选择图片模型和是否附参考图。
3. 点「确认制作」。任务完成后回到原对话看结果，改稿直接说页码和意见。选中图稿可导出图片版 PPTX、PDF，另行确认后做可编辑版。交付前逐页核对。
4. 客户端有 14 个入口。工作台可检查 Codex、Claude Code、DeepSeek Harness、Kimi Code、CodeBuddy 命令行程序。安装后还需配置登录和工具权限。Codex 的思考和速度档位以本机目录为准。没有对应命令行时，使用复制任务入口。DeepSeek 网页、豆包、通义千问、腾讯元宝、Gemini、智谱清言、文心一言、讯飞星火和 Copilot 使用网页转交。

<a id="api"></a>

### API 接入与密钥管理

打开「模型设置」中的「API 接入」，先选服务接口，核对接收地址，再选或填写模型 ID。为密钥起名，例如「个人」和「项目组」。同一模型可以添加多把密钥。设置默认对话和图片配置后，每轮仍能单独切换。连接测试和正式制作均可能产生费用，由密钥所属账户承担。

- 17 个接口选项涵盖 OpenAI Responses、Chat Completions、Image，Claude Messages、Gemini、DeepSeek、Kimi、小米 MiMo、中国电信星辰 TeleChat3 和 TokenHub、阿里云百炼、火山方舟、腾讯混元、百度千帆、智谱 GLM、科大讯飞星火、硅基流动。模型示例供选择，实际 ID、地区、接入点和能力以账户为准。
- API 出图要另外配置图片接口。分层还原需要能读图的模型。只返回文字时不能当成图稿或可编辑成品。
- 本机密钥只保存在服务进程内存中，重启后重新添加。部署在线服务后，密钥加密保存在服务器，用户可移除。切勿把密钥写到对话、截图、项目源码或仓库。

[![API 配置与模型选择](examples/api.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/api.jpg)

### 接入自己的参考库

以下命令把资料加入本机索引。请把路径改成自己的文件夹。已有索引更新后重启工作台即可载入。

```shell
python scripts/connect_cases.py add my-slides "D:/我的案例"
python scripts/connect_cases.py refresh my-slides
```

没有个人资料库也可以试用。见 [文件夹和 SQLite 接入方法](references/connect-sources.md) 及 [15 项功能对应的方法、内页和验收问题](references/function-map.md)。

### 作为 Skill 使用

在支持自定义 Skill 的客户端中加载包含 `SKILL.md` 的目录。可以这样提要求。

> 用 $ppt-dawang 把这份技术报告做成答辩 PPT。先按评委的问题列出证据，重点设计原理和验证两页。保留原始实验图，缺数据的地方标出来。

> 用 $ppt-dawang 只修改第 4 页的工艺图。保留字体、原图、页序和已确认的文字。交付可编辑稿和这页的修改前后对照。

### 如何检查成品

- 修改旧稿时沿用已确认的字体、母版和素材。新项目根据材料、读者和展示场合选版式。页数、配色和文件大小按本次要求确定。
- 核对事实、文案和画面。每页标题说明具体判断，图和证据对应得上。示意图不能当作实测、实物或获奖证明。
- 根据用途交付可编辑稿、图片版、逐页讲稿或配套材料。需要多种版本时核对页序、数据和图注。脚本能帮助发现结构问题，仍需实际打开并检查画面。

[工作分工](references/agent-roles.md) · [脚本和检查命令](references/commands.md) · [图证规则](references/design-and-evidence.md) · [返工经验](references/case-practice.md) · [项目模板](templates/)

浏览器依赖 PptxGenJS、JSZip 和 PDF.js，许可证见 [docs/vendor](docs/vendor/)。



## 开源许可证

本仓库按 [MIT 许可证](LICENSE) 开源。

# PPT大王

## [▶ 进入 PPT 大王官网，立即开始创作 ↗](https://213189274.github.io/ppt-dawang/)

[模型设置](https://213189274.github.io/ppt-dawang/#settings) · [在线试用](https://213189274.github.io/ppt-dawang/#studio) · [下载完整 Skill](https://github.com/213189274/ppt-dawang/archive/refs/heads/main.zip) · [接入本地案例库](references/connect-sources.md)

[手机版与折叠屏](#手机与折叠屏预览) · [API 接入](#api) · **[本机部署与自动匹配](#local-workbench)** · [功能与案例对照](references/function-map.md) · [运行与检查命令](references/commands.md)

**成品必须逐页对照同类案例。未达标先返工，未通过不交付。** 先按用户材料独立设计，再检查事实、证据、版式、可读性和可编辑性。试排和效果图只作为过程稿。[查看交付标准](references/delivery-review.md)

有一份项目材料，先看它适合怎样讲。手上已经有 PPT，可以指定保留哪些页、哪些图，只改需要改的地方。

[![PPT大王首页 · 竹里有光](examples/home.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/home.jpg)

### 先看提示词，再决定是否制作

本机版提供主对话和 13 个独立制作功能，另有案例库。把文件拖进输入框，先看整段推荐提示词。可以采用后修改，也可以自己写。点 **确认制作** 才会向模型提交。输入 @ 可以调用其他功能。每个功能可开多条对话，在本页切换时保留材料、草稿和结果，最多同时处理 3 项任务。

[![本机对话创作](examples/conversation.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/conversation.jpg)

**任务和对话** 提交后点顶部「任务」看进度。完成或出错会弹出入口，直接回到对应对话。窄屏同样可用。点标签旁的 × 可删除对话，原文件和已下载的文件保留。运行期间禁止删除。切换页面保留对话，关闭页面或重启服务前请导出结果。

**讲稿、手卡和配套材料** 手卡、任务书、策划书、宣传册支持正文预览、Word 和 PDF 导出。手卡 PDF 为 A4 双卡，带裁切线。勾选 Image 后同时请求图稿，未收到图片会提示补做。文稿 PDF 采用打印图像，需要改字时用 Word。

**出图后**，点击缩略图查看大图，勾选保留的页面。在同一对话里说清要改哪页、保留什么。可直接导出图片版 PPTX 和 PDF。确认后才交给 GPT 分层还原。可编辑版须有实际文件、逐页渲染和对照记录，检查通过后才显示下载按钮。若失败，保留已生成的图并提示原因。

**图片分层还原** 选定设计图后，GPT 提供文字、照片、形状和表格的位置。本机用 python-pptx 制作复核稿，用 LibreOffice 渲染，逐页勾选核对后才可导出。复核稿仍需检查字体、图片切边、重影和数据。原 PPTX 接续精修仍走原件流程。若只收到标题和正文，只能取出文字初稿。图片体检与压缩由本机脚本处理，单次检查一个 PPTX，默认上限 50 MB。

**在线版**可整理多轮要求、选择软件和模型、复制任务或下载任务包。浏览器不会直接调用本机 Codex。下图是公开示例，使用本机工作台请参照[部署步骤](#local-workbench)。

[![制作页](examples/task.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/task.jpg)

<details>
<summary>查看在线版的多软件偏好设置</summary>

[![在线版模型设置](examples/preferences.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/preferences.jpg)

</details>

## 手机与折叠屏预览

以下为浏览器按屏幕比例模拟的页面，未做真机测试。点击图片可查看高清原图。展开屏幕后，左边继续填写，右边可对照参考内页，原有文字保留。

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

### 比较三种讲法

[进入快速创作](https://213189274.github.io/ppt-dawang/#studio)，核对材料类型，选择汇报方向，逐页查看标题、正文和构图。

[![工艺设计提案识别与页面编辑](examples/studio.jpg)](https://raw.githubusercontent.com/213189274/ppt-dawang/main/examples/studio.jpg)

**推荐用 Image 逐页设计。** 先校对本次材料，把能讲清楚的标题和正文写好，再逐页匹配参考、设计整页。确认效果后进入「认可稿分层还原」。有真实证据时使用原件。原图、示意图、计划和已实现的结果要分清。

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

## 本机工作台 · 1.7.0

**本次重点是本机创作。** 下载项目后，你也可以把自己的 PPT、图片、Word、PDF 或 SQLite 资料接入同一套工作台。公开仓库附带三套演示作品和通用方法，作者的私人案例库与账户配置只留在作者电脑上。

| 要做的事 | 本机工作台 | GitHub 在线版 |
| --- | --- | --- |
| 处理材料 | 将文件拖入对话，查看整段提示词并自行决定是否采用 | 同样支持两处拖入，也能直接粘贴正文 |
| 设置模型 | 在顶部「模型设置」选一次，后续 GPT 任务共用 | 分别记住 ChatGPT、Claude、DeepSeek、Hermes Agent 和 WorkBuddy 的偏好 |
| 生成和交付 | 由已登录的 Codex 处理，任务页显示进度与输出文件 | 浏览器可快速试排和导出。深度制作需复制任务或下载任务包交给对应工具 |
| 使用案例 | 启动时读取个人索引，选中内页后可取消，也能勾选本次不参考案例 | 主动连接本地索引或文件夹，浏览器按授权读取 |

### 在自己的电脑上运行

1. [下载完整项目](https://github.com/213189274/ppt-dawang/archive/refs/heads/main.zip)，解压后进入能看到 `SKILL.md` 的目录。推荐使用 Python 3.11 或更高版本。
2. 需要 GPT 直接制作时，先安装并登录 [Codex CLI](https://developers.openai.com/codex/cli/)。在终端用 `codex login status` 检查登录状态。只打开 ChatGPT 桌面应用不能保证命令行也已经登录。
3. 如需将图片分层还原，请安装 LibreOffice，并确保能找到 soffice。Windows 支持默认安装目录。在项目目录运行以下命令。Windows 上也可在安装依赖后双击 `start-workbench.cmd`。

```shell
python -m pip install -r requirements-library.txt
python scripts/workbench.py
```

浏览器会打开本机地址，默认端口为 5745。端口被占用时，以终端实际打印的地址为准。保持终端运行，结束时按 Ctrl+C。直接打开网站或双击 HTML 不会启动本机服务。

### 从第一份材料开始

1. 打开「模型设置」。本机版根据 Codex 模型目录显示对话模型、思考程度和可选速度。只有支持的模型才显示持续思考或快速档，速度标注来自客户端目录，实际耗时会变化。快速档可能增加用量。浏览器会记住当前站点的选择。
2. 在「这一次，讲什么？」拖入文件，或直接选一个功能。混合材料可以分批添加、单独移除。原件和提取出的文字分开管理，移除文件后请同时检查正文。导入逐页稿时单独拖入 JSON。
3. 点参考图看大图。案例库可切换缩略图、大图和列表，按左右键翻页。「取消选择」恢复自动匹配，「本次不参考案例」只处理手上的材料。纯文字索引只能显示结构，图片预览需要可以读取的原图。
4. 核对提示词、附件和参考页。自动匹配也可手动切换成 Image 或排版设计，均可独立制作或使用案例库。仅供本机使用的资料请勿授权外发。打开「提供匹配的案例原图」后，点确认制作时才会把选中的原图随任务发送。GPT 需要可用的客户端能力和账号额度。
5. 对话的文件和编辑状态保留在当前页面，刷新前请先导出。模型文件保存在用户目录的 .ppt-dawang/jobs。当前预览可以继续修改，分层还原时核对原生文字、可替换图片和图表数字。图片版 PDF 不含可编辑文字层。
6. 我的案例库默认浏览全部，可收起。用一句话描述需求后按回车或点查找，再按材料和场景筛选。检索使用本地关键词、同义词和标签。上传创作材料不会替换这里的结果。

<a id="api"></a>

### API 接入与密钥管理

在本机「模型设置」顶部点「API 接入」，选择接口，填写服务商提供的准确模型 ID 和对应密钥。可以给不同模型配置不同的密钥。每组「接口与模型」保留一个密钥，再次添加会替换原配置。密钥只放在本机进程内存，移除或重启后需重新配置。不要把密钥写进材料、网页源码、截图、任务包或仓库。

- **文字模型**可选 OpenAI Responses、Chat Completions、DeepSeek 和 Claude Messages。在快速创作中点「用 API 写逐页稿」，只提交正文、主题和设计建议。返回合规 JSON 后可导入制作页。
- **图片模型**使用图像生成接口。先预览并选中一页，再点「用 API 生成当前页」。请求包含本页文案和构图要求。接口需支持宽屏图、高清参数和 base64 图片响应。
- **自有兼容服务**可在启动前设置完整 HTTPS 地址，使用环境变量 <code>PPT_DAWANG_CHAT_URL</code>、<code>PPT_DAWANG_RESPONSES_URL</code> 或 <code>PPT_DAWANG_IMAGE_URL</code>。适用于提供对应协议的服务，客户端名称不等于模型接口。核对收件地址后再输入密钥。
- **公开站点**只提供接入说明，不收集密钥。API 和 Codex 登录各自使用自己的额度。添加密钥不发起收费请求，实际使用受服务商权限、模型和参数支持情况限制。思考与速度控件仅对本机 Codex 生效，API 使用所选模型的服务端设置。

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

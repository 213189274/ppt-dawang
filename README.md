# PPT 大王

**33 套 PPT，105 页设计案例。** 直接把文档或旧 PPT 拖进对话，说要改哪一页、保留哪些内容。需要改稿时，原件、要求和历史都在同一个工作台里。

[打开官网](https://213189274.github.io/ppt-dawang/) · [我的案例库 · 下载 30 套 PPTX](https://213189274.github.io/ppt-dawang/#library) · [浏览全部 33 套](https://213189274.github.io/ppt-dawang/#collection) · [进入创作对话](https://213189274.github.io/ppt-dawang/#studio) · [下载完整 Skill](https://github.com/213189274/ppt-dawang/archive/refs/heads/main.zip)

竞赛答辩、科研学术、设计展示各 11 套。新增的 30 套都可以在「我的案例库」直接下载图片版 PPTX，每套含封面、方案、详解和演讲者备注。另有《竹里有光》《稻田巡诊》《深蓝滑翔》共 15 页，可逐页放映。

[![竹里有光 · 点击浏览完整演示](docs/weave.jpg)](https://213189274.github.io/ppt-dawang/#story)

### 在主对话里接着改

拖入原稿或粘贴截图。先问“第 3 页哪里看不懂？先分析，别出图”，收到建议后再说“照刚才的建议改第 3 页”。只勾想继续改的图。整组不满意时，选“全部弃用，按原稿重做”。需要分层还原时，先选定页面，再确认还原。

电脑上按 Enter 发送，Shift + Enter 换行。手机上点发送。本机版能在制作中接收补充要求。公开网页没有接入在线服务时，可以复制任务到所选客户端，附件需在客户端提供。

### 首轮作废，回到原稿重新设计

新做 PPT、换模板或重做一页时，第一轮就用正式图文出图。逐页对照原件和同类好页，找出最难看懂的地方，再弃用整轮试稿。第二轮重新安排主图、证据和阅读顺序，逐页出图、复核。试稿不交付、不入库，也不能用来补缺页或转可编辑版。[查看制作原则](references/principles.md) · [查看具体案例和退回标准](references/output-standard.md)

只改一页就保留其他页。只改字、换指定照片或按认可稿分层还原，不重做设计。新设计每页默认至少出图两次，请留意耗时和模型费用。

[官网创作对话](https://213189274.github.io/ppt-dawang/#studio)会把这套要求写入复制给客户端的任务，实际执行取决于客户端。使用新版本机 Codex 工作台或自行部署的新版在线服务时，工作台会分两轮调用图片模型。

### 默认自动审稿

「说人话」和「去 AI 味 v2」一起检查中英文。写稿时先理顺表达，再检查重复、套话和生硬的句式。出图前检查图中文字，交付前核对事实、数字和限定条件。直接交付改好的稿子，无需点按钮或确认修改。要求照录、只标问题或锁定的部分会保留。

[创作对话](https://213189274.github.io/ppt-dawang/#studio)会自动把[两项审稿要求](references/plain-copy.md)交给制作模型。「文字审稿」供单独查稿或下载检测记录。GitHub Pages 不能直接运行本机脚本。要调用完整技能，请将 shuorenhua 和 lieflat-less-ai-tone 与 ppt-dawang 并列安装在 ~/.codex/skills 下。中文长稿可用脚本检测、提取候选和复测。短文、英文或无法调用脚本时，由模型按同样的规则逐句审读。

[去 AI 味 v2](https://lieflat.work/skills/less-ai-tone/#pricing) 由 shiujan 发布，采用 CC BY-NC 4.0 许可，需另行安装。商业写作、客户交付或产品集成请先核对作者的授权要求。仓库不包含这两项外部技能的源码。

### 选一个适合你的入口

| 入口 | 可以直接做什么 |
| --- | --- |
| [官网](https://213189274.github.io/ppt-dawang/) | 全屏看作品、翻页、导出示例、带着指定页开始创作。静态站可以准备任务，再转交自己的客户端。 |
| [本机工作台](#local-workbench) | 使用本机登录的 Codex 和 GPT Image 逐页设计，读取个人案例库，保存原件和历史，继续改稿或导出。 |
| [独立在线服务](cloud/README.md) | 自行部署并接通前端后，用户登录、配置个人 API 密钥，保存或删除任务。图片可选 OpenAI Image 或火山方舟 Seedream。 |

当前 GitHub Pages 没有绑定公共模型服务器。需要在对话中直接收到成品，请使用本机工作台或连接自己部署的服务。

### 按用途选择制作方式

| 用途 | 建议拖入 | 成品要回答的问题 |
| --- | --- | --- |
| 竞赛答辩 | 赛事通知、评分表、本人实践与证明 | 评委关注什么？哪些行动由本人完成？有什么证据能验证？ |
| 科研学术 | 研究计划、数据、原始图表与方法 | 如何分组、在哪里测、怎样判断？哪些仍是计划？ |
| 设计展示 | 原作、细节照片和使用场景 | 结构和材质怎样影响实际使用？改动前后有什么差异？ |

点选用途，或在对话里说明。没有指定时，工作台尝试根据材料推荐。用途会改变案例检索、制作指令和验收问题。[查看三类用途下的逐项方法](references/three-directions.md)

### 从原稿到交付

1. **拖入材料。** 支持 PPTX、PDF、DOCX、XLSX、常用图片与文本。大文件先读取索引和关键页，预览张数不代表原稿页数。可在同一个输入框使用语音听写。
2. **确认要求。** 提示词按整段提供，可直接采用、改写或自己写。逐张移除不想用的案例。点击「确认制作」才提交给模型。
3. **跟进任务。** 在顶部「任务」查看各对话进度。支持实时补充的本机任务可以添加文件和修改意见，先收到的阶段图可以直接放大。
4. **保留或重做。** 效果图默认不勾选。点「全部弃用，按原稿重做」后，原始附件和你的要求保留，旧图和案例不再用作本轮参考。检查要求后再提交。
5. **导出。** 选中的页面可导出图片版 PPTX、PDF。要改字、移动对象，再确认分层还原并检查渲染图。讲稿、手卡、任务书、策划书和宣传册可导出 Word 或 PDF。

**[成品出品标准](references/output-standard.md)** 先找同套同类好页，再逐页比对信息密度、主图、细节、证据和投影可读性。照片优先取自原件。公开实拍须可追溯，不能代替本人或项目证明。生成示意与现场实拍明确分开，未核实的页面保留为待核稿。

### 按任务找功能

所有制作功能都在「创作对话」里。在首页浏览全部功能，或在主对话侧栏、@ 菜单切换。对话内查案例时按目标页、功能和 PPT 类型匹配。本机历史仅在手动筛选时改变范围。切换时沿用该对话的原件、草稿和选中效果图，点「自动识别」恢复按要求判断。不同项目可以新建对话。删除后标签按当前顺序重新编号，任务仍指向原对话。

| 工作步骤 | 功能 | 适用情形 |
| --- | --- | --- |
| 开始设计 | 整套制作、原稿出效果图、核心技术与攻关历程、竞赛叙事 | 从材料整理页序，讲清行动、原理和验证结果 |
| 修改旧稿 | 按反馈改图、接续精修、换模板、局部重设计 | 保留指定页面、原图和母版，针对已选区域修改 |
| 还原与交付 | 分层还原、独立素材与拆件、图片体检与压缩 | 生成可编辑复核稿、提取素材或批量压缩副本 |
| 讲稿与文档 | 逐页讲稿与手卡、配套材料 | 按最终页序写稿，准备打印手卡和配套文件 |
| 查找案例 | 我的案例库 | 一句话检索，按用途、应用分类、细分内容、材料、赛事或项目和场景筛选 |

**在手机上** 点右上角菜单切换作品、功能和对话。首页自动轮播。左右滑动切换作品，点「查看作品」进入逐页浏览。手机浏览器访问的是对应网页服务，本机回环地址只在运行工作台的设备上可用。

[功能与案例对照](references/function-map.md) · [模型和多密钥](#api) · [接入本地案例库](references/connect-sources.md) · [运行命令](references/commands.md)


## 作品目录 · 33 套 105 页

首页从《竹里有光》开始，六段无声动画依次播完再切换。点击横幅查看对应整套 PPT，也可以滑动切换作品。滚动到作品演示区可逐页浏览。启用系统的减少动态效果后，横幅保留静态封面和手动切换。

[打开案例集](https://213189274.github.io/ppt-dawang/#collection) 可筛选竞赛答辩、科研学术和设计展示。每类新增 10 套三页作品。点封面放大翻页，选择「方案」或「详解」后可用这一页开始创作。点「导出图片版 PPTX」可保存当前整套，文字和图形随整页图片导出。案例中的场景和数据均为设计示意。

| 竞赛答辩 | 科研学术 | 设计展示 |
| --- | --- | --- |
| [![乡村文旅活化计划](docs/sample-cover01.jpg)](https://213189274.github.io/ppt-dawang/#collection) | [![低轨卫星](docs/sample-cover02.jpg)](https://213189274.github.io/ppt-dawang/#collection) | [![东方花器](docs/sample-cover03.jpg)](https://213189274.github.io/ppt-dawang/#collection) |

### 新增案例 · 点击作品名下载图片版 PPTX

| 竞赛答辩 | 科研学术 | 设计展示 |
| --- | --- | --- |
| [乡村文旅活化计划](https://213189274.github.io/ppt-dawang/decks/01.pptx) | [低轨卫星地表变化监测研究](https://213189274.github.io/ppt-dawang/decks/02.pptx) | [东方花器](https://213189274.github.io/ppt-dawang/decks/03.pptx) |
| [丘陵梯田生态修复](https://213189274.github.io/ppt-dawang/decks/04.pptx) | [近海生态观测研究](https://213189274.github.io/ppt-dawang/decks/05.pptx) | [城市文化展馆](https://213189274.github.io/ppt-dawang/decks/08.pptx) |
| [乡村振兴的创新与实践](https://213189274.github.io/ppt-dawang/decks/06.pptx) | [多模态机器学习在蛋白质结构预测中的应用](https://213189274.github.io/ppt-dawang/decks/07.pptx) | [沿江书店的光与动线](https://213189274.github.io/ppt-dawang/decks/11.pptx) |
| [校园旧书循环站](https://213189274.github.io/ppt-dawang/decks/09.pptx) | [城市热岛的街区差异](https://213189274.github.io/ppt-dawang/decks/10.pptx) | [纸影灯的折叠实验](https://213189274.github.io/ppt-dawang/decks/13.pptx) |
| [果园分级装箱](https://213189274.github.io/ppt-dawang/decks/12.pptx) | [一场雨怎样穿过校园](https://213189274.github.io/ppt-dawang/decks/15.pptx) | [榫卯边几的收纳结构](https://213189274.github.io/ppt-dawang/decks/16.pptx) |
| [老街无障碍踏勘](https://213189274.github.io/ppt-dawang/decks/14.pptx) | [古建木构病害测绘](https://213189274.github.io/ppt-dawang/decks/17.pptx) | [海岸博物馆导视](https://213189274.github.io/ppt-dawang/decks/18.pptx) |
| [共享单车调度演练](https://213189274.github.io/ppt-dawang/decks/19.pptx) | [河岸鸟类样线调查](https://213189274.github.io/ppt-dawang/decks/20.pptx) | [青瓷茶具的握持尺度](https://213189274.github.io/ppt-dawang/decks/21.pptx) |
| [社区雨伞修补铺](https://213189274.github.io/ppt-dawang/decks/22.pptx) | [夜间灯光与城市边界](https://213189274.github.io/ppt-dawang/decks/23.pptx) | [山野茶礼包装](https://213189274.github.io/ppt-dawang/decks/24.pptx) |
| [冷链交接异常复盘](https://213189274.github.io/ppt-dawang/decks/25.pptx) | [纸张纹理与吸墨差异](https://213189274.github.io/ppt-dawang/decks/26.pptx) | [旧厂房里的阅读空间](https://213189274.github.io/ppt-dawang/decks/27.pptx) |
| [候鸟友好观景点](https://213189274.github.io/ppt-dawang/decks/28.pptx) | [海滩砂粒的分选特征](https://213189274.github.io/ppt-dawang/decks/29.pptx) | [可折叠展台](https://213189274.github.io/ppt-dawang/decks/30.pptx) |

### 经典作品 · 逐页放映

[打开轮播和放映](https://213189274.github.io/ppt-dawang/#story) · [逐页设计说明](references/image-examples.md)

以下作品均附完整演示和内页预览。在手机上可以左右滑动，点四角图标进入全屏。

#### 竹里有光 · 工艺设计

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

#### 稻田巡诊 · 农业项目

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

#### 深蓝滑翔 · 工程技术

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

<a id="local-workbench"></a>

## 本机工作台 · 2.4.1

### 对话和历史

任务面板可查看并行任务进度。本机对话可以删除。任务进行中请先等待该任务结束。

- 主对话和制作功能共用输入框。点麦克风说普通话，再校对和发送。浏览器可能使用联网语音服务。若无法启用麦克风，Windows 可按 Win + H，手机可用键盘听写。
- 「本机历史」在主对话列出全部记录，选定功能后按该功能筛选，无记录就隐藏。同一对话的多轮修改只计一次。支持搜主题、要求和文件名。
- 在已连接桌面项目的本机 GPT 任务中，出现「发送补充」后可追加文字和新附件。接收状态来自当前任务回执。其他客户端、API 和静态官网没有这条实时通道。
- 工作台先从 PPTX 读取原稿图，保留页码和图名，按需附上图片索引和关键原页。优先核对原件。视觉任务先逐页生成完整设计图。勾选认可页之后再按图还原图层。需要 Pillow、python-pptx、pypdfium2 和 LibreOffice。原件中没有对应照片时不补造实拍。
- 失败时保留输入和已确认的版本。第二轮未完成时不提供试稿。生成、核对与用户验收分别记录。修改偏好和失败检查按固定规则在本地归纳。不会改动 GPT 模型。

**各功能调用的方法** 见[功能对照表](references/function-routes.md)。本机可运行 python scripts/practice.py，从本机索引和上传稿中准备三套案例供逐页复盘。工作台启动后每天在有材料时准备三套离线练习。只用已审阅的记录学习构图建议，不会训练 GPT，也不会自动公开作品。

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

1. 在「模型设置」选择客户端或配置 API。在创作对话中拖入文件。上传只解析和匹配，先看整段建议，决定采用、改写或自己写。
2. 本机视觉制作固定使用 GPT Image。检查匹配结果，移除不需要的案例。点击制作会一并发送保留的参考图。可选「自动配公开照片」。确认制作后，浏览器用通用场景词检索 Openverse 和维基共享资源，自动附上符合条件的候选照片及出处。原件优先，公开照片只用于通用场景。检索无结果时，支持联网的模型可继续查找。公开版可自行选择图片模型和是否附参考图。
3. 点「确认制作」。任务完成后回到原对话看结果，改稿直接说页码和意见。选中图稿可导出图片版 PPTX、PDF，另行确认后做可编辑版。交付前逐页核对。
4. 客户端有 14 个入口。工作台可检查 Codex、Claude Code、DeepSeek Harness、Kimi Code、CodeBuddy 命令行程序。安装后还需配置登录和工具权限。Codex 的思考和速度档位以本机目录为准。没有对应命令行时，使用复制任务入口。DeepSeek 网页、豆包、通义千问、腾讯元宝、Gemini、智谱清言、文心一言、讯飞星火和 Copilot 使用网页转交。

<a id="api"></a>

### API 接入与密钥管理

打开「模型设置」中的「API 接入」，先选服务接口，核对接收地址，再选或填写模型 ID。为密钥起名，例如「个人」和「项目组」。同一模型可以添加多把密钥。设置默认对话和图片配置后，每轮仍能单独切换。连接测试和正式制作均可能产生费用，由密钥所属账户承担。

- 18 个接口选项涵盖 OpenAI Responses、Chat Completions、Image，火山方舟 Seedream、Claude Messages、Gemini、DeepSeek、Kimi、小米 MiMo、中国电信星辰 TeleChat3 和 TokenHub、阿里云百炼、火山方舟、腾讯混元、百度千帆、智谱 GLM、科大讯飞星火、硅基流动。模型示例供选择，实际 ID、地区、接入点和能力以账户为准。
- API 出图要另外配置图片接口。分层还原需要能读图的模型。只返回文字时不能当成图稿或可编辑成品。
- 本机密钥只保存在服务进程内存中，重启后重新添加。部署在线服务后，密钥加密保存在服务器，用户可移除。切勿把密钥写到对话、截图、项目源码或仓库。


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

[逐页出品标准](references/output-standard.md) · [分层文件复核](references/delivery-review.md)

- 修改旧稿时沿用已确认的字体、母版和素材。新项目根据材料、读者和展示场合选版式。页数、配色和文件大小按本次要求确定。
- 核对事实、文案和画面。每页标题说明具体判断，图和证据对应得上。示意图不能当作实测、实物或获奖证明。
- 根据用途交付可编辑稿、图片版、逐页讲稿或配套材料。需要多种版本时核对页序、数据和图注。脚本能帮助发现结构问题，仍需实际打开并检查画面。

[工作分工](references/agent-roles.md) · [脚本和检查命令](references/commands.md) · [图证规则](references/design-and-evidence.md) · [返工经验](references/case-practice.md) · [项目模板](templates/)

浏览器依赖 PptxGenJS、JSZip 和 PDF.js，许可证见 [docs/vendor](docs/vendor/)。



## 开源许可证

本仓库按 [MIT 许可证](LICENSE) 开源。

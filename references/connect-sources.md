# 连接本机资料并学习版式

在 Skill 根目录运行。推荐 Python 3.11 或以上，安装 requirements-library.txt。文件夹按修改时间和大小更新，数据库刷新重新读取指定字段。原件保留在原位。索引默认放在用户目录的 .ppt-dawang 下，可用 PPT_DAWANG_HOME 改变位置。索引、导出和任务包含个人资料，放在私有空间。

```shell
python scripts/connect_cases.py add 作品 "D:/我的PPT"
python scripts/connect_cases.py schema "D:/team.db"
python scripts/connect_cases.py add 团队 "D:/team.db" --table slides --fields title body scene layout
python scripts/connect_cases.py list
python scripts/connect_cases.py refresh
python scripts/find_case_pages.py --mode connected --query "调研 验证"
python scripts/connect_cases.py export "我的案例库.json"
python scripts/connect_cases.py detach 团队
```

按选择的表和字段只读访问本地 SQLite。其他数据库请先按授权范围导出 CSV、XLSX 或 JSON。查询例子为 `SELECT title, body, scene, layout FROM slides WHERE scene = ?`，查询条件使用绑定参数。PPTX 按实际页序提取文字、形状和图片分布，不能用它替代渲染。扫描件先做文字识别。detach 从当前索引移除来源，已导出的副本另行管理。

## 训练案例检索

复核过的原图和逐页记录放入 cases 目录。可使用 cases/reviews.tsv，在首行写入制表符分隔的 案例ID、使用场景、页序、页型、页面内容、布局与证据、页图，按原有顺序连续登记，页图为相对路径。相同案例 ID 属于同一套。重建时读取现有库中的审阅索引和上述文件，排除缺少原图的记录，按图像哈希、内容和版式笔记共同去重。

```shell
python scripts/learn_pages.py train
python scripts/learn_pages.py find --scene 科研 --task 技术 --query "流程 验证"
python scripts/learn_pages.py stats
```

本机拟合中文二元词的逆文档频率，统计页型与布局、相邻页出现次数。检索分别加权内容、任务、场景和布局，优先返回不同套的命中。prev 和 next 是笔记相邻记录，拼图或缺页时核对真实页序。它不修改大模型参数。样本少时按制作手册起稿。

## 本机工作台

顶部「模型设置」对所有 GPT 功能生效。点击任务页的制作按钮即执行，会将选中的材料交给模型。关闭参考时不检索案例，自动匹配只传版式建议。

从本机运行 `python scripts/workbench.py`。它只监听回环地址，关闭终端即可停止。网页版独立解析文件、展示三套样张、导出文字可编辑的 PPTX。深度处理在本机工作台调用已登录的 Codex CLI，使用当前可用工具。按页面要求明确选择文件，检查任务内容后才提交。已授权材料会由所选模型处理，可能计入账户用量。不要分享整库、口令或认证文件。没有客户端时请打开 GitHub 在线版，复制任务并另附原件。登录网页不会把桌面权限交给网站。

## 选用其他模型和逐页续做

- 使用已登录的命令行客户端时，先检查本机能否找到对应程序。支持 Codex、Claude Code、Hermes Agent 和 WorkBuddy 的 CodeBuddy CLI。由客户端决定文件和图像工具权限。只交给它当前任务的附件和说明。务必核对产物，不把命令退出视作制作成功。
- DeepSeek 接口只提交正文，生成逐页稿。可把结果中的逐页稿.json 导入网页。文件结构为 {"pages":[{"title":"项目名称","body":"副标题","design":"构图说明"},{"title":"第一项发现","body":"数据依据","design":"同口径对照"}]}。导入后按页核对材料再导出或出图。其他客户端也能用此格式。
- 使用 Image API 时，先预览和校对标题、图注和正文。默认仅处理当前页。也可明确选整套，最多 50 页。原稿页码写入文件名。接口只收到所选页的文字和设计要求，不发送原始附件和整个库。失败后已保存的图片仍在原任务目录，回到设计范围选失败页继续。后续页面需要另选。生成图内文字需要人工回读，确认后再做分层重建。
- 本机弹窗可临时输入密钥。可选的环境变量为 PPT_DAWANG_IMAGE_KEY、PPT_DAWANG_IMAGE_MODEL、PPT_DAWANG_IMAGE_URL、DEEPSEEK_API_KEY、PPT_DAWANG_DEEPSEEK_MODEL。只使用自己信任的 HTTPS 兼容端点，核对确认窗口的收件地址。密钥不写入网页、任务说明或仓库。原件和输出按次保存在本机个人目录 .ppt-dawang/jobs，请按需要保管。

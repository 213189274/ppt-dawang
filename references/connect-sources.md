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

运行 `python scripts/workbench.py`，默认监听回环地址。在模型设置中选择客户端或配置 API。导入材料后核对推荐要求和参考页，点击确认制作才提交。只授权当前任务需要的附件和图片。不要分享整库或密钥。浏览器的案例库搜索与对话中的匹配分开。

本机可检测 Codex、Claude Code、DeepSeek Harness、Kimi Code 和 CodeBuddy CLI。未配置时，可复制任务到对应客户端并另附原件。具体支持范围见[接口与密钥管理](../README.md#api)和[独立服务](../cloud/README.md)。

# PPT 大王在线服务

GitHub Pages 只发布 docs 中的前端。默认的服务地址为空，网页能导入样例、整理要求、选案例和复制任务到客户端。接通本服务后，用户才能登录、保存 API 密钥和直接提交云端任务。不要把个人电脑的工作台转发到公网。

## 部署

需要支持 Docker Compose 的主机和 HTTPS 域名。进入项目根目录，复制 cloud/.env.example 为 cloud/.env，在受信任的服务器上编辑。禁止提交实际配置。

- SITE_ORIGIN 填前端来源，例如 https://213189274.github.io ，末尾不要斜线。SITE_URL 填官网完整目录地址并保留结尾斜线。若其他项目也共享该来源，建议使用独立的官网域名。
- DB_PASSWORD 用独立随机十六进制串。VAULT_KEY 为独立 Fernet 主密钥。下面命令分别生成两项，只在服务器终端运行，离线保管主密钥。
- GitHub 登录可选。在 GitHub OAuth App 中把回调地址设成 SITE_URL，配置 GITHUB_CLIENT_ID 和 GITHUB_CLIENT_SECRET。邮箱注册登录独立使用，未接入邮箱验证、找回密码或账号合并。
- 默认把文件写入 Docker 的 files 卷。使用私有 S3 存储时配置 S3_BUCKET，可指定 S3_ENDPOINT，凭据用实例角色或 AWS SDK 支持的环境变量。禁止公开桶。
- PPT_MAX_IMAGES 限制单次计划的页数，默认 12 页。新设计一页要调用两次图片模型，12 页会发出 24 次图片请求。对话模型先拟逐页方案，再根据原稿和首轮画面的明暗、细节分布重新安排构图，共两次请求。模型服务按实际调用计费，未交付的试稿也可能收费。
- 并行数由 worker 副本数控制。自有兼容接口由部署者用 PPT_DAWANG_CHAT_URL、PPT_DAWANG_RESPONSES_URL 和 PPT_DAWANG_IMAGE_URL 配置完整 HTTPS 地址。仅配置可信服务，服务端拒绝浏览器任意指定转发地址。

```sh
python -c "import secrets; print(secrets.token_hex(32))"
python -c "import secrets; print(secrets.token_urlsafe(32)+'=')"
cd cloud
docker compose config --quiet
docker compose up -d --build --scale worker=3
curl -f http://127.0.0.1:8080/health
```

数据库在首次启动时自动建表。将服务域名经 HTTPS 反向代理到服务器回环地址 8080，POST 限制设置为 181000000 字节，保留 Authorization 请求头。关闭请求体日志。请在网关限制注册、认证与任务请求频率、存储用量和并发数，先做小范围测试。不要公开数据库和 Redis 端口。

在 docs/service-config.js 写入服务的 HTTPS 来源并重新发布前端。勿填写任何密钥。访问官网的模型设置，注册测试账号，添加自有密钥，点测试连接。测试可能产生费用。验证文件上传、进度、跨设备登录、删除和账号隔离后再开放。

## 接口与数据

新做 PPT、换模板和重新设计时，服务先按成品要求逐页生成试稿。首轮图片只在内存中处理，不存入历史或案例库。第二轮沿用原件和选定的参考图，调整主体和证据的位置，重新出图。整批完成后检查图片比例、页序和重复内容，第二轮返回首轮原图或重复页时不交付。画面测量不能核实文字、数据或照片来源，交付后仍需逐页核对。只改字、换指定照片、照认可稿做分层还原或用户明确要求只出一次图时，不另做两轮。

- POST /register、/login、/logout。获取授权地址用 GET /oauth，回调用 POST /oauth 交换一次性授权码。会话令牌有效期 7 天。前端用 sessionStorage，在请求头传 Bearer 令牌。
- GET 和 POST /keys 管理本账号的多组配置。API 密钥用 Fernet 加密后存储，浏览器只取回配置 ID、别名和模型信息。用户自行承担费用，同一模型可有多把不同密钥。
- POST /job 提交已确认的要求及本轮附件。GET /progress/{id} 查看状态，GET /result/{id}/{name} 读取结果。状态和队列记录在 PostgreSQL，Redis 唤醒 worker。进程中断后未开始的任务可恢复，已调用模型且失去进度的任务会超时，避免自动重复扣费。
- GET /threads、GET 或 DELETE /threads/{id} 管理已提交对话，GET /sources/{id}/{index} 恢复附件。GET 或 POST /cases、GET 或 DELETE /cases/{id} 管理个人案例。未提交草稿只在当前页面。浏览器导出的 Word、图片版 PPTX 和 PDF 由保存的文稿和设计图重新生成。
- 原件、对话与结果默认长期保留。删除对话后移除该对话的记录和服务端文件，个人案例单独管理。备份与 S3 历史版本的清理由部署者设置。普通附件与结果依赖服务器磁盘或对象存储的静态加密保护。

## 维护和验证

停止接收新任务，等执行完成后备份 PostgreSQL、文件卷或对象存储和独立主密钥。恢复时用对应版本代码和同一次备份，还原文件、数据库和密钥，再启动服务。不要用清卷参数重启。发布新版本前先在隔离环境试恢复。

在独立 Python 环境安装 requirements-library.txt 与 cloud/requirements.txt，并安装 LibreOffice。运行 `python cloud/test_service.py` 使用临时 SQLite 和模拟模型，验证账号隔离、多密钥、文件生命周期和真实 PPTX 写入、渲染。容器上线前另行验证 PostgreSQL、Redis 与所选模型。

图片设计依赖支持相应输入的模型。兼容图片接口须返回 PNG 或 JPEG 的 b64_json。参考图编辑当前接入 OpenAI Images Edits。纯文字模型不能做图片识别或分层重建。确认后分层复核只处理选中的效果图，保留旧稿母版的编辑请使用具备文件权限的本机客户端。

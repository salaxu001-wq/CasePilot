# CasePilot

CasePilot 是一个飞书机器人服务：用户给机器人发送 PRD 文档链接，服务读取 PRD，生成需求功能点、覆盖矩阵和测试用例，审核通过后写入新的飞书文档，并把结果链接发回飞书。

## 第一版范围

- 支持用户私聊或群聊中发送飞书 `docx/wiki` PRD 链接。
- 使用飞书长连接接收 `im.message.receive_v1` 消息。
- 读取 PRD 文档内容。
- 生成需求功能点拆解。
- 生成覆盖矩阵。
- 结合语聊房领域特性补充覆盖项。
- 分批生成测试用例。
- 分批审核和全局审核。
- 每 200 条用例生成一个 Markdown 章节。
- 创建新的飞书结果文档。
- 机器人回复结果链接。

## 重要说明

第一版文档读写默认使用 `lark-cli` 适配层，便于先跑通 docx/wiki 的读取和写入：

```bash
CASEPILOT_DOC_BACKEND=lark_cli
```

这要求本机已经安装并配置好 `lark-cli`，且具备目标文档的读取和创建权限。长连接收消息和发消息使用飞书官方 Python SDK。

不要把 `App Secret` 写进代码或仓库。请放在 `.env` 或部署环境变量中。

## 飞书后台配置

1. 创建企业自建应用。
2. 开启机器人能力。
3. 配置应用可用范围。
4. 开通消息接收权限。
5. 开通消息发送权限。
6. 开通文档读取权限。
7. 开通文档创建或写入权限。
8. 如果 PRD 是 Wiki 链接，开通 Wiki 读取相关权限。
9. 事件订阅选择长连接。
10. 订阅事件 `im.message.receive_v1`。
11. 启动本服务。
12. 回到飞书后台保存长连接配置。
13. 发布应用。
14. 将机器人添加到目标群，或允许用户私聊机器人。

## 本地启动

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

编辑 `.env` 后运行：

```bash
casepilot listen
```

也可以不用飞书消息入口，直接用 PRD 链接跑一次：

```bash
casepilot generate --prd-url "https://my.feishu.cn/wiki/xxx"
```

## 输出结构

结果文档会包含：

- 需求功能点拆解
- 覆盖矩阵
- 测试用例章节，每 200 条一个表格

## 测试

```bash
pytest
```


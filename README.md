# 🔧 Feishu Doc Creator Skill

> AI Agent 专用的飞书文档管理技能包，支持 Antigravity / Claude Code / Codex / OpenClaw 等多种 AI Agent 平台。

## ✨ 核心能力

| 功能 | 说明 |
|------|------|
| 📄 **创建文档** | 创建飞书 Docx，自动设置权限并写入 Markdown 内容 |
| 📊 **创建多维表格** | 创建飞书 Bitable，支持批量建表和字段定义 |
| 📖 **读取文档** | 读取飞书文档内容并返回 Markdown 格式 |
| ✏️ **追加内容** | 向已有文档追加新内容 |
| 👑 **自动授权** | 创建后自动赋予指定用户 full_access 管理权限 |
| 📩 **消息通知** | 通过飞书 IM 自动发送文档链接通知 |

## 🚀 快速开始

### 1. 配置

将 `config.json.example` 复制为 `config.json` 并填入您的飞书应用凭证：

```bash
cp config.json.example config.json
```

```json
{
  "app_id": "your_feishu_app_id",
  "app_secret": "your_feishu_app_secret",
  "user_mobile_to_add": "your_mobile_number",
  "owner_open_id": "your_feishu_open_id"
}
```

### 2. 飞书应用权限要求

在 [飞书开放平台](https://open.feishu.cn/) 的应用配置中，确保开启以下权限：

- `docx:document` - 文档读写
- `bitable:app` - 多维表格读写
- `drive:permission:member:create` - 文件权限成员管理
- `drive:permission:public:update` - 文件公共权限设置
- `im:message:send_as_bot` - 机器人发送消息
- `contact:user.id:readonly` - 用户 ID 查询

## 📋 命令参考

### 创建文档
```bash
python3 scripts/create_doc.py "文档标题" "Markdown 内容"
```

### 创建多维表格
```bash
# 空多维表格
python3 scripts/create_bitable.py "表格名称"

# 含预定义表结构
python3 scripts/create_bitable.py "表格名称" '[{"name":"数据表1","fields":[{"field_name":"名称","type":1}]}]'
```

**字段类型**: 1=文本, 2=数字, 3=单选, 4=多选, 5=日期, 7=复选框, 11=人员, 13=电话, 15=链接, 17=附件

### 读取文档
```bash
python3 scripts/read_doc.py <doc_token_or_url>
```

### 追加内容
```bash
python3 scripts/update_doc.py <doc_token_or_url> "追加内容"
```

## 🔗 多平台统一安装

本 Skill 使用符号链接 (symlink) 实现多平台共享同一份代码：

```bash
# Antigravity
ln -sfn ~/Desktop/feishu-doc-creator ~/.gemini/antigravity/skills/feishu-doc-creator

# Claude Code / Codex (全局 Agent 目录)
ln -sfn ~/Desktop/feishu-doc-creator ~/.agents/skills/feishu-doc-creator

# OpenClaw (全局 Agent 目录，同上)
# OpenClaw 使用 ~/.agents/skills/ 路径

# 项目级别 (按需)
ln -sfn ~/Desktop/feishu-doc-creator your_project/.agent/skills/feishu-doc-creator
```

## 📁 项目结构

```
feishu-doc-creator/
├── SKILL.md                # AI Agent 指令文档
├── README.md               # 本文件
├── config.json.example     # 配置模板
├── config.json             # 实际配置 (gitignored)
├── .gitignore
└── scripts/
    ├── utils.py                # 认证与通用工具
    ├── create_doc.py           # 创建飞书文档
    ├── create_bitable.py       # 创建多维表格
    ├── read_doc.py             # 读取文档
    ├── update_doc.py           # 追加内容
    ├── markdown_converter.py   # Markdown → 飞书 Block 转换器
    └── ...                     # 其他辅助脚本
```

## 📄 License

MIT

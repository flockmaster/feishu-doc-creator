---
name: feishu-doc-assistant
description: A full-featured Feishu/Lark document assistant. Can create, read, and update documents via API.
usage: See "Commands" section below.
---

# Feishu Document Assistant

This skill empowers the AI to interact with Feishu/Lark documents. It handles authentication automatically using local configuration.

## Capabilities

1.  **Create Doc**: Create a new Docx, set permissions to "Organization Editable", grant owner full_access, and send the URL to the user via Feishu message.
2.  **Create Bitable**: Create a new Bitable (多维表格), optionally with pre-defined tables and fields, grant owner full_access.
3.  **Read**: Read the text content of an existing document.
4.  **Update**: Append text content to an existing document.

## Configuration

Ensure `.agent/skills/feishu-doc-creator/config.json` contains:
- `app_id`
- `app_secret`
- `user_mobile_to_add` (or `user_email_to_add`)
- `owner_open_id` (optional, Feishu open_id for granting full_access management rights on created docs/bitables)

## Commands for AI Agent

### 1. Create a Document
Use this when the user asks to "start a new document", "draft a plan", etc.
```bash
python3 .agent/skills/feishu-doc-creator/scripts/create_doc.py "Document Title" "Optional Markdown Content"
```
*   **Effect**: Creates doc -> Sets public permission -> Grants owner full_access -> Writes initial content (if provided) -> Sends URL to user via IM.

### 2. Create a Bitable (多维表格)
Use this when the user asks to create a spreadsheet, database table, or multi-dimensional table.
```bash
# Simple (just create an empty bitable):
python3 .agent/skills/feishu-doc-creator/scripts/create_bitable.py "Bitable Name"

# Advanced (with tables and fields):
python3 .agent/skills/feishu-doc-creator/scripts/create_bitable.py "Bitable Name" '[{"name":"Table1","fields":[{"field_name":"Name","type":1},{"field_name":"Status","type":3}]}]'
```
*   **Effect**: Creates bitable app -> Sets public permission -> Grants owner full_access -> Creates tables (if specified) -> Sends URL to user via IM.
*   **Field types**: 1=Text, 2=Number, 3=SingleSelect, 4=MultiSelect, 5=DateTime, 7=Checkbox, 11=User, 13=Phone, 15=URL, 17=Attachment, 18=Link, 20=Formula, 22=Location

### 3. Read a Document
Use this when the user provides a Doc Link/Token and asks "what's in this doc?" or wants to summarize it.
```bash
python3 .agent/skills/feishu-doc-creator/scripts/read_doc.py <doc_token_or_url>
```
*   **Output**: Returns the markdown-formatted text content of the document.

### 4. Update/Append to a Document
Use this when the user wants to "add notes", "write meeting minutes", or "continue writing" to an existing doc.
```bash
python3 .agent/skills/feishu-doc-creator/scripts/update_doc.py <doc_token_or_url> "Content string to append"
```
*   **Note**: Currently supports appending text to the end of the document.

## Dependencies

- `requests` (Standard in most environments)


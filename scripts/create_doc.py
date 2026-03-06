import requests
import json
import sys
import os
import time

# Import shared modules
try:
    import utils
    import read_doc
    import update_doc
except ImportError:
    # Handle running from distinct directories if needed
    sys.path.append(os.path.dirname(__file__))
    import utils
    import read_doc
    import update_doc

# Load Config via Utils
CONFIG = utils.load_config()
APP_ID = CONFIG.get('app_id')
APP_SECRET = CONFIG.get('app_secret')
USER_EMAIL = CONFIG.get('user_email_to_add')
USER_MOBILE = CONFIG.get('user_mobile_to_add')
OWNER_OPEN_ID = CONFIG.get('owner_open_id')

# 1. Get Tenant Access Token (delegated to utils)
def get_tenant_access_token():
    return utils.get_tenant_access_token()

# 2. Get User ID (for sending message)
def get_user_id(token, identifier, is_mobile=False):
    if is_mobile:
        url = "https://open.feishu.cn/open-apis/contact/v3/users/batch_get_id?user_id_type=open_id"
        payload = {"mobiles": [identifier]}
    else:
        url = "https://open.feishu.cn/open-apis/contact/v3/users/batch_get_id?user_id_type=open_id"
        payload = {"emails": [identifier]}
        
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        data = response.json()
        if data.get("code") == 0:
            user_list = data.get("data", {}).get("user_list", [])
            if user_list and user_list[0].get("user_id"):
                return user_list[0].get("user_id")
    print(f"❌ Failed to resolve User ID for {identifier}")
    return None

# 3. Create Document
def create_document(token, title):
    url = "https://open.feishu.cn/open-apis/docx/v1/documents"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {"title": title, "folder_token": ""} # Root folder
    
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200 and response.json().get("code") == 0:
        return response.json().get("data", {}).get("document", {})
    print(f"❌ Failed to create document: {response.text}")
    return None

# 4. Set Public Permission (Organization Editable)
def set_public_permission(token, doc_id):
    # API: Patch Public Permission
    # Doc: https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/drive-v1/permission-public/patch
    url = f"https://open.feishu.cn/open-apis/drive/v1/permissions/{doc_id}/public?type=docx"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # link_share_entity: "tenant_editable" -> 组织内获得链接可编辑
    payload = {
        "link_share_entity": "tenant_editable",
        "type": "docx" # Important!
    }
    
    response = requests.patch(url, headers=headers, json=payload)
    if response.status_code == 200 and response.json().get("code") == 0:
        print("🔓 Permission set to: Organization Editable")
        return True
    
    print(f"⚠️ Permission Warning: {response.text}")
    print("👉 Hint: Check 'drive:permission:public:update' scope.")
    return False

# 4.5 Grant Owner Full Access Permission
def grant_owner_permission(token, doc_id, owner_open_id):
    """Grant full_access permission to the specified user so they become the document manager."""
    if not owner_open_id:
        return False
    
    url = f"https://open.feishu.cn/open-apis/drive/v1/permissions/{doc_id}/members?type=docx&need_notification=false"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "member_type": "openid",
        "member_id": owner_open_id,
        "perm": "full_access"
    }
    
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200 and response.json().get("code") == 0:
        print("👑 Owner granted full_access (complete management rights)")
        return True
    
    print(f"⚠️ Owner permission warning: {response.text}")
    print("👉 Hint: Check 'drive:permission:member:create' scope in app config.")
    return False

# 5. Write Content (Rich Formatting)
def write_content(token, doc_id, markdown_text):
    if not markdown_text:
        return

    # API: Create Blocks
    doc_url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    import markdown_converter
    blocks = markdown_converter.parse_markdown_to_blocks(markdown_text)
    
    # API limit is 50 blocks. Batching into chunks of 40.
    chunk_size = 40
    for i in range(0, len(blocks), chunk_size):
        chunk = blocks[i:i + chunk_size]
        payload = {"children": chunk}
        response = requests.post(doc_url, headers=headers, json=payload)
        if response.status_code == 200 and response.json().get("code") == 0:
            print(f"✍️ Chunk {i//chunk_size + 1} written successfully!")
        else:
            print(f"⚠️ Failed to write chunk {i//chunk_size + 1}: {response.text}")

# 6. Send Message
def send_message(token, user_id, title, url):
    msg_url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    content = {
        "text": f"✅ **文档已生成**\n\n📄 标题：{title}\n🔗 链接：{url}"
    }
    
    payload = {
        "receive_id": user_id,
        "msg_type": "text",
        "content": json.dumps(content)
    }
    
    requests.post(msg_url, headers=headers, json=payload)
    print("📩 Message sent to user.")

def main():
    if len(sys.argv) < 2:
        title = "AI 生成文档"
    else:
        title = sys.argv[1]

    initial_content = ""
    if len(sys.argv) >= 3:
        initial_content = sys.argv[2]

    print("🚀 Identifying User...")
    token = get_tenant_access_token()
    if not token: return

    # Determine user identifier
    mobile = str(USER_MOBILE) if USER_MOBILE else None
    email = USER_EMAIL
    
    user_id = None
    if mobile:
        user_id = get_user_id(token, mobile, is_mobile=True)
    elif email:
        user_id = get_user_id(token, email, is_mobile=False)
        
    if not user_id:
        print("❌ Cannot find user to notify. Aborting.")
        return

    print(f"📄 Creating Document: {title}...")
    doc = create_document(token, title)
    if not doc: return
    
    doc_id = doc.get('document_id')
    doc_url = f"https://www.feishu.cn/docx/{doc_id}"
    print(f"🔗 URL: {doc_url}")

    # Set Permission
    set_public_permission(token, doc_id)
    
    # Grant owner full access
    if OWNER_OPEN_ID:
        grant_owner_permission(token, doc_id, OWNER_OPEN_ID)
    
    # Write Content
    if initial_content:
        write_content(token, doc_id, initial_content)
    
    # Notify
    send_message(token, user_id, title, doc_url)
    
    print("\n✅ All Done!")

if __name__ == "__main__":
    main()

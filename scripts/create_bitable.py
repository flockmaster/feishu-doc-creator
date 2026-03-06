import requests
import json
import sys
import os

# Import shared modules
try:
    import utils
except ImportError:
    sys.path.append(os.path.dirname(__file__))
    import utils

# Load Config
CONFIG = utils.load_config()
APP_ID = CONFIG.get('app_id')
APP_SECRET = CONFIG.get('app_secret')
USER_EMAIL = CONFIG.get('user_email_to_add')
USER_MOBILE = CONFIG.get('user_mobile_to_add')
OWNER_OPEN_ID = CONFIG.get('owner_open_id')

def get_tenant_access_token():
    return utils.get_tenant_access_token()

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

# Create Bitable App
def create_bitable(token, name, folder_token=""):
    """Create a new Bitable (多维表格) app."""
    url = "https://open.feishu.cn/open-apis/bitable/v1/apps"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {"name": name}
    if folder_token:
        payload["folder_token"] = folder_token

    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200 and response.json().get("code") == 0:
        return response.json().get("data", {}).get("app", {})
    print(f"❌ Failed to create bitable: {response.text}")
    return None

# Create a data table inside the Bitable
def create_table(token, app_token, table_name, fields=None):
    """Create a data table inside a Bitable app."""
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    table_config = {"name": table_name}
    if fields:
        table_config["fields"] = fields

    payload = {"table": table_config}

    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200 and response.json().get("code") == 0:
        table_id = response.json().get("data", {}).get("table_id", "")
        print(f"  📊 Table '{table_name}' created (ID: {table_id})")
        return table_id
    print(f"  ⚠️ Failed to create table '{table_name}': {response.text}")
    return None

# Set public permission (Organization Editable)
def set_public_permission(token, app_token):
    url = f"https://open.feishu.cn/open-apis/drive/v1/permissions/{app_token}/public?type=bitable"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "link_share_entity": "tenant_editable",
        "type": "bitable"
    }

    response = requests.patch(url, headers=headers, json=payload)
    if response.status_code == 200 and response.json().get("code") == 0:
        print("🔓 Permission set to: Organization Editable")
        return True

    print(f"⚠️ Permission Warning: {response.text}")
    return False

# Grant owner full_access permission
def grant_owner_permission(token, app_token, owner_open_id):
    """Grant full_access permission to the specified user so they become the bitable manager."""
    if not owner_open_id:
        return False

    url = f"https://open.feishu.cn/open-apis/drive/v1/permissions/{app_token}/members?type=bitable&need_notification=false"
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

# Send IM notification
def send_message(token, user_id, title, url):
    msg_url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    content = {
        "text": f"✅ **多维表格已创建**\n\n📊 名称：{title}\n🔗 链接：{url}"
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
        name = "AI 生成多维表格"
    else:
        name = sys.argv[1]

    # Optional: JSON string defining tables and fields
    # Format: [{"name": "Table1", "fields": [{"field_name": "Name", "type": 1}]}]
    tables_json = None
    if len(sys.argv) >= 3:
        try:
            tables_json = json.loads(sys.argv[2])
        except json.JSONDecodeError:
            print("⚠️ Tables config is not valid JSON, skipping table creation.")

    print("🚀 Identifying User...")
    token = get_tenant_access_token()
    if not token:
        return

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

    print(f"📊 Creating Bitable: {name}...")
    bitable = create_bitable(token, name)
    if not bitable:
        return

    app_token = bitable.get('app_token')
    bitable_url = f"https://www.feishu.cn/base/{app_token}"
    print(f"🔗 URL: {bitable_url}")

    # Set Permission
    set_public_permission(token, app_token)

    # Grant owner full access
    if OWNER_OPEN_ID:
        grant_owner_permission(token, app_token, OWNER_OPEN_ID)

    # Create tables if specified
    if tables_json and isinstance(tables_json, list):
        print(f"\n📋 Creating {len(tables_json)} table(s)...")
        for table_def in tables_json:
            table_name = table_def.get("name", "Untitled")
            fields = table_def.get("fields", None)
            create_table(token, app_token, table_name, fields)

    # Notify
    send_message(token, user_id, name, bitable_url)

    print("\n✅ All Done!")


if __name__ == "__main__":
    main()

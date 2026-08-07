#!/usr/bin/env python3
"""YouTube OAuth setup — in URL, user pastes code from Chrome."""
import os, sys, pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
CREDS = os.path.expanduser('~/.hermes/yt_creds.json')
TOKEN = os.path.expanduser('~/.hermes/yt_token.pickle')

print("📌 LÀM 1 LẦN DUY NHẤT:")
print()
print("Bước 1: Mở https://console.cloud.google.com/")
print("  → Tạo project mới")
print("  → APIs & Services → Library")
print("  → Tìm 'YouTube Data API v3' → Enable")
print("  → Credentials → Create Credentials → OAuth client ID")
print("  → Application type: Desktop app")
print("  → Download JSON → rename thành 'yt_creds.json'")
print()
print("Bước 2: Copy file vào Termux:")
print("  cp /storage/emulated/0/Download/yt_creds.json ~/.hermes/")
print()
print("Bước 3: Chạy lại script này để login:")
print(f"  python3 {__file__}")
print()

if not os.path.exists(CREDS):
    print("❌ Chưa có file ~/.hermes/yt_creds.json")
    print("   Làm bước 1 & 2 ở trên trước.")
    sys.exit(1)

flow = InstalledAppFlow.from_client_secrets_file(CREDS, SCOPES)
print("\n🔑 Đang mở trình xác thực...")
print("   Copy URL → mở Chrome → đăng nhập Google → copy code → paste lại")
print()
creds = flow.run_local_server(open_browser=False, port=8080)

with open(TOKEN, 'wb') as f:
    pickle.dump(creds, f)
print(f"\n✅ OAuth done! Token lưu tại {TOKEN}")
print("   Giờ chạy: yt_upload.py <file.mp4> 'Title' 'Description'")

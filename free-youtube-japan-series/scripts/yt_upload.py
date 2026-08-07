#!/usr/bin/env python3
"""YouTube upload — 1 lần OAuth, sau đó auto upload."""
import os, sys, pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
TOKEN = os.path.expanduser('~/.hermes/yt_token.pickle')
CREDS = os.path.expanduser('~/.hermes/yt_creds.json')

def get_auth():
    creds = None
    if os.path.exists(TOKEN):
        with open(TOKEN, 'rb') as f:
            creds = pickle.load(f)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDS):
                print("❌ Cần file ~/.hermes/yt_creds.json. Chạy yt_setup.py trước.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(CREDS, SCOPES)
            creds = flow.run_local_server(open_browser=False, port=8080)
        with open(TOKEN, 'wb') as f:
            pickle.dump(creds, f)
    return creds

def upload(file_path, title, description='', privacy='public', tags=None):
    creds = get_auth()
    youtube = build('youtube', 'v3', credentials=creds)
    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags or [],
        },
        'status': {'privacyStatus': privacy}
    }
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True)
    request = youtube.videos().insert(part='snippet,status', body=body, media_body=media)
    print(f'📤 Uploading {os.path.basename(file_path)}...')
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f'  {int(status.progress() * 100)}%', end='\r')
    print(f'\n✅ Uploaded! https://youtu.be/{response["id"]}')
    return response['id']

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: yt_upload.py <file.mp4> "Title" ["Description"]')
        sys.exit(1)
    upload(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '')

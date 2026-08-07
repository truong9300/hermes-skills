#!/usr/bin/env bash
# FB Fanpage Post via Graph API (lightweight, no browser)
# 
# Cách dùng:
#   export FB_PAGE_TOKEN="EAA..."
#   bash fb-post.sh "Nội dung bài đăng"

CONTENT="${1:-$(cat)}"
PAGE_TOKEN="${FB_PAGE_TOKEN}"
PAGE_ID="${FB_PAGE_ID:-1814194718820421}"

if [ -z "$PAGE_TOKEN" ]; then
  # Auto-get from user token if stored
  if [ -n "$FB_USER_TOKEN" ]; then
    echo "Getting page token from user token..."
    PAGE_INFO=$(curl -s "https://graph.facebook.com/v22.0/me/accounts?access_token=$FB_USER_TOKEN")
    PAGE_TOKEN=$(echo "$PAGE_INFO" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['data'][0]['access_token'])")
    PAGE_ID=$(echo "$PAGE_INFO" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['data'][0]['id'])")
  else
    echo "Error: Set FB_PAGE_TOKEN or FB_USER_TOKEN"
    exit 1
  fi
fi

ENCODED=$(python3 -c "import urllib.parse; print(urllib.parse.quote('''$CONTENT'''))")

RESULT=$(curl -s -X POST "https://graph.facebook.com/v22.0/$PAGE_ID/feed" \
  -d "message=$ENCODED" \
  -d "access_token=$PAGE_TOKEN")

echo "$RESULT" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('id','ERROR: '+str(d)))"

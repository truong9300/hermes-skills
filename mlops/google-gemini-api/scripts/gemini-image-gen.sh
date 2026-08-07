#!/data/data/com.termux/files/usr/bin/bash
# Gemini Nano Banana Image Generator
# Uses Google Gemini 2.5 Flash Image (Nano Banana) API
# Free tier: ~500 images/day at 1024x1024, no credit card needed
# API key from: https://aistudio.google.com/apikey
#
# Usage: ./gemini-image-gen.sh "your prompt here" [output_filename]
#   GEMINI_API_KEY=abc ./gemini-image-gen.sh "prompt" out.png

API_KEY="${GEMINI_API_KEY:?GEMINI_API_KEY not set. Set it or pass via env.}"
PROMPT="${1:-A cute paper cutout style fox in a forest, vibrant colors}"
OUTPUT="${2:-output.png}"

echo "🎨 Generating image..."
echo "   Model: Gemini 2.5 Flash Image (Nano Banana)"
echo "   Prompt: $PROMPT"
echo "   Output: $OUTPUT"
echo ""

# Escape the prompt for JSON
ESCAPED_PROMPT=$(python3 -c "import json; print(json.dumps('$PROMPT'))")

RESPONSE=$(curl -s -w "\n%{http_code}" -X POST \
  "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent" \
  -H "x-goog-api-key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{
    \"contents\": [{
      \"parts\": [
        {\"text\": $ESCAPED_PROMPT}
      ]
    }],
    \"generationConfig\": {
      \"responseModalities\": [\"IMAGE\"],
      \"imageConfig\": {
        \"aspectRatio\": \"1:1\",
        \"imageSize\": \"1024\"
      }
    }
  }")

HTTP_CODE=$(echo "$RESPONSE" | tail -1)
JSON=$(echo "$RESPONSE" | head -n -1)

if [ "$HTTP_CODE" = "200" ]; then
  python3 -c "
import json, sys, base64
data = json.load(sys.stdin)
for c in data.get('candidates', []):
    for part in c.get('content', {}).get('parts', []):
        if 'inlineData' in part and part['inlineData'].get('mimeType','').startswith('image/'):
            img = base64.b64decode(part['inlineData']['data'])
            with open('$OUTPUT', 'wb') as f:
                f.write(img)
            print(f'✅ Image saved: $OUTPUT ({len(img)} bytes)')
            sys.exit(0)
print('❌ No image data found in response')
print(json.dumps(data, indent=2))
" <<< "$JSON"
elif [ "$HTTP_CODE" = "429" ]; then
  ERROR_MSG=$(python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('error',{}).get('message','unknown'))" <<< "$JSON" 2>/dev/null)
  echo "❌ QUOTA EXCEEDED (429)"
  echo "   $ERROR_MSG"
  echo ""
  echo "   Fix: Wait for daily reset or use a different API key."
  echo "   Free tier: ~500 images/day at 1024x1024."
  echo "   Check usage: https://ai.dev/rate-limit"
elif [ "$HTTP_CODE" = "404" ]; then
  echo "❌ MODEL NOT FOUND (404)"
  echo "   The endpoint or model name may have changed."
  python3 -m json.tool <<< "$JSON" 2>/dev/null || echo "$JSON"
else
  echo "❌ ERROR (HTTP $HTTP_CODE)"
  python3 -m json.tool <<< "$JSON" 2>/dev/null || echo "$JSON"
fi

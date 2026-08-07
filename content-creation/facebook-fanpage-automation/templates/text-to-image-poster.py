#!/usr/bin/env python3
"""
Text-to-Image Post Generator for Facebook Pages
Creates a styled image with large text, posts via Graph API.
"""
import requests, json, os, textwrap
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime

TOKEN = "EAAU..."  # Your user token
PAGE_ID = "123456789"

FONT_PATH = "/usr/share/doc/HTML/common/fonts/overpass_bold-web.ttf"

def create_text_image(title, body_lines, tags="", bg_color=(25,25,35)):
    W, H = 1080, 1350
    img = Image.new("RGB", (W, H), bg_color)
    draw = ImageDraw.Draw(img)

    title_font = ImageFont.truetype(FONT_PATH, 72)
    body_font = ImageFont.truetype(FONT_PATH, 48)

    # Background shapes
    draw.ellipse([-200, -200, 600, 600], fill=(35, 35, 50))
    draw.ellipse([W-400, H-400, W+100, H+100], fill=(30, 30, 45))
    draw.rectangle([80, 80, W-80, 88], fill=(50, 120, 255))

    y = 140
    for line in textwrap.wrap(title, width=25):
        draw.text((80, y), line, fill=(220, 220, 240), font=title_font)
        y += 82

    y += 30
    draw.rectangle([80, y, 400, y+4], fill=(50, 120, 255))
    y += 30

    for line in body_lines:
        for wrapped in textwrap.wrap(line, width=35):
            draw.text((80, y), wrapped, fill=(180, 180, 200), font=body_font)
            y += 53
        y += 10

    if tags:
        draw.text((80, H-120), tags, fill=(100, 100, 130), font=ImageFont.truetype(FONT_PATH, 36))
    draw.text((80, H-80), datetime.now().strftime("%d/%m/%Y"), fill=(80, 80, 110), font=ImageFont.truetype(FONT_PATH, 36))

    path = "/tmp/text-post.png"
    img.save(path, "PNG")
    return path

def post_image(page_id, user_token, img_path, caption=""):
    r = requests.get(f"https://graph.facebook.com/v22.0/me/accounts?access_token={user_token}")
    for p in r.json().get("data", []):
        if p["id"] == page_id:
            page_token = p["access_token"]
            break
    with open(img_path, "rb") as f:
        r2 = requests.post(
            f"https://graph.facebook.com/v22.0/{page_id}/photos",
            files={"source": f},
            data={"message": caption, "access_token": page_token},
        )
    return r2.json()

# Example usage
if __name__ == "__main__":
    img = create_text_image(
        "AI NEWS DIGEST",
        ["Google forced to share AI", "Apple sues OpenAI", "Meta launches new AI"],
        "#AI #TechNews"
    )
    result = post_image(PAGE_ID, TOKEN, img, "Daily AI News Roundup")
    print(result)
    os.remove(img)

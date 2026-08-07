#!/usr/bin/env python3
"""AI News Daily - Hot News Monitor. Cron hourly: check RSS, post hot AI news with source link in comments."""
import json, os, urllib.request, urllib.parse, requests, re
from datetime import datetime, timezone, timedelta
from xml.etree import ElementTree
import html
from email.utils import parsedate_to_datetime

PAGE_ID = 'YOUR_PAGE_ID'
USER_TOKEN = 'YOUR_USER_TOKEN'
STATE_FILE = os.path.expanduser('~/ai-news-state.json')
LOG_FILE = os.path.expanduser('~/ai-hotnews.log')

RSS_FEEDS = [
    'https://feeds.feedburner.com/TechCrunch/',
    'https://venturebeat.com/feed/',
    'https://www.theverge.com/ai-artificial-intelligence/rss.xml',
    'https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml',
]

HOT_KEYWORDS = [
    'openai', 'gpt-5', 'gpt5', 'chatgpt', 'sam altman',
    'google', 'gemini', 'deepmind', 'anthropic', 'claude',
    'meta', 'llama', 'microsoft', 'copilot', 'apple intelligence',
    'nvidia', 'xai', 'grok', 'sora', 'veo', 'video generation',
    'agi', 'reasoning', 'regulation', 'ban', 'lawsuit', 'sue',
    'record', 'breakthrough', 'billion', 'funding', 'launch',
    'deepseek', 'mistral',
]

MIN_WORDS = 60

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(LOG_FILE, 'a') as f: f.write(f'[{ts}] {msg}\n')
    print(f'[{ts}] {msg}')

def load_state():
    try:
        with open(STATE_FILE) as f: return json.load(f)
    except: return {'posted_urls': [], 'posted_titles': []}

def save_state(state):
    state['posted_urls'] = state['posted_urls'][-500:]
    state['posted_titles'] = state['posted_titles'][-500:]
    with open(STATE_FILE, 'w') as f: json.dump(state, f)

def fetch_rss(url):
    """Fetch RSS, skip articles older than 48h"""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=15)
        tree = ElementTree.parse(resp)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=48)
        items = []
        for i in tree.iter('item'):
            pub_str = i.findtext('pubDate', '')
            if pub_str:
                try:
                    if parsedate_to_datetime(pub_str) < cutoff:
                        continue
                except:
                    pass
            items.append({
                'title': html.unescape(i.findtext('title', '')),
                'link': i.findtext('link', ''),
                'desc': html.unescape(i.findtext('description', '')),
            })
        return items
    except Exception as e:
        log(f'  RSS error {url}: {e}')
        return []

def is_hot(title, desc):
    text = (title + ' ' + desc).lower()
    matches = [kw for kw in HOT_KEYWORDS if kw in text]
    wc = len(text.split())
    return len(matches) >= 1 and wc >= MIN_WORDS, matches, wc

def strip_html(text):
    text = re.sub(r'<[^>]+>', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()[:500]

def pick_emoji(title, desc):
    text = (title + ' ' + desc).lower()
    if any(k in text for k in ['lawsuit', 'sue', 'ban', 'regulation']): return '\u2696\ufe0f'
    if any(k in text for k in ['apple']): return '\U0001f34e'
    if any(k in text for k in ['microsoft', 'copilot']): return '\U0001f4bb'
    if any(k in text for k in ['nvidia']): return '\U0001f5a5\ufe0f'
    if any(k in text for k in ['meta', 'llama']): return '\U0001f4d8'
    if any(k in text for k in ['google', 'gemini', 'deepmind']): return '\U0001f50d'
    if any(k in text for k in ['openai', 'chatgpt', 'gpt', 'sam altman']): return '\U0001f916'
    return '\U0001f916'

def generate_caption(title, desc):
    desc = strip_html(desc)
    if desc.endswith('\u2026') or desc.endswith('...'): desc = desc[:-3]
    date_str = datetime.now().strftime('%B %d, %Y')
    emoji = pick_emoji(title, desc)
    caption = f'{emoji} HOT NEWS - {date_str}\n\n\U0001f525 {title}\n\n{desc}\n\n\U0001f4a1 Why it matters: AI is reshaping every industry - staying informed gives you the edge.\n\n#AI #ArtificialIntelligence #TechNews #MachineLearning #OpenAI'
    return caption.strip()

def post_to_facebook(caption, source_url=''):
    """Post + optionally comment the original source link"""
    try:
        r = requests.get(f'https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}', timeout=10)
        token = None
        for p in r.json().get('data', []):
            if p['id'] == PAGE_ID:
                token = p['access_token']
                break
        if not token:
            log('  No page token found')
            return False
        
        r2 = requests.post(f'https://graph.facebook.com/v22.0/{PAGE_ID}/feed',
                          data={'message': caption, 'access_token': token}, timeout=15)
        result = r2.json()
        if 'id' in result:
            post_id = result['id']
            log(f'  Posted! ID: {post_id}')
            # Comment source link on the post
            if source_url:
                r3 = requests.post(f'https://graph.facebook.com/v22.0/{post_id}/comments',
                    data={'message': f'Source: {source_url}', 'access_token': token}, timeout=10)
                if 'id' in r3.json():
                    log(f'  Commented source link')
                else:
                    log(f'  Comment failed: {r3.text[:100]}')
            return True
        log(f'  Failed: {result}')
        return False
    except Exception as e:
        log(f'  Error: {e}')
        return False

def main():
    log('=' * 50)
    log('AI Hot News Monitor - Checking...')
    state = load_state()
    posted_urls = set(state.get('posted_urls', []))
    posted_titles = set(state.get('posted_titles', []))
    new_posts = 0
    for feed_url in RSS_FEEDS:
        items = fetch_rss(feed_url)
        for item in items:
            title, link, desc = item['title'].strip(), item['link'].strip(), item['desc'].strip()
            if link in posted_urls or title in posted_titles:
                continue
            hot, matches, _ = is_hot(title, desc)
            if not hot:
                continue
            log(f'  HOT: {title[:80]}... keywords: {matches[:3]}')
            if post_to_facebook(generate_caption(title, desc), source_url=link):
                posted_urls.add(link)
                posted_titles.add(title)
                new_posts += 1
            if new_posts >= 1:
                break
        if new_posts >= 1:
            break
    state['posted_urls'] = list(posted_urls)
    state['posted_titles'] = list(posted_titles)
    save_state(state)
    log(f'Done - {new_posts} new post(s)')

if __name__ == '__main__':
    main()

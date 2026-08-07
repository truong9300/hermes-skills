---
name: nextjs-web-app
description: "Build and deploy Next.js web apps: manual setup, Tailwind v4, API routes, SSG, Vercel deployment"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, android]
metadata:
  hermes:
    tags: [nextjs, react, tailwind, vercel, deployment, webapp]
    related_skills: [github-repo-management, github-auth]
---

# Next.js Web App (Build & Deploy)

Build a complete Next.js 15 web application — from project scaffolding through production deployment on Vercel.

## When to Use

- User asks for a web app (search tool, dashboard, directory, landing page)
- You need to deploy a Next.js app to Vercel
- Any task that involves: data → searchable web UI → live URL

---

## 1. Project Scaffolding

### `create-next-app` fails or hangs? Set up manually.

`create-next-app` is interactive on some terminals (Android Termux). When it times out or the TUI hangs:

```bash
mkdir -p my-app
cd my-app
npm init -y
npm install next@latest react@latest react-dom@latest
npm install -D typescript @types/node @types/react @types/react-dom tailwindcss postcss autoprefixer @tailwindcss/postcss
```

Create these config files:

**package.json** — replace with:
```json
{
  "name": "my-app",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  }
}
```

**tsconfig.json** — standard Next.js config with path aliases:
```json
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": { "@/*": ["./src/*"] }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
```

**next.config.js:**
```js
/** @type {import('next').NextConfig} */
const nextConfig = {};
module.exports = nextConfig;
```

**postcss.config.mjs** (Tailwind v4):
```js
const config = {
  plugins: { "@tailwindcss/postcss": {} },
};
export default config;
```

**src/app/globals.css** (Tailwind v4 — no `tailwind.config.js` needed):
```css
@import "tailwindcss";

@theme {
  --color-gold: #C9A94E;
  /* ... custom colours */
}
```

### Directory structure
```
src/
├── app/
│   ├── globals.css
│   ├── layout.tsx
│   ├── page.tsx
│   ├── not-found.tsx
│   ├── [slug]/
│   │   └── page.tsx       (dynamic routes)
│   └── api/
│       ├── search/route.ts
│       └── [resource]/[id]/route.ts
├── components/
├── data/                   (static JSON, seed data)
└── lib/
    ├── types.ts
    └── data.ts             (read/search helpers)
```

---

## 2. Data Layer

### In-memory database for Vercel serverless

Vercel functions are stateless — file writes aren't persistent. For MVPs with seed data, use an in-memory module-level store:

```typescript
// src/lib/db.ts
let data: Item[] = [...];  // seed data in source

export function getItems() { return data; }
export function addItem(item: Item) { data.push(item); return item; }
// Mutations persist for the lifetime of the warm serverless instance
```

For production, replace with Vercel KV, Postgres, or Supabase.

### Static JSON data
Place seed data in `src/data/`. Import with Node.js `require()` — Next.js bundles static JSON at build time.

```typescript
// src/lib/data.ts — DON'T use top-level import, use lazy require
let cached: MyData | null = null;
export function getData(): MyData {
  if (cached) return cached;
  cached = require('@/data/my-data.json') as MyData;
  return cached;
}
```

### Search function
Simple client-side style search from the API route:

```typescript
export function searchItems(query: string, items: Item[]) {
  if (!query.trim()) return items;
  const q = query.toLowerCase().trim();
  return items.filter(item =>
    (item.name || '').toLowerCase().includes(q) ||
    (item.location || '').toLowerCase().includes(q)
  );
}
```

### API search route
```typescript
// src/app/api/search/route.ts
import { NextRequest, NextResponse } from 'next/server';
import { searchItems, getData } from '@/lib/data';

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const q = searchParams.get('q') || '';
  const page = parseInt(searchParams.get('page') || '1', 10);
  const limit = parseInt(searchParams.get('limit') || '20', 10);
  
  const results = searchItems(q, getData());
  const total = results.length;
  const totalPages = Math.ceil(total / limit);
  const start = (page - 1) * limit;
  
  return NextResponse.json({
    items: results.slice(start, start + limit),
    total, page, totalPages, limit,
  });
}
```

---

## 3. Pages & Routing

### Home page with search + results
- Use `useSearchParams()` from `next/navigation` wrapped in `<Suspense>`
- Fetch from `/api/search?q=...&page=...` on search
- Pagination controls at the bottom

```typescript
'use client';
import { useSearchParams } from 'next/navigation';

function SearchResults() {
  const searchParams = useSearchParams();
  // ... fetch /api/search with query
}
```

### Static detail pages (SSG)
Use `generateStaticParams` + `generateMetadata`:

```typescript
export async function generateStaticParams() {
  const data = getData();
  return data.items.map(item => ({ id: String(item.id) }));
}

export async function generateMetadata({ params }) {
  // Return SEO metadata per item
}
```

### Not found page
Create `src/app/not-found.tsx` with a back link.

---

## 4. Tailwind CSS v4 Specifics

| v3 pattern | v4 replacement |
|---|---|
| `tailwind.config.js` with `theme.extend` | `@theme { --color-*: ... }` in CSS |
| `@tailwind base/components/utilities` | `@import "tailwindcss"` |
| `plugins: [require(...)]` | CSS `@plugin` directive |
| No PostCSS plugin | Requires `@tailwindcss/postcss` PostCSS plugin |

---

## 5. GitHub & Vercel Deployment

### Create repo via GitHub API
```bash
# Create
curl -s -X POST -H "Authorization: token $GITHUB_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"repo-name","private":false}' \
  https://api.github.com/user/repos

# Set remote with embedded token (then remove it after push)
git remote add origin https://USER:TOKEN@github.com/USER/REPO.git
```

### .gitignore
```
node_modules/
.next/
out/
.env*.local
*.tsbuildinfo
next-env.d.ts
```

### Push
```bash
git init && git add -A && git commit -m "Initial commit"
git push -u origin master
# After push, clean token from remote URL:
git remote set-url origin https://github.com/USER/REPO.git
```

### Vercel setup (user does this)
1. Go to https://vercel.com → Add New Project
2. Import the GitHub repo
3. Vercel auto-detects Next.js — just click Deploy

---

## 6. Web Scraping for Seed Data (Python)

When you need to scrape source data before building the app:

### Sequential (simple, polite)

```python
import requests
from bs4 import BeautifulSoup
import json, time, re

def parse_page(html):
    soup = BeautifulSoup(html, 'html.parser')
    items = []
    table = soup.find('table')
    if not table: return items
    rows = table.find_all('tr')[1:]  # skip header
    for row in rows:
        cols = row.find_all('td')
        if len(cols) >= 7:
            items.append({
                'field1': cols[1].get_text(strip=True),
                'field2': cols[2].get_text(strip=True),
                # ...
            })
    return items

# Paginate through pages
for page in range(1, MAX_PAGES + 1):
    html = requests.get(f"{URL}?p={page}", timeout=30).text
    all_items.extend(parse_page(html))
    time.sleep(0.5)  # be polite
```

### Concurrent (fast, for large sources)

When scraping 1000+ pages (e.g. government databases with 16K+ pages, 10 records/page):

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch_page(page_num):
    try:
        resp = requests.get(f"{BASE_URL}?p={page_num}", timeout=30)
        resp.encoding = 'utf-8'
        return parse_page(resp.text)
    except:
        return []

# Sample every Nth page across the FULL range for geographic diversity
step = 5  # every 5th page = 20% sample
pages = list(range(1, TOTAL_PAGES + 1, step))

with ThreadPoolExecutor(max_workers=10) as executor:
    futures = {executor.submit(fetch_page, p): p for p in pages}
    for future in as_completed(futures):
        all_martyrs.extend(future.result())

# Save incrementally per batch to avoid data loss on timeout
with open(OUTPUT, 'w') as f:
    json.dump({'martyrs': all_martyrs}, f, ensure_ascii=False)
```

Key strategies for large government sites:
- **Sample every Nth page** across the full range (not just first N pages) for geographic diversity
- **Incremental save** after each batch of 250-500 pages
- **5-10 concurrent workers** — more causes timeouts on slow gov servers
- **Pause 1s between batches** to avoid rate limiting

Pitfall: `soup.find(text='...')` is deprecated — use `soup.find(string='...')` in modern BeautifulSoup 4.15+.

---

## 7. Pitfalls

| Problem | Solution |
|---------|----------|
| `create-next-app` hangs on Android Termux | Set up manually (see §1) |
| `next build` fails: "Turbopack is not supported on this platform (android/arm64)" | Use `npx next build --webpack` — WASM bindings don't include Turbopack for ARM64. Add the flag to the build script in package.json: `"build": "next build --webpack"` |
| Tailwind v4 classes not working | Need `@tailwindcss/postcss` in PostCSS plugins, not the old `tailwindcss` alone |
| Static pages not generating | `generateStaticParams` must return same array type as params prop |
| Static generation too slow (>2000 pages) | Remove `generateStaticParams`, add `export const dynamic = 'force-dynamic'` to detail page — pre-rendering 2000+ pages causes 3+ minute builds |
| `require()` not finding JSON | Path is relative to project root, use `@/data/...` alias |
| TypeScript `node_modules` errors in lint | These come from Next.js internal types — ignore, they don't affect builds |
| Token exposed in git remote URL | Set token-embedded URL → push → immediately `git remote set-url origin` to clean URL |
| `ssh -T git@github.com` fails with "Host key verification failed" | Run `ssh-keyscan github.com >> ~/.ssh/known_hosts` first to accept GitHub's host key, then retry |
| User says data is too sparse | Check how much source data is available — if 164K records exist, scraping only 500 will disappoint. Sample every Nth page across the full range for diverse geographic coverage. |

---
name: cloudflare-deploy
description: "Quản lý Cloudflare Workers & Pages — deploy, cấu hình domain, secrets, environment variables. Dùng Wrangler CLI qua terminal."
---

# Cloudflare Workers & Pages — Quản lý

## Cài đặt Wrangler
```bash
npm install -g wrangler
# Hoặc dùng npx
npx wrangler --version
```

## Xác thực
```bash
# 1. Wrangler login (mở browser)
npx wrangler login

# 2. API token (CI/CD)
export CLOUDFLARE_API_TOKEN="..."

# 3. Global API Key + Email (curl, không cần browser)
# Vào My Profile > API Tokens > API Keys > View
export CF_EMAIL="email@example.com"
export CF_KEY="your_global_api_key"
# Dùng: curl -H "X-Auth-Email: $CF_EMAIL" -H "X-Auth-Key: $CF_KEY"
```

## Workers

### Deploy
```bash
npx wrangler init my-worker
cd my-worker
npx wrangler deploy
```

### Secrets
```bash
npx wrangler secret put API_KEY
npx wrangler secret list
```

### Logs
```bash
npx wrangler tail
npx wrangler invoke --tail
```

## Pages

### Deploy
```bash
npx wrangler pages deploy ./dist --project-name my-site
```

### Secrets
```bash
npx wrangler pages secret put API_KEY --project-name my-site
```

## Custom Domain
```bash
npx wrangler deploy --route "*.example.com/*"
# Pages: Dashboard → Workers & Pages → domain
```

## API Token Permissions

| Permission | Cần cho | Ghi chú |
|:-----------|:--------|:---------|
| `Analytics:read` | Xem traffic, request count, top countries | Token template **Analytics:read** |
| `Zone:read` | List zones, get Zone ID | Cần có để check analytics |
| `Zone:edit` | Edit DNS, Workers routes | Cần để deploy |
| `Workers:write` | Deploy/update Workers | **Bắt buộc** cho deploy |
| `Pages:write` | Deploy Pages | **Bắt buộc** cho Pages |
| `Workers R2:read/write` | R2 storage (S3) | Token dạng S3 riêng |

**Phân biệt token:**
- R2 S3 token → **chỉ** R2, không Zone/Analytics
- Analytics token → cần `Analytics:read` + `Zone:read`
- Deploy token → `Workers:write` + `Pages:write`

**Kiểm tra token quyền gì:**
```bash
curl -s -X GET "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT_ID/tokens/verify" \
  -H "Authorization: Bearer $TOKEN"
# success: true → valid. Xem $result.permissions để biết scope
```

## Analytics (Kiểm tra Traffic)

### Worker Invocations (GraphQL)
```bash
# Yêu cầu: Global API Key + Email (hoặc token có Analytics:read scope)
ACCT="your_account_id"
curl -s -X POST "https://api.cloudflare.com/client/v4/graphql" \
  -H "X-Auth-Email: your@email.com" \
  -H "X-Auth-Key: YOUR_GLOBAL_KEY" \
  -H "Content-Type: application/json" \
  --data-raw '{"query":"{viewer{accounts(filter:{accountTag:\"ACCT\"}){workersInvocationsAdaptive(limit:100,filter:{datetime_geq:\"2026-07-23T00:00:00Z\"}){sum{requests errors}dimensions{scriptName}}}}}"}'
```

### Pages Analytics (GraphQL)
```bash
curl -s -X POST "https://api.cloudflare.com/client/v4/graphql" \
  -H "X-Auth-Email: your@email.com" \
  -H "X-Auth-Key: YOUR_GLOBAL_KEY" \
  -H "Content-Type: application/json" \
  --data-raw '{"query":"{viewer{accounts(filter:{accountTag:\"ACCT\"}){pagesFunctionsInvocationsAdaptive(limit:50,filter:{datetime_geq:\"2026-07-23T00:00:00Z\"}){sum{requests}dimensions{projectName}}}}}"}'
```

## API (qua curl)
```bash
# List workers
curl -s "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT_ID/workers/scripts" \
  -H "Authorization: Bearer $CF_TOKEN"

# List Pages
curl -s "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT_ID/pages/projects" \
  -H "Authorization: Bearer $CF_TOKEN"
```

## Errors

| Lỗi | Fix |
|:----|:----|
| 523 origin unreachable | Đợi 1-2 phút |
| Auth error | `wrangler login` lại |
| Deploy failed | Check build log |
| `Unexpected token 'export'` khi deploy qua curl | Worker là ES module — chuyển sang `addEventListener` (service-worker) hoặc dùng `wrangler deploy` |

## Analytics khi không có Zone

Account chỉ có Workers/Pages, **không có domain** → KHÔNG xem được country traffic qua GraphQL (`workersInvocationsAdaptive` không có `clientCountryName`). Giải pháp: log IP bằng header `CF-Connecting-IP` / `CF-IPCountry` trong response worker. Chi tiết: `references/analytics-ip-logging.md`.

## Commands nhanh
```bash
npx wrangler whoami        # Kiểm tra config  
npx wrangler dev           # Dev local
npx wrangler deploy        # Deploy
npx wrangler tail          # Log realtime
npx wrangler list          # List workers
```

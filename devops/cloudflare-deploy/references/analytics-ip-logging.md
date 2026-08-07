# Analytics & IP Logging khi KHÔNG có Zone (workers.dev only)

Kinh nghiệm thực tế từ account chỉ có Workers/Pages, **0 zone (domain)**.

## Vấn đề: không xem được quốc gia traffic

- `workersInvocationsAdaptive` KHÔNG có dimension `clientCountryName` / `coloRegion` — chỉ có `scriptName`, `status`, `type`.
- `httpRequests1mGroups` (có `clientCountryName`) chỉ hoạt động khi account có **zone** gắn vào.
- Kết quả: account không zone → **không có geographic analytics** qua GraphQL.

## Giải pháp: log IP bằng response headers

Thêm vào worker (service-worker format) — mỗi request tự kèm client info:

```js
const clientIP = request.headers.get('CF-Connecting-IP') || 'unknown';
const clientCountry = request.headers.get('CF-IPCountry') || 'unknown';

const headers = {
  'content-type': 'application/json; charset=utf-8',
  'x-cf-ip': clientIP,
  'x-cf-country': clientCountry,
};

// Endpoint kiểm tra nhanh
if (url.pathname === '/stats') {
  return new Response(JSON.stringify({
    client: { ip: clientIP, country: clientCountry, time: new Date().toISOString() }
  }, null, 2), { headers });
}
```

Lưu log bền: ghi vào R2 bucket mỗi request (cần bật R2 + binding) — tốt hơn header vì header chỉ hiện khi tự gọi test.

## workers.dev subdomain là PUBLIC — bot tự quét

`https://<worker>.<account-subdomain>.workers.dev` mở cho mọi người, **không cần public riêng**. User thấy traffic lạ (Mỹ/Hàn/Hà Lan/Pháp hit ~700 req/7 ngày cho worker tên chung "forex") dù chưa share link — do:
- Bot/crawler quét hàng loạt `*.workers.dev` tự động
- Tên worker phổ biến ("forex", "api", "proxy") dễ bị đoán
- Nếu URL từng xuất hiện ở bất kỳ đâu public → bị index

Giải pháp nếu muốn chặn: API key trong header/query, allowlist IP, rate limit, hoặc tắt workers.dev dùng custom domain. Traffic nhỏ (<1MB/ngày) thì kệ, không tốn gì.

## Dashboard analytics trực tiếp

`https://dash.cloudflare.com/<ACCOUNT_ID>/analytics` — bảng country/bandwidth theo worker (không cần token).

## Deploy Worker qua REST API — PITFALLS

### Service Worker format (addEventListener) — dễ nhất
```bash
curl -s -X PUT "https://api.cloudflare.com/client/v4/accounts/$ACCT/workers/scripts/$NAME" \
  -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $KEY" \
  -H "Content-Type: application/javascript" \
  --data-binary @worker.js
```
- Code phải dùng `addEventListener('fetch', ...)`, **KHÔNG** được `export default` (lỗi `Unexpected token 'export'`).

### ES Module format (export default) — multipart khó
- Cần multipart gồm `metadata` (`{"main_module":"worker.js"}`) + part code với `Content-Type: application/javascript+module`.
- Hay dính lỗi `No such module: worker.js` — dù đúng format vẫn fail khó hiểu.
- **Kết luận:** đừng deploy ES module qua curl. Chuyển sang service-worker format hoặc dùng `wrangler deploy`.

### Download worker code trả về multipart
`GET /accounts/$ACCT/workers/scripts/$NAME` trả về **multipart form** (worker.js + wrangler.toml + package.json), không phải JSON. Muốn sửa code:
1. Download file
2. Tách phần `worker.js` (split theo boundary, giữa `name="worker.js"` và `\n--` kế tiếp)
3. Sửa → deploy lại

### Xóa worker
```bash
curl -s -X DELETE "https://api.cloudflare.com/client/v4/accounts/$ACCT/workers/scripts/$NAME" \
  -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $KEY"
# HTTP 200 = OK
```

## GraphQL gotchas
- Filter thời gian: `datetime_geq` với ISO8601 đầy đủ `2026-07-23T00:00:00Z` (dùng `datetime_gt` thiếu timezone → lỗi "not an iso8601 time").
- KHÔNG orderBy theo `datetime` trong `workersInvocationsAdaptive` (lỗi "cannot order by datetime").
- Payload JSON dài dễ vỡ do shell quoting — viết ra file rồi `-d @file.json`.

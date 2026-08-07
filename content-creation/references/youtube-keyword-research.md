# QUY TRÌNH PHÂN TÍCH KEY (NGHIÊN CỨU TỪ KHÓA YOUTUBE)

## MỤC TIÊU
Tìm ra chủ đề + từ khóa có khả năng lên view cao, ít cạnh tranh, phù hợp khả năng sản xuất.

## Bước 1: Xác định ngách
- Mình thích gì? Có hiểu biết không?
- Có thể duy trì lâu dài không?
- Phù hợp tài chính + thời gian không?

## Bước 2: Tìm kênh tham chiếu
- **Nhiều view nhưng ít sub** (<100K)
- Video mới trong năm 2025-2026 có view tốt
- Format đơn giản, dễ làm lại

## Bước 3: Tìm Format Win
> Không copy trực tiếp! Lấy format từ ngách A → áp dụng sang B

| Format gốc (Ngách A) | Áp dụng (Ngách B) |
|---|---|
| "Hướng dẫn edit CapCut" | "Hướng dẫn [kỹ năng] cho người mới" |
| "Review điện thoại" | "Review [sản phẩm ngách]" |
| "10 điều không nên làm" | "10 [chủ đề] bạn cần biết" |

## Bước 4: Phân tích từ khóa
- **YouTube Search Suggest** — gõ thử trên thanh tìm kiếm
- **Google Trends** — xu hướng theo thời gian
- **Claude/DeepSeek** — gợi ý từ khóa

### Prompt phân tích key
```
Tôi đang nghiên cứu từ khóa cho kênh YouTube về [CHỦ ĐỀ].

Hãy đưa ra:
1. TOP 20 từ khóa chính (head keywords)
2. TOP 30 từ khóa dài (long-tail)
3. Các câu hỏi phổ biến
4. Gợi ý tiêu đề video viral

Với mỗi từ khóa, đánh giá:
- Mức độ cạnh tranh (Cao/TB/Thấp)
- Format video phù hợp
```

## Bước 5: Validate ý tưởng
Search từ khóa trên YouTube:
- Top đầu <50K view + kênh nhỏ → ✅ Cơ hội
- Top đầu 50K-200K → ⚠️ Cạnh tranh vừa
- Top đầu >200K + kênh lớn → ❌ Cạnh tranh cao

## Bước 6: Chốt chủ đề
- [ ] Có ít nhất 10 ý tưởng video
- [ ] Có ít nhất 3 kênh tham chiếu thành công
- [ ] Format đã kiểm chứng ở ngách khác
- [ ] Có đủ tài nguyên để làm
- [ ] Có thể duy trì 1-2 video/tuần

## Bước 7: Đánh giá kết quả
| Sau 10 video | Sau 20 video |
|---|---|
| Không impressions → sai chủ đề, đổi | Vẫn không impressions → bỏ |
| CTR thấp → tối ưu thumbnail | Có tín hiệu → tập trung + tăng tần suất |

## Prompt mẫu (DeepSeek/Claude)
### Tìm ý tưởng từ format win
```
Tôi làm kênh [CHỦ ĐỀ]. Format đang hot từ ngách [A] là [FORMAT].
Áp dụng format này sang ngách của tôi:
1. 5 ý tưởng video cụ thể
2. Tiêu đề hấp dẫn cho mỗi ý tưởng
3. Cách tạo khác biệt
```
### Tìm keyword cluster
```
Tôi cần keyword cluster cho kênh [CHỦ ĐỀ]:
- 1 từ khóa chính (pillar)
- 10-15 từ khóa liên quan (cluster)
- Mỗi từ khóa kèm format video gợi ý
```

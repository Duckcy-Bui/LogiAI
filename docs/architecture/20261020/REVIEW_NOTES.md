# Đối chiếu phương án kiến trúc

Nguồn: st-lead GPT-6 Astra high, tác vụ `3aac2659-72ab-45b7-9c05-428f670e7167` trên VPS, HANDOFF/accepted=false. [Bản gốc](evidence/lead-architecture-handoff.json) và [receipt](evidence/lead-architecture-receipt.json) được giữ nguyên. Lead nhận v0.2 và hai quyết định mới; không đọc/review v0.3. Điều phối viên đã đối chiếu bản xuất với v0.3, không chuyển kết quả này thành nghiệm thu.

## Hai quyết định đã áp dụng

- D-002: lịch sử browser, không cần account/sync/server history cho MVP.
- D-003: mô tả thiếu dữ kiện cần thiết trả câu hỏi trước, candidates rỗng; tra mã vẫn trực tiếp. Đủ dữ kiện không bảo đảm một mã hoặc kết luận đúng.

## Hiệu chỉnh và phần contract cần thống nhất

| Mục | Xử lý |
|---|---|
| Namespace lookup | Bản gốc dùng POST /lookups; bản xuất sửa thành POST /v0.1/lookups theo namespace SRS. Không đổi revision API chỉ vì tài liệu lên v0.3 |
| Exact-code result | Lead đề xuất exactMatches riêng và candidates=[] cho mode=code; SRS v0.3 dùng envelope candidates tổng quát. Đây là mở rộng đề xuất, cần thống nhất contract nội bộ trước code, chưa tự đổi tên trường SRS |
| Unsupported/conflict states | UNSUPPORTED_INPUT mới, cùng cách ưu tiên CONFLICT và ẩn ứng viên mâu thuẫn, là phương án kỹ thuật; không suy thành quyết định của chủ dự án về định dạng/cấp mã hoặc mọi tình huống mâu thuẫn |
| Lát cắt 8 chữ số | Dùng làm cách chia việc thử nghiệm từ nguồn hiện có, không tự giới hạn toàn bộ đầu vào MVP hoặc yêu cầu chủ dự án phê duyệt lại từng bước kỹ thuật thường lệ |

| Không lộ HS khi hỏi | Bỏ mã HS khỏi reason/limitations của ví dụ NEEDS_INFORMATION và thêm invariant không lộ mã qua trường response công khai khác; candidates=[] riêng lẻ là chưa đủ |
| Lịch sử sau reload | Bổ sung kiểm chứng reload và đóng/mở lại cùng browser/profile/origin khi dữ liệu còn tồn tại theo AC-35, chưa đặt retention |

## Giới hạn

Framework, package/version và provider AI website chưa được lựa chọn trong bàn giao này. Cơ chế lưu browser và context stateless là đề xuất kiến trúc. Tài khoản dev CLI không trở thành quyền sử dụng AI cho website. Worker vẫn prompt-only, chưa thực thi code web. Không có kết quả runtime/QA/Security hoặc quyền push/deploy phát sinh từ các tài liệu này.

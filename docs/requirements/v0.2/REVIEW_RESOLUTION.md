# Xử lý review v0.1 và thay đổi v0.2

Bản gốc PO/BA v0.1 được giữ nguyên ở thư mục ba-srs-v01-20261020. v0.2 là bản hiệu chỉnh của điều phối viên, chưa được chủ dự án nghiệm thu. [Review Lead gốc](evidence/lead-review-v01.json) có status REVIEW_ONLY_NOT_ACCEPTANCE, receipt accepted=false. Lead chỉ nhận text/metadata mẫu qua prompt trong lượt đó; các bằng chứng bổ sung dưới đây không được giả nhận là đã có trong prompt review ban đầu.

| Mục | Xử lý tại v0.2 | Trạng thái |
|---|---|---|
| L-01: metadata/hash/trang chưa có bằng chứng độc lập trong prompt Lead | Bổ sung source-locations.json, manifest và vị trí trích PDF; kiểm tra lại ba hash, bytes, pdfinfo và footer. Giữ các số đã có bằng chứng, không xóa metadata đúng chỉ do prompt review thiếu | Đã bổ sung bằng chứng; không mở rộng thành đọc toàn PDF |
| L-02: DOCX-L và ghi chú/hợp đồng khó truy vết | Có bảng 24 ID gắn nguyên văn/XML; thay hợp đồng chưa được duyệt bằng nhãn ĐỀ XUẤT trong trace; đóng gói image2/image7 và xem lại trực tiếp | Đã chỉnh nguồn/nhãn, ảnh xác thực mẫu UI cũ |
| L-03: effectiveDateRaw có nguy cơ suy từ vị trí ô | Dùng sourceDateRaw + dateKind; M/P/S có nhãn nguồn hiệu lực, CC không có nhãn và để unknown/effectiveDateRaw=null; thêm AC-28 | Đã chỉnh contract và giới hạn xác minh |
| R-01: Q-09/AC-31 nhầm toàn văn chưa được cung cấp | Toàn PDF đã có; đã đọc thêm 5513. Q-09 chỉ hỏi phạm vi/cung cấp SEN; việc truy thêm chú giải thuộc team | Đã sửa, không yêu cầu người dùng gửi lại PDF |
| R-02: mã lặp và mã raw bất thường từ kiểm kê toàn BT2026 | Thêm BR-13/BR-14, AC-33/AC-34, sourceRecordId/sourceRecords; giữ Chương 98 theo dòng và không pad bốn mã 7 số + NBSP | Đã bổ sung đề xuất, cần duyệt quy tắc sản phẩm |
| R-03: backlog chặn cả chuẩn bị nguồn khi Q chưa trả lời | BL-03 nhận kiểm kê đã xong và cho tiếp tục đề xuất fixture/truy chú giải, quyết định chỉ chặn phần phụ thuộc | Đã sửa phụ thuộc |

Không đổi API URI /v0.1 chỉ vì revision tài liệu lên v0.2. Không sửa bản gốc DOCX/Excel/PDF, không ghi đè model handoff, không chuyển trạng thái HANDOFF thành ACCEPTED. Chưa bắt đầu code web, chưa có kết quả QA/Security cho implementation.

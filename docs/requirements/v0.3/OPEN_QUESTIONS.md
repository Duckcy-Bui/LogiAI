# LogiAI — Câu hỏi mở v0.3

BẢN NHÁP — CHƯA NGHIỆM THU. Ngày 20/10/2026 chủ dự án chốt hẹp: “lưu trên trình duyệt trước đã, hỏi bổ sung trước đã”; xem [bằng chứng quyết định](user-decisions-20261020.json). Q-02/Q-04/Q-12 chỉ PARTIALLY_RESOLVED: phần đã chốt không phải câu hỏi lại; phần còn mở tiếp tục là phụ thuộc. Các phương án ngoài quyết định là ĐỀ XUẤT.

| Q-id | Câu hỏi/phần còn mở | Ảnh hưởng/blocker còn lại | Phương án đề xuất chưa duyệt | Người trả lời | Trạng thái và phản hồi |
|---|---|---|---|---|---|
| Q-01 | Xác nhận 56142300 tại DOCX-L021 là sai khác gì và cách đính chính? | Chặn đóng bất nhất nguồn | Dùng 55142300 cho fixture đã có chứng cứ; giữ nguyên bản gốc và nhật ký đính chính | Chủ dự án | OPEN |
| Q-02 | Bộ tiêu chí đủ dữ kiện/câu hỏi trọng yếu là gì; xử lý mâu thuẫn ra sao, có được tiếp tục khi chưa giải quyết không; khi đủ thì số lượng, phân trang/topK và xếp hạng ứng viên thế nào? | Chặn nghiệm thu các chi tiết luồng mô tả; không chặn ghi nhận quyết định hỏi trước | Hỏi đúng thuộc tính thiếu; chưa đặt số lượng, xếp hạng hoặc nhánh cho mâu thuẫn | Chủ dự án + chuyên gia | PARTIALLY_RESOLVED — Đã chốt hỏi bổ sung trước khi hiện ứng viên khi thiếu dữ kiện cần thiết; exact-code vẫn trực tiếp. Không hiện ứng viên thiếu dữ kiện như đề xuất v0.2 |
| Q-03 | Ai nghiệm thu gói điểm khớp gồm tiêu chí, công thức/thang/ngưỡng, bộ mẫu và cách trình bày? | Chặn phần trăm tại FR-06 | st-ai đề xuất phương án; chuyên gia duyệt bộ mẫu/ý nghĩa; chủ dự án duyệt kết quả, không phải tự thiết kế thuật toán | Chủ dự án + chuyên gia | OPEN |
| Q-04 | Chính sách truy cập/bảo vệ/mã hóa lịch sử trên browser dùng chung, thời hạn giữ, xác nhận/xóa vật lý và cơ chế lưu browser được duyệt thế nào? | Chặn các quyết định chính sách/thiết kế còn thiếu và gate Security; nơi lưu MVP đã chốt | Chưa chọn IndexedDB/localStorage hoặc công nghệ khác; không tự thêm tài khoản/server history | Chủ dự án; team đề xuất cơ chế và Security review | PARTIALLY_RESOLVED — Đã chốt lưu tại trình duyệt hiện tại; MVP chưa cần tài khoản/đồng bộ thiết bị. Chưa chốt quyền, mã hóa, thời hạn hoặc cơ chế lưu |
| Q-05 | Chấp nhận định dạng HS nào, và tra mã nhóm 4/6 số trả kết quả cấp nào? | Chặn contract đầu vào | Giữ chuỗi, cho chuẩn hóa dấu chấm; không pad hoặc gán thuế mã hàng | Chủ dự án + chuyên gia | OPEN |
| Q-06 | Duyệt cấu trúc mô tả kế thừa và ý nghĩa đơn vị kg/m/m2 thế nào? | Ảnh hưởng khối 1 | Hiện chuỗi kế thừa có nguồn; giữ đơn vị raw tới khi được giải thích | Chuyên gia | OPEN |
| Q-07 | Thuế có điều kiện/tuyệt đối cần dữ kiện giao dịch gì; mapping văn bản/ngày còn thiếu, đặc biệt ý nghĩa CC8565, được xác nhận ra sao? | Chặn kết luận mức thuế áp dụng | Hiện raw và tình trạng điều kiện; không tự chọn VAT/FTA | Chuyên gia | OPEN |
| Q-08 | Ai xác minh hiệu lực pháp lý và dòng/phạm vi phụ lục cho từng trường hợp? | Chặn tuyên bố áp dụng hiện hành | Tách thông tin snapshot với xác nhận áp dụng; không suy từ hai số chương | Chủ dự án + chuyên gia | OPEN |
| Q-09 | SEN có thuộc phạm vi MVP không; nếu có, khi nào cung cấp và ai xác nhận phạm vi sử dụng? | Chặn nghiệm thu phần cần SEN; không chặn kiểm kê ba bản gốc đã có | Toàn văn PDF đã có; team tự đọc và truy tiếp dẫn chiếu, không yêu cầu gửi lại 5513 | Chủ dự án + chuyên gia | OPEN |
| Q-10 | Ai quản lý cập nhật snapshot, phiên bản nguồn và rà soát thay đổi? | Chặn cơ chế cập nhật production | Phiên bản bất biến; cập nhật có phê duyệt và không ghi đè lịch sử | Chủ dự án | OPEN |
| Q-11 | Tiêu chí đo hiệu năng, tải, chất lượng, chi phí và bảo mật cần nghiệm thu là gì? | Chặn gate vận hành | Đo trên fixture/tải được duyệt rồi chốt ngưỡng; không tự đặt SLA | Chủ dự án + chuyên gia | OPEN |
| Q-12 | Trong lịch sử browser, xem lại có giữ snapshot cũ; tra lại, nháp, lỗi và kết quả NEEDS_INFORMATION có được lưu không, với nội dung nào? | Chặn chi tiết contract bản lưu; không chặn quyết định nơi lưu browser | Đề xuất xem lại bản cũ, tra lại có phiên bản mới; nháp/lỗi/kết quả thiếu vẫn TBD | Chủ dự án | PARTIALLY_RESOLVED — Nơi lưu lịch sử là browser hiện tại; chưa chốt loại/nội dung bản lưu, phiên bản kết quả và lưu nháp/lỗi |
| Q-13 | Duyệt phạm vi hai khối, vị trí căn cứ và người ký các gate trước production? | Chặn nghiệm thu phạm vi/phát hành | Giữ ngoài MVP khối 3, upload, quản trị, thanh toán; tài khoản/đồng bộ chưa cần theo quyết định mới; chủ dự án duyệt cuối | Chủ dự án | OPEN |

## Việc nội bộ tiếp tục được ngay

- Đã hoàn tất kiểm kê toàn BT2026 và đọc bổ sung 5513; không cần chủ dự án gửi lại PDF/workbook. v0.3 không tuyên bố đã đọc thêm nguồn mới.
- st-data đề xuất định danh dòng/nhánh cho mã Chương 98 bị lặp; st-qa chuẩn bị fixture giữ raw, mã lỗi, thuế phức hợp, reload lịch sử browser và gate hỏi bổ sung. Các bất thường nguồn ở SRS mục 8 và bt2026-inventory.json.
- st-ai truy tiếp Chú giải 2/Phần XI và các dẫn chiếu, đề xuất tiêu chí đủ dữ kiện/câu hỏi cùng bộ mẫu cho chuyên gia review.
- Có thể soạn contract stateless do client mang context và phương án lưu browser; không coi đề xuất là quyết định, chưa bắt đầu code phần còn thiếu contract được chấp thuận.

Ưu tiên phần còn mở: Q-02/Q-03 (đủ dữ kiện, mâu thuẫn, số lượng/xếp hạng và điểm), Q-04/Q-12 (chính sách/cơ chế lưu browser, nội dung lịch sử), Q-05 (định dạng/cấp HS). Việc có hai quyết định mới không đồng nghĩa chủ dự án đã nghiệm thu toàn bộ SRS. Hiệu lực và điều kiện thuế vẫn cần chuyên gia xác minh trước kết luận áp dụng cho giao dịch.

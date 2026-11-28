# LogiAI — Câu hỏi mở v0.2

BẢN NHÁP — CHƯA NGHIỆM THU. Các mặc định dưới đây là ĐỀ XUẤT, không thay thế quyết định. Cột Phản hồi để trống.

| Q-id | Câu hỏi | Ảnh hưởng/blocker | Mặc định đề xuất | Người trả lời | Phản hồi |
|---|---|---|---|---|---|
| Q-01 | Xác nhận 56142300 tại DOCX-L021 là sai khác gì và cách đính chính? | Chặn đóng bất nhất nguồn | Dùng 55142300 cho fixture đã có chứng cứ; giữ nguyên bản gốc và nhật ký đính chính | Chủ dự án | |
| Q-02 | Khi thiếu dữ kiện, hỏi bổ sung lúc nào, trả bao nhiêu ứng viên và sắp thứ tự ra sao? | Chặn nghiệm thu luồng mô tả | Hiện ứng viên có lý do và câu hỏi trọng yếu; chưa đặt số cố định | Chủ dự án + chuyên gia | |
| Q-03 | Ai nghiệm thu gói điểm khớp gồm tiêu chí, công thức/thang/ngưỡng, bộ mẫu và cách trình bày? | Chặn phần trăm tại FR-06 | st-ai đề xuất phương án; chuyên gia duyệt bộ mẫu/ý nghĩa; chủ dự án duyệt kết quả, không phải tự thiết kế thuật toán | Chủ dự án + chuyên gia | |
| Q-04 | Định danh và quyền sở hữu phiên theo cách nào; giữ bao lâu, xóa theo cơ chế nào? | Chặn thiết kế lịch sử và gate Security | Chưa giả định đăng nhập; chính sách TBD trước triển khai quyền | Chủ dự án | |
| Q-05 | Chấp nhận định dạng HS nào, và tra mã nhóm 4/6 số trả kết quả cấp nào? | Chặn contract đầu vào | Giữ chuỗi, cho chuẩn hóa dấu chấm; không pad hoặc gán thuế mã hàng | Chủ dự án + chuyên gia | |
| Q-06 | Duyệt cấu trúc mô tả kế thừa và ý nghĩa đơn vị kg/m/m2 thế nào? | Ảnh hưởng khối 1 | Hiện chuỗi kế thừa có nguồn; giữ đơn vị raw tới khi được giải thích | Chuyên gia | |
| Q-07 | Thuế có điều kiện/tuyệt đối cần dữ kiện giao dịch gì; mapping văn bản/ngày còn thiếu, đặc biệt ý nghĩa CC8565, được xác nhận ra sao? | Chặn kết luận mức thuế áp dụng | Hiện raw và tình trạng điều kiện; không tự chọn VAT/FTA | Chuyên gia | |
| Q-08 | Ai xác minh hiệu lực pháp lý và dòng/phạm vi phụ lục cho từng trường hợp? | Chặn tuyên bố áp dụng hiện hành | Tách thông tin snapshot với xác nhận áp dụng; không suy từ hai số chương | Chủ dự án + chuyên gia | |
| Q-09 | SEN có thuộc phạm vi MVP không; nếu có, khi nào cung cấp và ai xác nhận phạm vi sử dụng? | Chặn nghiệm thu phần cần SEN; không chặn kiểm kê ba bản gốc đã có | Toàn văn PDF đã có; team tự đọc và truy tiếp dẫn chiếu, không yêu cầu gửi lại 5513 | Chủ dự án + chuyên gia | |
| Q-10 | Ai quản lý cập nhật snapshot, phiên bản nguồn và rà soát thay đổi? | Chặn cơ chế cập nhật production | Phiên bản bất biến; cập nhật có phê duyệt và không ghi đè lịch sử | Chủ dự án | |
| Q-11 | Tiêu chí đo hiệu năng, tải, chất lượng, chi phí và bảo mật cần nghiệm thu là gì? | Chặn gate vận hành | Đo trên fixture/tải được duyệt rồi chốt ngưỡng; không tự đặt SLA | Chủ dự án + chuyên gia | |
| Q-12 | Xem lại lịch sử có giữ kết quả cũ; tra lại, lỗi và kết quả thiếu có được lưu không? | Chặn contract lịch sử | Xem lại bản cũ; tra lại có phiên bản mới; chính sách lưu lỗi TBD | Chủ dự án | |
| Q-13 | Duyệt phạm vi hai khối, vị trí căn cứ và người ký các gate trước production? | Chặn nghiệm thu phạm vi/phát hành | Giữ ngoài MVP khối 3, upload, tài khoản, quản trị, thanh toán; chủ dự án duyệt cuối | Chủ dự án | |

## Việc nội bộ tiếp tục được ngay

- Đã hoàn tất kiểm kê toàn BT2026 và đọc bổ sung 5513; không cần chủ dự án gửi lại PDF/workbook.
- st-data đề xuất định danh dòng/nhánh cho mã Chương 98 bị lặp; st-qa chuẩn bị fixture giữ raw, mã lỗi và thuế phức hợp. Các bất thường đã liệt kê ở SRS mục 8 và bt2026-inventory.json.
- st-ai truy tiếp Chú giải 2/Phần XI và các dẫn chiếu liên quan trước khi xác nhận giải thích đầy đủ.
- Có thể soạn phương án kỹ thuật/điểm khớp trong lúc chờ phản hồi; chưa tự coi phương án là quyết định hay bắt đầu code chức năng chưa chốt contract.

Ưu tiên phản hồi để chốt thiết kế: Q-02/Q-03 (thiếu dữ kiện và điểm khớp), Q-04/Q-12 (quyền và lịch sử), Q-05 (định dạng/cấp HS). Các câu về hiệu lực và điều kiện thuế cần chuyên gia xác minh trước kết luận áp dụng cho giao dịch.

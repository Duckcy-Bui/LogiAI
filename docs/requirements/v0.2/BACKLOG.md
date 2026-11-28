# LogiAI — Backlog bàn giao v0.2

BẢN NHÁP — CHƯA NGHIỆM THU. Đây là kế hoạch ĐỀ XUẤT; một tác vụ chạy mỗi lần. Tác vụ sau chỉ bắt đầu khi đầu ra phụ thuộc đã được rà soát. Không có kết quả PASS về thiết kế, runtime, bảo mật hay nghiệm thu trong lần bàn giao này.

## Phân vai

st-lead điều phối thứ tự và gate; st-po-ba quản lý yêu cầu, câu hỏi và trace; st-data quản lý nguồn, mapping và fixture; st-ai xây so khớp/giải thích; st-backend xử lý API, phiên và lưu dữ liệu; st-frontend trình bày hai khối và trạng thái; st-qa kiểm thử; st-security rà soát quyền và bảo vệ dữ liệu. Chủ dự án phê duyệt cuối; chuyên gia xác nhận nội dung HS/thuế. Phân vai này không đồng nghĩa đã giao hoặc thực hiện công việc.

## Thứ tự thực hiện

| Tác vụ/mốc | Chủ trì | Bàn giao và tiêu chí done dự kiến | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| BL-01 / M0 | st-po-ba | Năm tài liệu v0.2 có ID khớp, kèm xử lý review và bằng chứng nguồn; chủ dự án rà soát | Bản v0.1 PO/BA và review Lead đã HANDOFF | DRAFT_REQUIRES_OWNER_REVIEW |
| BL-02 / M0 | st-lead | Sổ quyết định Q-01–Q-13 có người duyệt; đánh dấu rõ blocker từng phần; không lấy im lặng làm chấp thuận | BL-01 | NOT_STARTED |
| BL-03 / M1 | st-data | Hoàn thiện fixture contract từ kiểm kê đã có: 33 thuế, raw/null/0, mã lặp/lỗi, provenance, kế thừa, phiên bản; đánh dấu nguồn thực/giả lập và phần cần duyệt | BL-01; quyết định BL-02 chỉ chặn phần liên quan | INVENTORY_DONE_CONTRACT_PENDING |
| BL-04 / M1 | st-qa | Rà soát AC và oracle chuyên gia; đủ ca 170/180/85/100%, thiếu 35%, kiểu dệt, typo, mã và lịch sử; chưa ghi kết quả chạy | BL-03 | NOT_STARTED |
| BL-05 / M2 | st-security | Thiết kế định danh, quyền phiên, xóa/lưu giữ và tiêu chí kiểm tra được duyệt; không tự thêm hệ thống tài khoản | BL-04; Q-04 | NOT_STARTED |
| BL-06 / M2 | st-ai | Thiết kế rồi triển khai so khớp theo contract; tách khớp/thiếu/mâu thuẫn; gói điểm được chuyên gia/chủ dự án duyệt trước nghiệm thu phần trăm | BL-05; Q-02; Q-03 | NOT_STARTED |
| BL-07 / M3 | st-backend | API và lưu phiên đúng contract; mapping thuế/provenance giữ nguyên; có bằng chứng kiểm tra tích hợp và xử lý lỗi | BL-06; Q-05; Q-12 | NOT_STARTED |
| BL-08 / M3 | st-frontend | Hai luồng, hai khối và lịch sử tích hợp; hiển thị thiếu/mâu thuẫn/null/điều kiện; loại bỏ mẫu giải thích sai | BL-07 | NOT_STARTED |
| BL-09 / M4 | st-qa | Chạy AC trên phiên bản xác định, ghi actual/expected, lỗi và kiểm tra lại; đo vận hành theo chỉ tiêu được duyệt | BL-08; Q-11 | NOT_STARTED |
| BL-10 / M4 | st-security | Kiểm tra triển khai theo chính sách đã duyệt; bằng chứng, phát hiện và xử lý được ghi nhận | BL-09 | NOT_STARTED |
| BL-11 / M5 | st-lead | Tập hợp hồ sơ PO/QA/Security, giới hạn nguồn và quyết định pháp lý; trình chủ dự án phê duyệt production | BL-10; các blocker nghiệm thu đã xử lý | NOT_STARTED |

## Gate và điều kiện bàn giao

Việc nội bộ chuẩn bị nguồn, truy chú giải và đề xuất contract/fixture có thể tiếp tục trong khi chờ quyết định. Không cần chờ tất cả Q-01–Q-13 để kiểm kê nguồn. Gate PO: BA/SRS, phạm vi, hành vi thiếu dữ kiện và fixture contract của phần được triển khai phải được chấp thuận trước code. Gate QA: có thực thi và bằng chứng đạt tiêu chí đã duyệt; tài liệu thiết kế không thay kết quả chạy. Gate Security: thiết kế và kiểm tra triển khai có kết luận được người phụ trách chấp thuận.

Trước production phải có quyết định của chủ dự án, sau các gate PO/QA/Security. Phần trăm khớp chưa được duyệt, quyền phiên chưa rõ hoặc căn cứ áp dụng chưa được xác minh phải được ghi thành blocker/giới hạn đúng phạm vi; không tự chuyển thành hoàn thành. Bản bàn giao hiện tại chỉ hoàn tất việc soạn nháp để rà soát.

## Bàn giao thực tế ngày 20/10/2026

PO/BA đã chạy trên VPS bằng GPT-6.1 Sol ultra và bàn giao v0.1. Lead GPT-6 Astra high đã review độc lập, không nghiệm thu; điều phối viên xử lý ba finding, bổ sung kiểm kê nguồn và xuất v0.2. AC-01–AC-34 vẫn CHƯA CHẠY vì chưa có implementation web. Queue pilot chỉ chạy prompt, tối đa một worker; backlog không tự biến thành lệnh code hay quyền deploy.

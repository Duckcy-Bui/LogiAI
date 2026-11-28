# LogiAI — Backlog bàn giao v0.3

BẢN NHÁP — CHƯA NGHIỆM THU. Đây là kế hoạch ĐỀ XUẤT; một tác vụ chạy mỗi lần. Tác vụ sau chỉ bắt đầu khi đầu ra phụ thuộc đã được rà soát. Không có kết quả PASS về thiết kế, runtime, bảo mật hay nghiệm thu trong lần bàn giao này.

## Phân vai

st-lead điều phối thứ tự và gate; st-po-ba quản lý yêu cầu, câu hỏi và trace; st-data quản lý nguồn, mapping và fixture; st-ai xây so khớp/giải thích; st-backend xử lý API tra cứu stateless theo đề xuất; st-frontend quản lý lịch sử tại trình duyệt, hai khối và trạng thái; st-qa kiểm thử; st-security rà soát quyền và bảo vệ dữ liệu. Chủ dự án phê duyệt cuối; chuyên gia xác nhận nội dung HS/thuế. Phân vai này không đồng nghĩa đã giao hoặc thực hiện công việc.

## Thứ tự thực hiện

| Tác vụ/mốc | Chủ trì | Bàn giao và tiêu chí done dự kiến | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| BL-01 / M0 | st-po-ba | Bộ tài liệu v0.3 có ID/trace khớp, nguyên văn hai quyết định hẹp, bằng chứng v0.2 nguyên byte và ledger kế thừa; chủ dự án rà soát phần còn mở | Bản v0.2 và quyết định người dùng 20/10/2026 | DRAFT_REQUIRES_OWNER_REVIEW |
| BL-02 / M0 | st-lead | Sổ quyết định Q-01–Q-13 có người duyệt; Q-02/Q-04/Q-12 chỉ giải quyết một phần; đánh dấu blocker còn lại và không hỏi lại hai lựa chọn đã chốt | BL-01 | PARTIAL_OWNER_DECISIONS_RECORDED |
| BL-03 / M1 | st-data | Hoàn thiện fixture contract từ kiểm kê đã có: 33 thuế, raw/null/0, mã lặp/lỗi, provenance, kế thừa, phiên bản; đánh dấu nguồn thực/giả lập và phần cần duyệt | BL-01; quyết định BL-02 chỉ chặn phần liên quan | INVENTORY_DONE_CONTRACT_PENDING |
| BL-04 / M1 | st-qa | Rà soát AC/oracle; đủ ca 170/180/85/100%, thiếu 35%, kiểu dệt, typo, mã; bổ sung reload/mở lại lịch sử local, hỏi tiếp khi vẫn thiếu và exact-code trực tiếp. AC mâu thuẫn giữ phụ thuộc Q-02; chưa ghi kết quả chạy | BL-03 | NOT_STARTED |
| BL-05 / M2 | st-security | Đề xuất chính sách truy cập/bảo vệ/mã hóa, xóa/lưu giữ và cơ chế browser để review; nơi lưu local đã chốt, không tự thêm tài khoản hoặc server history | BL-04; phần Q-04/Q-12 còn mở | NOT_STARTED |
| BL-06 / M2 | st-ai | Đề xuất tiêu chí đủ dữ kiện/câu hỏi và oracle; sau duyệt contract mới triển khai gate NEEDS_INFORMATION với questions thực/candidates rỗng; đủ dữ kiện có thể nhiều ứng viên, tách thiếu/mâu thuẫn. Gói điểm cần duyệt riêng | BL-05; phần Q-02 còn mở; Q-03 | NOT_STARTED |
| BL-07 / M3 | st-backend | Đề xuất rồi triển khai API tra cứu stateless/client-carried context sau duyệt contract; giữ namespace /v0.1, mapping thuế/provenance; không yêu cầu lưu lịch sử server hoặc mặc định API /sessions. Có bằng chứng tích hợp/lỗi | BL-06; Q-05; contract API được duyệt | NOT_STARTED |
| BL-08 / M3 | st-frontend | Hai luồng, hai khối và lịch sử tại browser; lịch sử đã lưu qua reload/mở lại, tạo/xem/xóa không cần tài khoản/đồng bộ. Thiếu dữ kiện thì chỉ hiện câu hỏi cần thiết, chưa hiện HS/khối ứng viên; luồng mã vẫn trực tiếp; giữ null/điều kiện | BL-07; chính sách/cơ chế browser Q-04 và nội dung bản lưu Q-12 được duyệt | NOT_STARTED |
| BL-09 / M4 | st-qa | Chạy AC trên phiên bản xác định, ghi actual/expected, lỗi và kiểm tra lại; đo vận hành theo chỉ tiêu được duyệt | BL-08; Q-11 | NOT_STARTED |
| BL-10 / M4 | st-security | Kiểm tra triển khai theo chính sách đã duyệt; bằng chứng, phát hiện và xử lý được ghi nhận | BL-09 | NOT_STARTED |
| BL-11 / M5 | st-lead | Tập hợp hồ sơ PO/QA/Security, giới hạn nguồn và quyết định pháp lý; trình chủ dự án phê duyệt production | BL-10; các blocker nghiệm thu đã xử lý | NOT_STARTED |

## Gate và điều kiện bàn giao

Việc nội bộ chuẩn bị nguồn, truy chú giải và đề xuất contract/fixture có thể tiếp tục trong khi chờ quyết định. Không cần chờ tất cả Q-01–Q-13 để kiểm kê nguồn. Gate PO: BA/SRS, phạm vi, hành vi thiếu dữ kiện và fixture contract của phần được triển khai phải được chấp thuận trước code. Gate QA: có thực thi và bằng chứng đạt tiêu chí đã duyệt; tài liệu thiết kế không thay kết quả chạy. Gate Security: thiết kế và kiểm tra triển khai có kết luận được người phụ trách chấp thuận.

Trước production phải có quyết định của chủ dự án, sau các gate PO/QA/Security. Phần trăm khớp chưa được duyệt, chi tiết chính sách browser/tiêu chí đủ dữ kiện hoặc xử lý mâu thuẫn chưa rõ, hay căn cứ áp dụng chưa được xác minh phải được ghi thành blocker/giới hạn đúng phạm vi; không tự chuyển thành hoàn thành. Bản bàn giao hiện tại chỉ hoàn tất việc soạn nháp để rà soát.

## Bàn giao thực tế ngày 20/10/2026

PO/BA đã chạy trên VPS bằng GPT-6.1 Sol ultra và bàn giao v0.1. Lead GPT-6 Astra high đã review độc lập, không nghiệm thu; điều phối viên xử lý ba finding, bổ sung kiểm kê nguồn và xuất v0.2. v0.3 ghi nhận hai quyết định hẹp bằng tài liệu; review Lead cũ chỉ review v0.1, chưa review v0.3. AC-01–AC-38 vẫn CHƯA CHẠY vì chưa có implementation web. Queue pilot chỉ chạy prompt, tối đa một worker; backlog không tự biến thành lệnh code hay quyền deploy.

# Sổ quyết định dự án

## D-001 — Repo phát triển

- Ngày: 20/10/2026.
- Quyết định có nguồn: chủ dự án cung cấp `https://github.com/Duckcy-Bui/LogiAI.git` khi được hỏi repo để team bắt đầu code.
- Quan sát: GitHub hiển thị repository empty; Git không có refs/HEAD; repo public, default branch `main`, size 0 tại thời điểm kiểm tra.
- Đã làm: clone riêng và chuẩn bị baseline tài liệu trên nhánh chưa có commit `prepare/startup-baseline`.
- Chưa suy ra: repo có mã web cũ, BA/SRS đã được nghiệm thu, stack đã chốt hoặc được phép push/deploy.

## D-002 — Lịch sử MVP trên trình duyệt

- Ngày: 20/10/2026; chủ dự án: “lưu trên trình duyệt trước đã, hỏi bổ sung trước đã”.
- Đã chốt: lịch sử được lưu trên trình duyệt đang dùng; giai đoạn MVP chưa cần tài khoản hoặc đồng bộ giữa thiết bị.
- Hệ quả: tạo/xem/xóa phiên là chức năng phía trình duyệt; backend lưu lịch sử theo tài khoản không còn là kiến trúc mặc định của MVP. Chọn công nghệ lưu, phiên bản dữ liệu và cách xử lý lỗi lưu là việc thiết kế tiếp theo.
- Chưa chốt: thời hạn lưu, chính sách lưu lần tra lỗi/bản nháp và các chi tiết giữ/xóa dữ liệu ngoài lựa chọn trên. Q-04/Q-12 chỉ được giải quyết một phần.

## D-003 — Hỏi bổ sung trước khi hiện ứng viên HS

- Cùng phản hồi của chủ dự án ngày 20/10/2026: “lưu trên trình duyệt trước đã, hỏi bổ sung trước đã”.
- Đã chốt: với tra bằng mô tả, khi thiếu dữ kiện cần thiết thì hỏi bổ sung trước; chưa hiển thị các mã HS ứng viên trong trạng thái này. Sau khi đủ dữ kiện cần thiết mới chạy bước trả ứng viên, vẫn có thể có nhiều khả năng và giới hạn giải thích.
- Tra bằng mã HS trực tiếp tiếp tục trả thông tin của mã, không bị chuyển sang luồng hỏi mô tả.
- Quyết định này cụ thể hóa/thay đổi nhánh xử lý thiếu thông tin của DOCX-L009. Không tự chốt số câu hỏi, số ứng viên, tiêu chí đủ dữ kiện hoặc công thức điểm khớp; Q-02/Q-03 còn phần cần thiết kế và rà soát.

## Các phần còn chờ

| Mục | Cần quyết định | Công việc bị ảnh hưởng |
|---|---|---|
| Q-04/Q-12 — một phần | Thời hạn lưu, lần tra lỗi/bản nháp, chi tiết giữ/xóa và phiên bản kết quả; lịch sử trên trình duyệt đã chốt ở D-002 | Chi tiết lưu dữ liệu và review Security |
| Q-02 — một phần | Tiêu chí đủ dữ kiện, số/cách hỏi, số và thứ tự ứng viên; thứ tự hỏi trước đã chốt ở D-003 | Contract luồng tra bằng mô tả |
| Q-03 | Phương án điểm khớp và bộ ví dụ do AI đề xuất, người duyệt ý nghĩa/đầu ra | Phần trăm hiển thị và tiêu chí chất lượng |
| Q-05 | Định dạng đầu vào HS và cách xử lý mã nhóm 4/6 số | Contract tra mã và kiểm thử đầu vào |

Danh sách đầy đủ ở [OPEN_QUESTIONS.md](requirements/v0.3/OPEN_QUESTIONS.md). Không suy từ hai quyết định trên rằng toàn bộ BA/SRS, stack hoặc quyền push/deploy đã được duyệt. Các phương án kỹ thuật tiếp tục được soạn để rà soát; quyết định mới không ghi đè bản v0.2.

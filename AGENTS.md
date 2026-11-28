# Hướng dẫn team LogiAI

## Nguồn và trạng thái yêu cầu

- Đọc `README.md`, `docs/DECISIONS.md`, `docs/requirements/v0.3/` và `docs/implementation/EXACT_SLICE_CONTRACT.md` trước khi làm việc. v0.2 được giữ như bản lịch sử.
- Lấy mô tả web trong DOCX làm gốc. Excel là nguồn kết quả biểu thuế; PDF là chú giải hỗ trợ. Giữ nguyên hash, raw và vị trí nguồn khi đối chiếu.
- Phân biệt yêu cầu có nguồn, đề xuất kỹ thuật và quyết định đã được chủ dự án chốt. Chỉ việc cung cấp repo không đồng nghĩa nghiệm thu BA/SRS hoặc chốt các câu hỏi sản phẩm.
- Có thể tiếp tục chuẩn bị nguồn, fixture và phương án thiết kế trong khi câu hỏi còn mở. Phần triển khai phụ thuộc quyết định chưa có phải ghi rõ phụ thuộc đó.
- Giữ phân vai model/effort đã chốt: Lead/AI dùng GPT-6 Astra high; PO/BA dùng GPT-6.1 Sol ultra; Data/Backend/Frontend/QA dùng Claude Opus 5.5 high; Security dùng Claude Opus 5.5 max. Code ứng dụng và tests do Claude viết; Codex điều phối, làm tài liệu, hạ tầng và review. Số agent thường trú/đang làm việc phải theo manifest và tài nguyên thực tế của phiên Herdr.
- Theo yêu cầu migration Herdr ngày 20/10/2026, agent native được đọc và sửa đúng các file được Lead giao, dùng skill Herdr để giao tiếp. Hàng đợi prompt-only cũ được pause, giữ lịch sử và receipts; không chạy song song hai cơ chế giao việc. Giữ receipt, nguồn và SHA-256 cho từng bàn giao. Không xem timeout/stalled là bằng chứng chưa gửi; không tự phát lại công việc chưa rõ kết quả.
- Ứng dụng thử nghiệm phải chạy bằng tài khoản riêng với staging đã review, tách khỏi user giữ đăng nhập CLI. Runtime runner hiện là bản ứng viên, chưa có bằng chứng chạy ứng dụng. Không tự mở endpoint công khai, commit/push hoặc deploy production.

## Dữ liệu và bằng chứng

- HS là chuỗi; giữ số 0 đầu. Không pad mã 4/6 số hoặc mã bất thường thành mã 8 số.
- Không dùng riêng HS làm khóa dòng nguồn; bảo toàn ngữ cảnh dòng trùng, đặc biệt Chương 98.
- Phân biệt null, raw rỗng, số 0 và chuỗi thuế phức hợp. Không tự chọn VAT/FTA, suy đơn vị hoặc khẳng định hiệu lực hiện hành.
- Điểm khớp phải có phương pháp và bộ mẫu được duyệt. Thiếu thuộc tính khác với mâu thuẫn; không biến điểm khớp thành xác suất đúng.
- Kết quả bàn giao, kiểm tra tài liệu và fixture chưa chạy không phải bằng chứng runtime hoặc nghiệm thu sản phẩm.

<!-- codebase-memory-mcp:start -->
## Codebase Knowledge Graph

Prefer codebase-memory-mcp graph tools for code discovery, in this order:

1. `search_graph`
2. `trace_path`
3. `get_code_snippet`
4. `query_graph`
5. `get_architecture`

Use text/file search for string literals, configuration, non-code files, or when graph tools are unavailable or insufficient. Application code is now arriving as reviewed handoffs; graph tools were unavailable in the current session, so use scoped source reads as fallback without claiming the graph is current.
<!-- codebase-memory-mcp:end -->

## Phiên Herdr startup

- Đọc `docs/operations/HERDR_TEAM.md`, skill Herdr đã cài và manifest `/home/startup-agent/team/coordination/manifest.json` trước khi giao tiếp. Kiểm tra `HERDR_ENV=1`; dùng đúng phiên `startup`, agent name/pane ID thực, giữ focus của người dùng.
- Chủ dự án đã yêu cầu các agent giao tiếp/giao việc qua Herdr. Lead giao mục tiêu và tập file được phép sửa; agent ghi ACK, handoff và câu hỏi trong ledger qua `startup-herdrctl`. Gửi native prompt sau khi kiểm tra người nhận đang sẵn sàng. Nếu Lead bận, ghi handoff để timer thông báo sau.
- Tạo việc tiếp theo từ SRS, contract, findings và tiêu chí nghiệm thu còn thiếu. Chỉ chia việc trong phạm vi web LogiAI đã được giao; không tạo vòng hỏi trạng thái vô hạn hoặc giả lập phản hồi của chủ dự án. Câu hỏi sản phẩm chưa chốt phải giữ trạng thái chờ.
- Đối thoại có mã tác vụ và người gửi/nhận. Không trộn lịch sử hàng đợi cũ thành lệnh mới. `HANDOFF` là bàn giao để review; mọi báo cáo phải tách source, fixture, runtime và nghiệm thu.
- Không tự trả lời màn hình approval/login, đổi model/effort, dùng API billing thay subscription, tăng resource cap, khởi động dồn agent, hoặc chạy lại tác vụ có kết quả không rõ. Ghi BLOCKED và báo Lead/PO khi gặp quota/auth/quyền.
- Tập file mặc định: Data quản lý importer/mapping; Backend quản lý API; Frontend quản lý `web/`; QA quản lý `tests/`; PO/BA quản lý tài liệu mới; Lead quản lý điều phối/hạ tầng; AI quản lý thiết kế/evaluation AI theo assignment; Security review và ghi findings. File dùng chung cần một người viết tại một thời điểm. Giữ nguyên requirements v0.2/v0.3 và architecture lịch sử.
- Giữ giới hạn tài khoản không sudo/Docker, không chạy code ứng dụng dưới user chứa đăng nhập CLI. Runtime/staging cần runner riêng đã review; không tự thay bằng `python backend/app.py` hoặc chạy tests ứng dụng trong user này. Không commit/push/publish hoặc tác động production.

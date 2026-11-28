# LogiAI

Web tra cứu mã HS và biểu thuế, phát triển từ đặc tả của chủ dự án.

Repository GitHub được cung cấp ngày 20/10/2026: https://github.com/Duckcy-Bui/LogiAI.git. Khi kiểm tra ban đầu, repo chưa có commit hoặc mã nguồn. Đây là nơi phát triển mới; chưa có mã của website tham khảo để kế thừa.

## Tài liệu đầu vào

- [BA v0.3](docs/requirements/v0.3/BA.md)
- [SRS v0.3](docs/requirements/v0.3/SRS.md)
- [Câu hỏi cần quyết định](docs/requirements/v0.3/OPEN_QUESTIONS.md)
- [Backlog](docs/requirements/v0.3/BACKLOG.md)
- [Bằng chứng nguồn](docs/requirements/v0.3/EVIDENCE.md)
- [Xử lý review](docs/requirements/v0.3/REVIEW_RESOLUTION.md)
- [Sổ quyết định](docs/DECISIONS.md)
- [Việc chuẩn bị tiếp theo](docs/NEXT_TASKS.md)
- [Phương án kiến trúc](docs/architecture/20261020/ARCHITECTURE_PROPOSAL.md)
- [Kế hoạch triển khai](docs/architecture/20261020/IMPLEMENTATION_PLAN.md)
- [Contract lát cắt tra HS trực tiếp](docs/implementation/EXACT_SLICE_CONTRACT.md)

BA/SRS là bản nháp có truy vết, chưa được chủ dự án nghiệm thu. Mô tả trong DOCX là yêu cầu sản phẩm chính; workbook cung cấp biểu thuế và PDF cung cấp chú giải. Các đề xuất API, điểm khớp, quyền phiên và kiến trúc chưa tự trở thành quyết định đã duyệt.

## Phạm vi ban đầu

Hai luồng tra cứu: nhập mã HS hoặc mô tả hàng hóa. Hai khối kết quả đầu: thông tin mã HS kèm giải thích và đủ 33 trường thuế logic với căn cứ đã biết. Chủ dự án đã chốt lưu lịch sử trên trình duyệt cho MVP, chưa cần tài khoản; mô tả thiếu dữ kiện cần thiết sẽ được hỏi bổ sung trước khi hiện ứng viên HS. Tra mã trực tiếp giữ luồng trả thông tin mã. Xem D-002/D-003 trong sổ quyết định.

Giữ chuỗi HS, dữ liệu raw, phân biệt ô trống với số 0, mô tả kế thừa và vị trí nguồn. Dòng mã lặp hoặc bất thường phải được giữ dấu vết, không tự gộp hoặc sửa mã. Những phần này được mô tả trong SRS.

## Trạng thái phát triển

Snapshot **20/10/2026 06:30:22 UTC (13:30:22 Asia/Bangkok), pre-sync** theo receipt/report cục bộ; trạng thái sau thời điểm này cần đọc bằng chứng mới.

Đã mở vòng code đầu trên nhánh `prepare/startup-baseline`, nhánh chưa có commit. Stack thử nghiệm là Python/FastAPI, SQLite và HTML/CSS/JavaScript thuần; lịch sử dùng IndexedDB trên trình duyệt. [Contract triển khai](docs/implementation/EXACT_SLICE_CONTRACT.md) ghi rõ các lựa chọn kỹ thuật của lát cắt này, không thay thế nghiệm thu toàn bộ SRS.

Working tree cục bộ có **10 file mã/test** và `requirements.in`; cả bảy Claude fix jobs đã HANDOFF và source-applied: Data `3834...`, API `10df...` + `f87e...`, Frontend `36aa...` + `d7f...` + `f13a30ca-8e77-4f34-b915-3279ded06a2a`, QA `27e...`. [Danh mục công việc](docs/NEXT_TASKS.md) dẫn đủ ID và review chains. Lead/PO đã HANDOFF tài liệu; Data/Backend/Frontend/QA đã HANDOFF nguồn, chưa nghiệm thu runtime. AI chưa được giao việc trong slice; tám cấu hình model/effort chính giữ nguyên.

Queue cuối snapshot: paused=false, 14 HANDOFF / 4 FAILED / 3 NEEDS_REVIEW, 0 RUNNING / 0 READY, không provider holds; code chưa mirror sang clone VPS.

Security đang chờ người dùng chọn model/effort cho small review, chưa có approved verdict. Full Max `887a...` dừng thủ công sau 128.000 thinking tokens, không có verdict; narrow Max `1ebc7885-b912-4be9-a518-c39ecf53941a` chạm cap 64.000 tokens và về NEEDS_REVIEW sau 619,1 giây, không timeout/quota. Không tự đổi cấu hình hoặc replay hai lần này.

Resource/output policy đã **INSTALLED**, queue pin `3e776293b76e9f484654d329833e5ad854a92b87543c97a41633487127538db2`, **51/51 queue/status tests PASS trên VPS**; đây không phải test app. Model worker vẫn tối đa một, thường 900/920 giây runtime/supervisor, Max 1.800/1.820 giây, dispatcher 1.940 giây. Runner pin `90e45b7899c3a4eb36968bf1fcfce578141102111317ddf356a402b6f18473cc`; công cụ 16/17/19/21 mới chuẩn bị, chưa cài/chạy.

UI mock mới nhất hoàn tất 06:25:49 UTC: [**30 PASS / 0 FAIL / 30 checks**, 31 mocked lookups](../output/team-agent-startup/vps-bootstrap-20261020/browser-qa/postfix-prep-20261020/run-2026-10-20T06-25-41-972Z/postfix-ui-report.json), pin `web/app.js=47fcb3273c57295b05803284a64e0d16102420524050317596598387b99c7b47`, `web/history.js=48b393249e2472520dde3a5980a08ce000caf8f58003a756297b9940567fafef`. Report 28 PASS/1 FAIL trước fix `f13...` được giữ làm lịch sử. Advisory OK issues chưa hiện; API hiện trả OK issues=[] nên không chặn ca hiện tại. Bảy PNG đã được review trực quan; browser/server fixture đã đóng. Không chạy backend/import hoặc chứng minh E2E. Python app, backend tests, import workbook thật, runtime preview và production vẫn **UNRUN**; chưa có URL preview được kiểm chứng.

`backend/app.py` pin `c095cd7d66a2629684a9e396f3841a55a06ebc4d3d80095bbba77f5020d1b71f`. Script 21 dự kiến kiểm toàn 12.004 records/396.132 raw-tax pairs và có 26 fixture checks chuẩn bị; chưa có dataset proof.

Lát cắt đầu triển khai tra mã chính xác, mô tả kế thừa, 33 trường thuế raw và lịch sử trên trình duyệt; tra mô tả/AI để sau. Clone repo trên VPS vẫn ở bản sync **54 file tài liệu lúc 03:57:59 UTC**, chưa sync code mới. Repo chưa commit/push/publish. Các quan sát trên được ghi ở [gói vận hành](../output/team-agent-startup/vps-bootstrap-20261020/README.md).

Ba tài liệu gốc được giữ ngoài repo, có manifest và SHA-256 trong bộ bằng chứng. Không cần đưa toàn bộ workbook/PDF gốc vào Git để bắt đầu thiết kế.

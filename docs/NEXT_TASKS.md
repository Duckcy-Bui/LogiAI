<!-- CURRENT-HERDR-MIGRATION:BEGIN -->
## Trạng thái Herdr đang vận hành — 2026-10-20T08:45:15.611653+00:00

**Nội dung sau thông báo này là snapshot lịch sử; dùng trạng thái mới và receipts hiện tại để vận hành.**

- Herdr0.9.5, skill và hooks đã cài trên VPS; tám phiên native đã mở và xác minh đúng UUID/model/effort trong bốn tab. Snapshot `2026-10-20T08:42:19.804274+00:00`: PO/BA, AI, QA và Security đang working; Lead chờ handoff, Data/Backend/Frontend sẵn sàng nhận việc phụ thuộc.
- Team dùng giới hạn chung high2304MiB/max2560MiB, CPU150%, Tasks768. Cho phép tám CLI thường trú, admission mỗi lượt resume kiểm service<2200MiB và RAM khả dụng≥700MiB. Cấu hình parent slice đã sửa tại nguồn và kiểm tra lại sau daemon-reload. Không khởi động lại Herdr hoặc dịch vụ sản xuất.
- **79/79 tests hạ tầng PASS trên VPS** (mocks); native Lead→Backend→Lead và Lead→PO/BA→HANDOFF→Lead PASS. Wake timer đã bật, tự chuyển sự kiện mới cho Lead; Lead xác nhận đúng ba hash handoff. Khi không có sự kiện, `wake` trả `NO_NEW_EVENTS`, không gọi model.
- `startup-herdr.service` và `startup-herdr-wake.timer` enabled/active. Dispatcher cũ disabled/inactive; queue cũ paused, giữ nguyên DB/receipts và không replay. Đóng client/SSH vẫn giữ phiên chạy; sau VPS reboot hoặc server crash cần operator khôi phục và kiểm tra Lead đã pin. Chưa có kiểm chứng chạy xuyên đêm.
- Clone VPS có69 file đã đối chiếu hash;49 file requirements/architecture lịch sử giữ nguyên. Protocol và ops docs đã cập nhật riêng bằng CAS (receipt64). Header trạng thái mới nhất của NEXT_TASKS chỉ cập nhật local, chưa sync lại khi bốn review đang pin đầu vào; không thay input đang được review. Không thay mã ứng dụng trong migration, commit/push hoặc deploy production.
- Bốn công việc thực đang xử lý song song: Security Max review nguồn runner; PO/BA lập tiêu chí còn thiếu/câu hỏi; QA lập kế hoạch runtime; AI đề xuất clarification. **App/backend tests, import Excel thật và API/browser thật còn UNRUN; chưa có nghiệm thu Security hoặc sản phẩm.**
- Audit cuối:6 container healthy,5 service hiện có active, không OOM; RAM khả dụng khoảng1029MiB. Counter memory-high lịch sử bao gồm khoảng cấu hình parent cũ; PSI hiện tại đã về0, không xóa counter.

[Báo cáo migration và bằng chứng](../../output/team-agent-startup/vps-bootstrap-20261020/herdr-migration-20261020/HERDR_MIGRATION_REPORT.json). Xem trực tiếp: `ssh startup-azure 'startup-herdrctl status'` hoặc `herdr --machine 'Startup Azure' agent list`. Dùng [protocol hiện tại](operations/HERDR_TEAM.md); không bật lại hàng đợi cũ từ hướng dẫn lịch sử bên dưới.

Cập nhật sau snapshot — 2026-10-20T08:57:30.544238+00:00: PO/BA, AI, QA plan và bốn task Data/API/Frontend/QA tiếp theo đã HANDOFF; Lead đang review. Security Max vẫn làm việc, nhưng delivery của lượt cũ đã NEEDS_REVIEW sau900giây, chưa có verdict; không gửi lại. Đã cài thời gian chờ Max1800giây cho lượt mới, giữ vai trò thường900giây;81/81 tests hạ tầng PASS trên VPS. Root library mới44d99b9517ddb02f, manifest/ledger pins giữ nguyên. Native source handoffs mới nằm trên VPS, chưa áp dụng đè code local hoặc chạy ứng dụng. Xem trạng thái đầy đủ trong báo cáo.
<!-- CURRENT-HERDR-MIGRATION:END -->

---

# Vòng triển khai đầu — 20/10/2026

Snapshot **20/10/2026 06:30:22 UTC (13:30:22 Asia/Bangkok), pre-sync** theo receipts/source-review và UI report cục bộ. Trạng thái sau mốc này cần bằng chứng mới. Bảy Claude app fix jobs đã HANDOFF/source-applied; đang chờ người dùng chọn model/effort cho Security small review, chưa có approved verdict. Cập nhật này không đổi queue, cấu hình hoặc readiness.

Phạm vi theo [contract và amendment EC-001](implementation/EXACT_SLICE_CONTRACT.md): exact HS tám số hoặc 4.2.2, mô tả kế thừa, 33 trường thuế raw, dòng trùng và provenance. IndexedDB theo D-002; luồng mô tả/AI hỏi trước theo D-003 để sau. Python/FastAPI + SQLite + HTML/CSS/ES modules là lựa chọn kỹ thuật thử nghiệm; BA/SRS và câu hỏi sản phẩm vẫn chưa nghiệm thu.

## Tám vai trò tại snapshot

Điều phối viên xác nhận queue cuối snapshot: `paused=false`, HANDOFF=14, FAILED=4, NEEDS_REVIEW=3, RUNNING=0, READY=0, không provider holds. Đây là snapshot **trước sync**; script 17 chưa mirror code vào clone VPS.

| Vai trò | Model / effort chính giữ nguyên | Trạng thái |
|---|---|---|
| Lead | GPT-6 Astra / high | HANDOFF tài liệu/source-only, chưa nghiệm thu |
| PO/BA | GPT-6.1 Sol / ultra | HANDOFF tài liệu/source-only, chưa nghiệm thu |
| AI | GPT-6 Astra / high | Chưa giao việc trong slice |
| Data | Claude Opus 5.5 / high | HANDOFF/source-applied; import thật UNRUN |
| Backend | Claude Opus 5.5 / high | HANDOFF/source-applied; runtime/tests backend UNRUN |
| Frontend | Claude Opus 5.5 / high | HANDOFF/source-applied; UI mock 30/0, không E2E |
| QA | Claude Opus 5.5 / high | HANDOFF/source-applied; tests Python app UNRUN |
| Security | Claude Opus 5.5 / max | Chờ quyết định model/effort cho small review; chưa có approved verdict |

Các lựa chọn model/effort chính chưa đổi. Worker vẫn prompt-only và tối đa một model worker; code phải được review/áp dụng riêng. HANDOFF, source-applied hoặc một UI report không tự tạo nghiệm thu sản phẩm.

## Bảy fix jobs đã áp dụng ở mức source

| Phần | ID HANDOFF / source-applied | Bằng chứng áp dụng |
|---|---|---|
| Data | `3834bdd3-a8c8-4ee7-9364-79059ca82330` | [Ba file: importer, mapping và test boundary](../../output/team-agent-startup/vps-bootstrap-20261020/collected/3834bdd3-a8c8-4ee7-9364-79059ca82330/applied-source-review.json) |
| API | `10df6249-e125-4dff-a7ea-e6251f74a0ef` + `f87e6804-851b-4b8b-a404-c623c86c31d5` | [Chain 19 patches](../../output/team-agent-startup/vps-bootstrap-20261020/collected/f87e6804-851b-4b8b-a404-c623c86c31d5/applied-source-review.json), source/AST; runtime UNRUN |
| Frontend | `36aabcde-b302-4381-95e6-7232ae7ab790` + `d7f93341-d6b4-4fe2-941a-d1fed81cdd59` + `f13a30ca-8e77-4f34-b915-3279ded06a2a` | [Chain đầu](../../output/team-agent-startup/vps-bootstrap-20261020/collected/d7f93341-d6b4-4fe2-941a-d1fed81cdd59/applied-source-review.json), [patch stale-context cuối](../../output/team-agent-startup/vps-bootstrap-20261020/collected/f13a30ca-8e77-4f34-b915-3279ded06a2a/applied-source-review.json) |
| QA | `27e26a49-1bc6-4e24-9d26-fcca463bec1c` | [11 patches test source](../../output/team-agent-startup/vps-bootstrap-20261020/collected/27e26a49-1bc6-4e24-9d26-fcca463bec1c/applied-source-review.json); Python execution UNRUN |

Working tree có 10 file mã/test và `requirements.in`. Pin hiện tại:

- `backend/app.py`: `c095cd7d66a2629684a9e396f3841a55a06ebc4d3d80095bbba77f5020d1b71f`.
- `web/app.js`: `47fcb3273c57295b05803284a64e0d16102420524050317596598387b99c7b47`.
- `web/history.js`: `48b393249e2472520dde3a5980a08ce000caf8f58003a756297b9940567fafef`.

## Security chưa có verdict

- `b2634539-98ce-402a-a14a-df14fe8ecd4b`: scheduling hold UNRUN lịch sử, attempts=0; không release/replay.
- Full Max `887a0feb-4e64-49b6-a0cc-a8c251f88612`: [dừng thủ công](../../output/team-agent-startup/vps-bootstrap-20261020/security-bounded-admin-stop.json) sau 128.000 thinking tokens mà không có verdict; [receipt FAILED](../../output/team-agent-startup/vps-bootstrap-20261020/collected/887a0feb-4e64-49b6-a0cc-a8c251f88612/receipt.json), 1.502,5 giây, không timeout.
- Narrow Max `1ebc7885-b912-4be9-a518-c39ecf53941a`: [receipt NEEDS_REVIEW](../../output/team-agent-startup/vps-bootstrap-20261020/collected/1ebc7885-b912-4be9-a518-c39ecf53941a/receipt.json) sau 619,1 giây do chạm cap thực tế 64.000 tokens, `MAX_OUTPUT_TOKENS_NO_CONTINUATION`; không timeout/quota, chưa có verdict. [Scope enqueue](../../output/team-agent-startup/vps-bootstrap-20261020/security-narrow-enqueue.json) chỉ gồm ba ranh giới wrapper, không phải full app/host review.

Đang chờ người dùng chọn model/effort cho small review mới. Không tự đổi cấu hình tám vai trò, sửa readiness hoặc chạy lại các ID cũ; không suy việc model trả ít/nhiều tokens là kết luận an toàn.

## Policy đã cài; runner và dataset verifier mới chuẩn bị

[Installer 20 receipt](../../output/team-agent-startup/vps-bootstrap-20261020/max-output-policy-install-client-20261020T1309.txt) hoàn tất 06:08:50 UTC: resource/output policy **INSTALLED**, queue thực tế `3e776293b76e9f484654d329833e5ad854a92b87543c97a41633487127538db2`, **51/51 queue/status tests PASS trên VPS** (47+4), không provider call/replay hoặc sửa queue DB/config/readiness/helper. Model thường 900/920 giây runtime/supervisor, Max 1.800/1.820 giây, dispatcher 1.940 giây. Token cap được giám sát; chạm cap mà chưa có final thì dừng, không tự continuation. Receipt không bảo đảm số provider requests. Các receipt 36 tests hoặc queue pin `1c5c...` trước đó giữ làm lịch sử.

[Runner](../../output/team-agent-startup/vps-bootstrap-20261020/projectctl_v2.py) pin `90e45b7899c3a4eb36968bf1fcfce578141102111317ddf356a402b6f18473cc`; [16-stage](../../output/team-agent-startup/vps-bootstrap-20261020/16-stage-reviewed-app.py), [17-sync](../../output/team-agent-startup/vps-bootstrap-20261020/17-sync-coding-baseline.py), [19-advance](../../output/team-agent-startup/vps-bootstrap-20261020/19-advance-reviewed-app.py) và [21-full-raw verifier](../../output/team-agent-startup/vps-bootstrap-20261020/21-verify-real-snapshot.py) mới chuẩn bị, chưa cài/chạy cho app. App/project code budget 900 giây và preview 7.200 giây vẫn là cấu hình nguồn UNRUN.

Script 21 dự kiến đối chiếu **12.004 source records và 396.132 raw-tax pairs** (396.000 của 12.000 dòng tám số, 132 của bốn dòng quarantine). Có 26 fixture checks chuẩn bị; chưa chạy toàn workbook/DB thật và **không phải dataset proof**.

## UI report hiện tại và giới hạn

[UI mock report](../../output/team-agent-startup/vps-bootstrap-20261020/browser-qa/postfix-prep-20261020/run-2026-10-20T06-25-41-972Z/postfix-ui-report.json) hoàn tất **06:25:49 UTC: 30 PASS / 0 FAIL / 30 checks, 31 mocked lookups**, đúng pin `web/app.js`/`history.js` trên. Report bao gồm hồi quy delete-failure stale context sau `f13...` và typed-draft mới. [Report 28 PASS/1 FAIL](../../output/team-agent-startup/vps-bootstrap-20261020/browser-qa/postfix-prep-20261020/run-2026-10-20T06-10-33-740Z/postfix-ui-report.json) trước bản sửa được giữ nguyên. Advisory OK issues chưa hiển thị; API hiện trả OK issues=[] nên không chặn kiểm chứng UI hiện tại.

Bảy PNG của report đã được xem trực quan; browser/server fixture đã đóng, không còn browser process của lượt thử. UI dùng API giả lập: không thực thi backend/import và `endToEndProof=false`. Python app/backend tests, import workbook thật, API thật, cách ly runtime, preview và production vẫn **UNRUN**. Chưa có approved Security verdict hoặc URL preview được kiểm chứng.

Clone `/home/startup-agent/team/repos/LogiAI/` trên VPS còn [bản sync 54 file tài liệu 03:57:59 UTC](../../output/team-agent-startup/vps-bootstrap-20261020/repository-decisions-20261020.json), chưa sync code mới ở snapshot này. Chưa commit/push/publish. Requirements v0.2/v0.3 và kiến trúc giữ nguyên.

## Việc tiếp theo sau quyết định Security

1. Nhận lựa chọn model/effort cho small review; tạo tác vụ mới đúng phạm vi/pin, không replay các ID không có verdict.
2. Nhận và review verdict; xử lý findings trước khi cài runner/stage. Giữ rõ source review với kiểm chứng namespace/runtime thực tế.
3. Sync đúng code inventory đã review, cài runner/stage, xác minh tài khoản và cách ly. Hiện 16/17/19/21 chưa chạy.
4. Setup venv/dependency và seal; import workbook đã pin SHA, chạy backend tests và full-raw verifier 21, ghi count/hash/receipt thật. Fixture checks chưa thay bước này.
5. Sau checks phù hợp, runner xác minh full DB hash và namespace chỉ đọc trước preview; chạy browser với API/nguồn thật rồi mới báo E2E. Publish/production và nghiệm thu MVP là bước riêng.

## Lịch sử lỗi giữ nguyên

- Backend gộp `9cbf7c8b-39f1-4507-b130-f91cf4dd9b0c`: timeout 900 giây, không có code; sau đó chia tác vụ.
- Frontend `bfe55233-9b7e-489f-a1d0-3f6ed42d5859`: dừng thủ công, không phải phép đo timeout.
- Security `399ab598-3d49-4967-8823-436e2870f2de`: timeout 900 giây, không có kết luận.

Queue giữ bounded output, nhận diện timeout và từ chối tool activity. Chỉ final đúng model mới HANDOFF; dữ liệu tiến độ không thay verdict. Không tự chạy lại ID lỗi hoặc cap boundary.

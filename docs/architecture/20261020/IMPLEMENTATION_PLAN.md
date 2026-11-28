# Kế hoạch triển khai MVP đề xuất

> Bản xuất do điều phối viên hiệu chỉnh sau handoff trên VPS. Nguồn và các khác biệt contract ở [REVIEW_NOTES.md](REVIEW_NOTES.md); đây vẫn là đề xuất, chưa nghiệm thu.

**Chưa nghiệm thu.** Đây là công việc dự kiến theo vai trò, không phải giao việc đã thực hiện. Chưa chạy test, chưa kiểm tra môi trường và chưa có bằng chứng triển khai. Không chọn stack hoặc AI provider trong kế hoạch này.

## 1. Thứ tự và điều kiện phụ thuộc

Đi theo thứ tự: review contract phạm vi hẹp → chuẩn bị môi trường code có quyền phù hợp → chuẩn bị snapshot → exact-code slice → lịch sử browser → luồng hỏi bổ sung → ứng viên và score theo quyết định tương ứng → review tích hợp. Thiết kế dữ liệu, fixture và chính sách có thể tiến hành khi các câu hỏi khác còn mở; không gom toàn bộ câu hỏi thành blocker cho mọi việc.

### Điều kiện để bắt đầu code lát cắt exact-code

- PO/BA và Lead rà soát nội bộ lát cắt thử nghiệm chuỗi mã tám chữ số từ nguồn đã có và đầu ra theo từng dòng nguồn. Đây là đề xuất chia việc kỹ thuật, không đặt thêm một lần xin phép chủ dự án cho việc chuẩn bị hoặc xây phần thử nghiệm trong phạm vi đã giao; Q-05 về định dạng/cấp mã của sản phẩm vẫn mở và lát cắt này không định nghĩa toàn bộ đầu vào MVP.
- Lead và người review thống nhất contract nhỏ gồm input chuỗi, exactMatches, provenance, 33 trường thuế và phân biệt NOT_FOUND/ERROR.
- Data xác định artifact snapshot/manifest và đối chiếu nguồn trong bước được cấp quyền sau này; không coi các con số trong prompt là bằng chứng đã kiểm tra lại tại môi trường thực thi.
- Lựa chọn stack và cách chạy thử được quyết định ở công việc riêng trước khi code cần tới chúng; bàn giao này không chọn thay.
- Có quyền dùng product code tools và quyền ghi đúng project; admission môi trường đạt điều kiện hiện có. Không cần quyền push/deploy để làm một bản thử trong phạm vi ghi được cấp.

Lát cắt exact-code không phụ thuộc AI provider, score, topK, criteria sufficiency mô tả, hoàn tất toàn bộ chú giải/SEN hoặc retention lịch sử. Phải công khai giới hạn nguồn và không biến kết quả snapshot thành xác nhận pháp lý hiện hành.

### Những điều kiện thuộc giai đoạn sau

- Chính sách giữ/xóa, bản nháp, lỗi và phiên bản kết quả cần cho việc hoàn thiện lịch sử MVP; không chặn adapter contract hoặc fixture create/reopen/delete.
- Criteria sufficiency, câu hỏi và cách xử lý mâu thuẫn cần trước khi cho luồng mô tả đưa ra ứng viên thực.
- Score/thang/phương pháp và người duyệt cần trước khi hiển thị phần trăm; không chặn exact-code hoặc luồng hỏi thiếu dữ kiện.
- topK và thứ tự cần trước khi nghiệm thu danh sách ứng viên, không chặn chuẩn bị nguồn.
- Provider/auth/billing website chỉ chặn phần tích hợp AI tương ứng nếu được chọn; exact-code deterministic không cần phụ thuộc này.

## 2. Công việc theo vai trò và bằng chứng chấp nhận

| Thứ tự | Vai trò | Công việc cụ thể | Phụ thuộc | Bằng chứng cần có khi review |
|---|---|---|---|---|
| 0 | PO/BA + Lead | Lập bảng áp dụng D-002/D-003; đánh dấu API server sessions và AC hiện ứng viên khi thiếu của v0.2 cần thay thế; rà soát v0.3 khi thực sự được bàn giao | Bàn giao hiện tại | Diff yêu cầu và quyết định theo phạm vi; không gắn nhãn v0.3 đã review trước khi nhận |
| 1 | Lead + PO/BA + Data | Review contract exact-code tám chữ số, khóa dòng, exactMatches, lỗi và giới hạn nguồn | Bước 0 | Ví dụ request/response cùng checklist chấp thuận lát cắt hẹp; Q-05 phần còn mở được ghi rõ |
| 2 | Ops/Security + người cấp quyền | Chuẩn bị phương án code-worker riêng: project write scope, quyền công cụ cần thiết, phạm vi đường dẫn và cách dừng worker; chỉ thực hiện khi được cấp quyền | Quyền rõ ràng; lựa chọn công cụ/stack ở bước riêng | Bản mô tả quyền và log admission RAM/đĩa tại thời điểm chạy; bằng chứng chỉ một worker và không thay đổi production service/runtime |
| 3 | Data Engineer + QA | Chuẩn bị manifest snapshot, mapping 33 trường, chỉ mục mã → các dòng, mô tả kế thừa và danh sách bất thường; thiết kế xử lý theo lô/đọc tuần tự để hạn chế bộ nhớ | Nguồn truy cập được trong phạm vi được cấp | Báo cáo đối chiếu hash, số dòng và mapping; fixture raw/null/0; log bộ nhớ/thời gian khi chạy sau này |
| 4 | Backend + Data Engineer | Triển khai đường exact deterministic, phân biệt không có mã với lỗi nguồn; trả hai khối theo từng dòng, không AI/score | 1–3 và lựa chọn stack riêng | Test API với 55142300, số 0 đầu, không tìm thấy, lỗi xử lý, mã trùng và mã bất thường; response có provenance |
| 5 | Frontend + QA | Giao diện tối thiểu nhập mã, hiển thị hai khối, trạng thái rỗng/không tìm thấy/lỗi và giới hạn snapshot | Contract bước 1; tích hợp bước 4 | Demo và test xuyên suốt; đủ 33 trường kể cả trống, mô tả kế thừa và đơn vị raw; không xuất hiện câu hỏi mô tả trong exact flow |
| 6 | Frontend + Lead + QA | Xây adapter lịch sử create/list/reopen/delete có schemaVersion; tách lookup thành công khỏi lỗi lưu; chuẩn bị migration và xử lý xung đột tab | D-002; quyền code; review thiết kế lưu | Test adapter độc lập và test browser: mở lại sau reload, đóng/mở lại cùng browser/profile/origin khi dữ liệu còn tồn tại, xóa đúng phiên, quota/transaction lỗi, dữ liệu không đọc được; không báo đã lưu/xóa khi thất bại |
| 7 | PO/BA + Security + chủ dự án | Chốt retention, lưu lần tra lỗi/bản nháp/lượt hỏi, hành vi xóa, phiên bản kết quả và thông báo giới hạn browser | D-002 và thiết kế bước 6 | Bảng quyết định theo từng loại bản ghi; test tích hợp history chạy theo chính sách đã chọn; không có mặc định TTL do kỹ thuật tự coi là owner-approved |
| 8 | PO/BA + chuyên gia HS + Lead | Lập bảng thuộc tính quyết định, tiêu chí đủ dữ kiện, câu hỏi theo field, xử lý thiếu/mâu thuẫn và giới hạn phạm vi mô tả; truy các dẫn chiếu cần thiết | Nguồn và các câu hỏi Q-02 liên quan | Bộ ca được người có chuyên môn review, ghi rõ căn cứ và giới hạn; không chỉ dùng ví dụ 5514 làm quy tắc toàn miền |
| 9 | Backend + Frontend + QA | Triển khai context mang từ client và vòng hỏi stateless; kiểm tra phiên bản, sửa câu trả lời và tái đánh giá toàn bộ thuộc tính | Contract context; bộ quy tắc bước 8 cho phạm vi chạy thật | Trace nhiều lượt không cần server session; request thiếu luôn candidates=[]; câu trả lời gắn đúng field; context sửa giả hoặc cũ không bỏ qua gate |
| 10 | Backend/Data + chuyên gia HS + QA | Triển khai đối chiếu ứng viên sau sufficiency gate, giữ per-source-row key, matched/missing/conflicting và bằng chứng; review thứ tự/topK | Bước 8–9; quyết định về danh sách ứng viên | Bộ ca đủ/thiếu/mâu thuẫn/ngoài phạm vi; không có ứng viên ở lượt thiếu; không gộp thuế của các dòng trùng |
| 11 | Lead + PO/BA + người duyệt chất lượng | Đề xuất score và bộ ví dụ; quyết định thang, cách giải thích, methodVersion và tiêu chí đánh giá | Q-03 được review theo phạm vi | Hồ sơ phương pháp và kết quả đánh giá có phiên bản; trước duyệt value/scale=null và UI không hiện phần trăm |
| 12 | Lead + Security + chủ dự án | Quyết định có cần AI website; nếu có thì review provider/auth/billing, dữ liệu gửi ra ngoài và ngân sách ở công việc riêng | Nhu cầu mô tả đã rõ | Tài liệu tích hợp và quyền sử dụng riêng cho website; không dùng credential/subscription dev CLI |
| 13 | QA + Security + PO/BA + Lead | Kiểm thử tích hợp, đo tài nguyên và rà soát phạm vi còn mở; tập hợp handoff nghiệm thu theo từng phần | Các phần tương ứng hoàn thành | Báo cáo test thực thi, lỗi còn lại, quyết định đã nhận và giới hạn nguồn; không công bố production-ready chỉ vì một slice chạy được |

## 3. Bộ bằng chứng tối thiểu

### Exact-code và dữ liệu

- `55142300` liên kết BT2026!F8565; mô tả giữ G8557/G8562/G8565; đơn vị `kg/m/m2` không diễn giải dấu `/`.
- Đúng 33 khóa tax_01–tax_33 theo mapping K tới CV. BD/BP trống có normalized=null; W raw `0` không bị coi là trống; Q raw `8/10` không bị chọn 8 hoặc 10.
- Giữ các fixture phức hợp K901=`60 (NHN: 120)`, Q22=`*/8/10`, T58=`0 (-PH)`, AX123=`2,7; M: 5,4`, CM1732=`2,7/0; M: 4/0`, CV3246=`MT`. Không dùng nhóm lexical để tự kết luận ý nghĩa pháp lý.
- K/N/Q dẫn đúng L/M, O/P, R/S; BV–CA dùng CB/CC. CC8565 không tự trở thành ngày hiệu lực. Căn cứ chưa rõ không được bịa.
- `98050000` giữ chín dòng 19076–19084; kiểm kê vẫn thể hiện 78 mã lặp prefix 98 và 207 dòng trong các nhóm lặp.
- F19499/F19501/F19502 raw `9849170\u00a0`, F19512 raw `9849190\u00a0` giữ NBSP thật trong dữ liệu, normalized=null; không pad hoặc đưa vào danh sách mã đã chuẩn hóa.
- HS luôn là chuỗi; fixture số 0 đầu đi xuyên input/result/history mà không mất ký tự. Fixture cấu trúc không tự chứng minh mã có giá trị pháp lý.
- Mã không có trong snapshot, lỗi đọc snapshot và vấn đề nguồn có bằng chứng phân biệt. Truy vấn 56142300 không tự chuyển mã.

### Hỏi bổ sung và ứng viên

- `65% polyester, 180 g/m²` trả NEEDS_INFORMATION với field rõ về thành phần còn lại, bông và kiểu dệt; thêm field cần thiết khác nếu chưa có. candidates rỗng cả response lẫn UI.
- Trả lời chỉ một phần vẫn hỏi tiếp; trả lời `không biết` không bị hiểu là phủ định hoặc dữ kiện đã đủ.
- `100% polyester` đồng thời `35% bông` biểu diễn mâu thuẫn, không bỏ một giá trị để chọn mã.
- Đúng 170 g/m² không thỏa >170; tổng xơ staple tổng hợp đúng 85% không thỏa <85%; vân điểm/vân chéo 3/4 sợi không được đưa vào 5514.23 theo các điều kiện đã trích.
- Ca giả lập 65% staple polyester, 35% bông, đã nhuộm, 180 g/m², kiểu dệt khác được đối chiếu các điều kiện đã biết, vẫn ghi giới hạn chú giải chưa kiểm tra. Không tự coi đây là xác nhận pháp lý cuối cùng.
- Mẫu UI cũ 100% polyester, 120 g/m² và 90% không trở thành kết quả chuẩn. Chưa duyệt score thì không tạo phần trăm.

### Lịch sử và lỗi

- Tạo hai phiên, tải lại trang và xem lại từng phiên; đóng/mở lại cùng browser/profile/origin rồi xem lại khi dữ liệu trình duyệt còn tồn tại. Xóa một phiên không ảnh hưởng phiên kia; tất cả thao tác lịch sử phía browser, không tự đặt retention.
- Lỗi quota hoặc lỗi ghi sau lookup thành công vẫn cho biết kết quả tra đã có nhưng lịch sử chưa lưu; không báo thành công lưu.
- Lỗi xóa không báo đã xóa. Store bị thiếu hoặc không đọc được phải hiện đúng tình trạng, không hứa khôi phục từ backend.
- Đề xuất snapshot lịch sử không đổi âm thầm khi dữ liệu nguồn cập nhật; test sau khi chính sách phiên bản được duyệt.
- Thực hiện test lỗi lưu bằng mô phỏng có kiểm soát; không giả định có thể tái tạo eviction giống nhau trên mọi trình duyệt.

## 4. Kế hoạch tài nguyên và mở code-worker riêng

Hiện chỉ có prompt-only worker, tối đa một worker. Không đề xuất đổi MemoryMax 1280 MiB, CPU 0.6 core hoặc runtime VPS. Trước mỗi đợt chạy cần kiểm tra admission: ít nhất 1.5 GiB RAM trống và 8 GiB đĩa trống. Nếu không đạt, dừng đợt chạy và báo điều kiện chưa đạt; không tự mở rộng tài nguyên hay thay đổi dịch vụ.

Sau khi có quyền công cụ và phạm vi ghi, đề xuất chạy tuần tự: chuẩn bị artifact → kiểm tra dữ liệu → exact slice → test tương ứng. Không đồng thời chạy importer, xử lý PDF đầy đủ và test nặng. Đọc tuần tự/chia lô, chỉ mục theo mã và tái sử dụng artifact có phiên bản là phương án giảm đỉnh bộ nhớ cần đo thực tế. Không suy dung lượng RAM thực từ kích thước file Excel/PDF.

Ops/Security cần chuẩn bị phương án quyền ghi đúng thư mục project, không mở quyền production và không truy cập credential ngoài công việc được cấp. Bước này chưa được thực hiện, không cấp quyền commit/push/deploy và không đổi dịch vụ production.

## 5. Cổng bàn giao

- G1: contract exact-code phạm vi hẹp và quyền thực thi sẵn sàng.
- G2: exact-code có bằng chứng test và giới hạn nguồn rõ; có thể review độc lập trước khi description/score hoàn tất.
- G3: history đáp ứng D-002 và các chính sách liên quan đã được quyết định.
- G4: description đáp ứng D-003, sufficiency/ứng viên có review nghiệp vụ; score chỉ được nghiệm thu nếu có quyết định riêng.
- G5: nghiệm thu MVP và quyền phát hành được xem xét riêng. Bàn giao hiện tại không qua các cổng này và `can_deploy=false`.

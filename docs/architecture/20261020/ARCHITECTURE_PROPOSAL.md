# Đề xuất kiến trúc logic LogiAI MVP

> Bản xuất do điều phối viên hiệu chỉnh sau handoff trên VPS. Nguồn và các khác biệt contract ở [REVIEW_NOTES.md](REVIEW_NOTES.md); đây vẫn là đề xuất, chưa nghiệm thu.

**Bàn giao chưa nghiệm thu — ngày 20/10/2026.** Chỉ sử dụng văn bản được cung cấp trong prompt; không đọc repo, file hoặc v0.3, không thực thi kiểm tra, không tạo mã hay thay đổi hệ thống. Các tên file trong bàn giao là nội dung đề xuất, không phải bằng chứng đã ghi file.

## 1. Căn cứ và phạm vi quyết định

D-002 quyết định lịch sử create/reopen/delete nằm trên trình duyệt đang dùng. MVP không cần tài khoản, đồng bộ thiết bị hoặc backend session store.

D-003 quyết định tra mô tả phải hỏi bổ sung trước khi hiển thị ứng viên nếu thiếu thuộc tính quyết định. Khi đó response là `NEEDS_INFORMATION`, câu hỏi xác định rõ trường cần trả lời và `candidates=[]`. Đủ dữ kiện mới chuyển sang bước tìm ứng viên; không bảo đảm chỉ có một mã hoặc xác suất phân loại đúng. Tra mã trực tiếp giữ luồng riêng.

Hai quyết định này ưu tiên hơn nội dung tương ứng của v0.2. Đề xuất API sessions phía server và hành vi hiện ứng viên khi còn thiếu thông tin trong v0.2 không được mang nguyên sang thiết kế mới. Không suy rằng phần còn lại của v0.2 đã được nghiệm thu. PO/BA đang cập nhật v0.3; bàn giao này không tuyên bố đã đọc hoặc review v0.3.

Repo được chọn là `https://github.com/Duckcy-Bui/LogiAI.git`; theo thông tin cung cấp, repo trống và baseline tài liệu đã clone riêng local/VPS. Không có app cũ để mở rộng hoặc di trú. Không suy ra quyền commit, push hay deploy.

## 2. Các thành phần và ranh giới

| Thành phần logic | Trách nhiệm | Dữ liệu/trạng thái |
|---|---|---|
| Giao diện tra cứu | Nhập mã hoặc mô tả; hiển thị hai khối kết quả; hỏi theo field; phân biệt thiếu, mâu thuẫn và lỗi | Trạng thái tương tác hiện tại |
| Điều phối phía client | Chọn luồng, ghép câu trả lời với ngữ cảnh, quản lý request và trạng thái lưu | Context mang theo request; không coi dữ liệu client là kết luận đáng tin cậy |
| Browser History Adapter | Tạo, liệt kê, mở lại, xóa phiên; đọc/ghi bản ghi có phiên bản | Lịch sử chỉ trong browser store |
| API tra cứu stateless | Kiểm tra request/context; điều phối exact hoặc description; trả envelope thống nhất | Không lưu session hội thoại giữa các request |
| Exact Lookup | Tìm theo chuỗi mã chính xác trong snapshot, giữ tất cả dòng nguồn trùng mã | Chỉ mục mã → danh sách khóa dòng nguồn |
| Description Coordinator | Trích thuộc tính, phát hiện thiếu/mâu thuẫn, tạo câu hỏi theo field, kiểm tra đủ dữ kiện trước khi tìm ứng viên | Tái dựng từ request và bộ quy tắc có phiên bản |
| Candidate Evaluator | Đối chiếu điều kiện, loại trừ và bằng chứng sau sufficiency gate | Quy tắc, thứ tự ứng viên và score còn cần review |
| Source Repository | Cung cấp dòng Excel, mô tả kế thừa, 33 trường thuế, provenance và vấn đề nguồn | Snapshot có phiên bản; không phải kho lịch sử người dùng |
| Source Preparation | Chuẩn bị mapping, chỉ mục, manifest và danh sách bất thường ngoài đường xử lý request | Artifact dữ liệu có thể đối chiếu với nguồn |
| AI Adapter, nếu cần | Ranh giới thay thế được cho bước hỗ trợ xử lý mô tả | Provider, xác thực dịch vụ, billing và ngân sách đều TBD |

Đây là phân rã trách nhiệm logic, không bắt buộc triển khai thành nhiều dịch vụ. Không chọn framework, package, phiên bản phần mềm hoặc nhà cung cấp AI trong bàn giao này.

## 3. Luồng mã chính xác — lát cắt đầu tiên

Đề xuất bắt đầu bằng đầu vào chuỗi gồm đúng tám chữ số liên tiếp để chứng minh đường đi từ snapshot Excel tới hai khối kết quả. Đây là phạm vi thử nghiệm cần review, không phải quyết định cuối cùng về Q-05.

1. Client gửi mã và định danh snapshot tới API tra cứu; không cần tài khoản hoặc server session.
2. Exact Lookup tìm theo chuỗi, giữ số 0 đầu. Không gọi AI, không chạy câu hỏi mô tả và không yêu cầu score.
3. Response trả `exactMatches` theo từng dòng nguồn. Mã lặp có nhiều bản ghi, mỗi bản ghi giữ ngữ cảnh và thuế riêng; không âm thầm chọn một dòng.
4. Không tìm thấy trả `NOT_FOUND` với phạm vi snapshot đã tra. Lỗi đọc/xử lý nguồn trả `ERROR`; không đổi thành không tìm thấy.
5. Client có thể ghi kết quả vào Browser History Adapter khi chính sách bản ghi tương ứng đã được quyết định và thao tác ghi thành công.

Cách nhập dấu chấm, khoảng trắng và mã nhóm 4/6 số chưa chốt. Lát cắt đầu không pad hoặc tự diễn giải các dạng này. Không tự đổi `56142300` thành `55142300`; sai khác DOCX-L021 với DOCX-L013/Excel là issue nguồn riêng.

## 4. Luồng mô tả — hỏi trước, trả ứng viên sau

Client gửi mô tả gốc, các lượt trả lời và phiên bản context. API tái dựng thuộc tính và kiểm tra bằng chứng, không tin các cờ đủ dữ kiện, điểm hoặc ứng viên do client tự gửi.

- Thiếu thuộc tính quyết định: trả `NEEDS_INFORMATION`, `questions` có `questionId`, `field`, nội dung và kiểu trả lời; `candidates=[]` và `exactMatches=[]`.
- Mâu thuẫn: đề xuất trả `CONFLICT` với các giá trị và nguồn gây mâu thuẫn, câu hỏi cần làm rõ và không trả ứng viên. Thiếu và mâu thuẫn vẫn nằm ở hai danh sách riêng. Nếu đồng thời xảy ra, đề xuất ưu tiên trạng thái `CONFLICT` nhưng bảo toàn danh sách thiếu.
- Đủ dữ kiện theo bộ tiêu chí đã được review: mới chạy bước đối chiếu ứng viên. Có thể trả nhiều ứng viên hoặc không tìm thấy trong phạm vi đã kiểm tra. Không cam kết kết luận pháp lý duy nhất.
- Lỗi xử lý hoặc bộ quy tắc chưa sẵn sàng: trả lỗi rõ ràng; không giả làm câu hỏi bổ sung nghiệp vụ và không bịa kết quả.

Ví dụ chỉ có `65% polyester, 180 g/m²`: trọng lượng phù hợp điều kiện trên 170; chưa biết 35% còn lại, quan hệ pha với bông và kiểu dệt. Nếu mô tả chưa xác nhận xơ staple hoặc đã nhuộm thì các thuộc tính đó cũng cần xem xét. Không tự coi 35% là bông và không kết luận 5514.23. Tiêu chí đủ dữ kiện toàn miền, số câu hỏi và thứ tự hỏi vẫn cần PO/BA cùng chuyên gia HS duyệt.

Đề xuất API stateless nhận lại `clientContext` sau mỗi lượt. Context chứa mô tả gốc, câu trả lời theo field và các phiên bản cần để diễn giải; không chỉ chứa một session ID trỏ tới kho server. Khi mở lại lịch sử, client có thể phục hồi context đã lưu theo chính sách được duyệt. Context có phiên bản không còn hỗ trợ phải được báo rõ, không âm thầm diễn giải bằng quy tắc mới.

## 5. Lịch sử browser

D-002 chốt vị trí lưu; lựa chọn công nghệ vẫn là thiết kế. Đề xuất Browser History Adapter để tách nghiệp vụ khỏi cơ chế lưu. IndexedDB là một phương án: hỗ trợ dữ liệu có cấu trúc, bất đồng bộ và phạm vi same-origin theo [MDN IndexedDB](https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API). Đây không phải lựa chọn công nghệ đã được chủ dự án duyệt.

Đề xuất bản ghi phiên có localSessionId, phiên bản cấu trúc, thời điểm tạo/cập nhật và các lần tra. Bản ghi lần tra thành công có đầu vào, kết quả đã hiển thị, sourceVersion, contractVersion và rulesetVersion nếu liên quan. Việc lưu bản nháp, lượt hỏi dở và lần tra lỗi phải chờ chính sách; không mặc định lưu tất cả.

- Create tạo phiên mới không ghi đè phiên khác. Chỉ báo đã lưu sau khi thao tác lưu hoàn tất.
- Reopen đọc lại bản đã lưu; đề xuất không âm thầm tính lại bằng snapshot mới. Tra lại là một thao tác riêng có dấu vết.
- Delete nhắm đúng localSessionId. Chỉ báo đã xóa khi thao tác thành công; đây không phải bảo đảm xóa vật lý an toàn khỏi thiết bị.
- Quota, lỗi mở store, lỗi transaction hoặc lỗi phiên bản phải hiện trạng thái chưa lưu/không thể đọc/không thể xóa tương ứng. Có thể đề xuất tiếp tục tra ở bộ nhớ tạm với thông báo rõ, không giả vờ có lịch sử bền vững.
- Đề xuất xử lý cập nhật đồng thời giữa các tab và migration bằng cơ chế phát hiện xung đột; không ghi đè hoặc xóa dữ liệu chưa đọc được một cách im lặng.

Quota và cơ chế eviction khác nhau giữa trình duyệt theo [MDN Storage quotas and eviction criteria](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria). Không hứa quota cố định hoặc lưu vĩnh viễn. Duyệt riêng tư, xóa dữ liệu trình duyệt hoặc mất dữ liệu cục bộ không tạo ra bản sao lưu bền vững. Retention, phiên bản kết quả và hành vi khi dữ liệu không còn tồn tại cần được quyết định riêng; không tự chọn TTL hoặc chính sách giữ vô hạn.

## 6. Bảo toàn dữ liệu và provenance

Excel snapshot `2026.04.05` cung cấp kết quả chính; DOCX cung cấp yêu cầu; PDF hỗ trợ mô tả/giải thích. Sai khác giữa nguồn phải được ghi nhận. Snapshot không chứng minh hiệu lực hiện hành cho giao dịch cụ thể.

Đề xuất khóa từng dòng là bộ `(source file SHA-256, sheet, row)`; sourceVersion nằm trong manifest đi kèm. HS là thuộc tính tra cứu, không là khóa upsert. Bảo toàn 78 mã tám chữ số lặp prefix 98 với 207 dòng trong các nhóm lặp. Riêng `98050000` tại 19076–19084 phải còn chín khóa dòng khác nhau.

Bốn ô F19499/F19501/F19502/F19512 giữ raw bảy chữ số kèm NBSP, normalized=null và `NEEDS_SOURCE_REVIEW`; không pad, chèn số hoặc coi raw length=8 là tám chữ số. Trạng thái review dòng chỉ nói về cấu trúc nguồn, không chứng minh tính đúng pháp lý.

Giữ nguyên mapping 33 trường logic trong contract: không chọn 33 cột liền nhau hoặc suy trường từ nhãn số ở hàng 5. Giữ raw, null khác 0; VAT `8/10` không được chọn một giá trị; chuỗi thuế phức hợp chưa đủ chứng cứ không chuyển thành phần trăm đơn. Giữ nhãn RCEPT; sáu trường BV–CA dùng chung CB/CC.

Mô tả 55142300 phải giữ các phần G8557, G8562, G8565 và dấu vết ghép; đơn vị I8565 giữ `kg/m/m2`. Căn cứ K/N/Q liên kết lần lượt L/M, O/P, R/S. M/P/S có nghĩa ngày hiệu lực do nguồn khai báo, chưa xác minh hiệu lực hiện hành; CC8565 giữ ngày raw với dateKind=unknown và effectiveDateRaw=null. Không suy căn cứ/ngày các trường khác từ cột kế bên. PL1!H3/H4 không đủ xác nhận phạm vi áp dụng cho mã hàng.

Vị trí hoặc bằng chứng chưa biết để null kèm lý do. Phân biệt trang vật lý tính từ 1 với nhãn trang in. SEN còn thiếu; phần dẫn chiếu PDF chưa đối chiếu là công việc còn lại, không mô tả thành PDF chưa được cung cấp.

## 7. Ranh giới an toàn và vận hành

Đề xuất coi mô tả, context mang từ client và lịch sử browser là dữ liệu không tin cậy: kiểm tra cấu trúc, giới hạn kích thước/số lượt và hiển thị văn bản an toàn. Giá trị giới hạn cụ thể cần đo và review. Không ghi toàn bộ mô tả/context vào log vận hành theo mặc định đề xuất; chính sách log và lưu giữ cần Security review. Browser-only history không có nghĩa nội dung tra cứu không được gửi tới API.

Exact-code slice có thể hoàn toàn deterministic với Excel snapshot, không cần AI provider. Nếu bổ sung AI cho website, lựa chọn provider, xác thực dịch vụ, chi phí và dữ liệu được gửi phải được quyết định riêng. Tài khoản/subscription của development agents không phải quyền sử dụng cho website; không dùng lại credential dev CLI làm backend.

VPS hiện ở chế độ prompt-only: tối đa một worker, MemoryMax 1280 MiB, CPU 0.6 core; admission cần ít nhất 1.5 GiB RAM trống và 8 GiB đĩa trống. Đây là giới hạn môi trường làm việc đã cung cấp, không phải cam kết năng lực phục vụ website. Product code tools chưa bật. Kế hoạch mở code-worker phải tách riêng, giới hạn quyền ghi trong project và không thay đổi production service hoặc VPS runtime. Không có quyền commit/push/deploy được suy ra từ bàn giao này.

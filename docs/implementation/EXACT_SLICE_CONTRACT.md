# LogiAI — Hợp đồng lát cắt tra mã chính xác

Ngày 20/10/2026 · phiên bản `exact-slice-2026-10-20.1`. Bản máy đọc: [exact-slice-contract.json](exact-slice-contract.json).

Đây là các quyết định kỹ thuật làm việc cho lát cắt phát triển đầu tiên, sau yêu cầu bắt đầu bước tiếp theo; không phải chủ dự án nghiệm thu toàn bộ SRS/MVP, đóng câu hỏi sản phẩm hoặc cấp quyền push/deploy. Kế thừa [SRS v0.3](../requirements/v0.3/SRS.md), D-002/D-003 và [REVIEW_NOTES](../architecture/20261020/REVIEW_NOTES.md). Bằng chứng kiểm thử dưới đây hiện **UNRUN**.

## 1. Phạm vi và lựa chọn thử nghiệm

Tra mã chính xác từ workbook gốc, mô tả kế thừa đầy đủ, đơn vị raw, 33 trường thuế, provenance và lịch sử tại trình duyệt. Backend stateless: Python FastAPI/Uvicorn trong venv riêng; snapshot chuẩn hóa SQLite chỉ đọc bằng thư viện chuẩn. Frontend HTML/CSS và native ES modules, cùng origin, không Node/build hoặc dependency JavaScript. IndexedDB qua adapter là lựa chọn prototype, chưa phải chính sách lưu được nghiệm thu. Backend có `create_app(db_path, static_dir=None)` để kiểm thử; app toàn cục đọc `LOGIAI_DB` từ cấu hình runtime của quản trị, không nhận đường dẫn DB từ request.

Không triển khai tra mô tả hoặc tích hợp AI/provider website trong slice này. UI thể hiện tính năng mô tả chưa khả dụng. Khi triển khai sau, phải tuân D-003: hỏi đúng dữ kiện cần thiết trước, chưa lộ HS ứng viên qua bất kỳ trường công khai nào; tiêu chí đủ dữ kiện, mâu thuẫn và điểm khớp vẫn mở.

## 2. API tra cứu

`POST /v0.1/lookups`, JSON `{ "mode": "code", "inputRaw": "5514.23.00" }`, body tối đa 8 KiB. Hai trường bắt buộc; `inputRaw` là chuỗi strict, không ép kiểu số. Chỉ nhận toàn chuỗi `[0-9]{8}` hoặc `[0-9]{4}\.[0-9]{2}\.[0-9]{2}`. Chỉ bỏ hai dấu chấm ở dạng thứ hai; không trim, đổi/chèn chữ số, pad hoặc sửa `56142300` thành `55142300`. Giữ nguyên `inputRaw`, số 0 đầu và chỉ đặt `normalizedInput` khi đúng dạng. Đây là giới hạn prototype; Q-05 của toàn sản phẩm vẫn mở.

Mọi response của endpoint tra cứu, kể cả validation/lỗi, có đủ `status`, `mode`, `inputRaw`, `normalizedInput`, `sourceVersion`, `exactMatches`, `candidates`, `questions`, `issues` và `lookupId`. `mode`/`inputRaw` giữ nguyên khi là chuỗi, nếu thiếu hoặc sai kiểu thì null; không chuyển số thành chuỗi. `sourceVersion` là `"2026.04.05"`, hoặc null khi chưa xác định/kiểm chứng được nguồn, kèm issue; hash riêng trong provenance phân biệt bản nguồn. `lookupId` là UUID khi request đã qua validation và vào xử lý lookup, null khi bị chặn validation. Mỗi issue có `code`, `message`, `provenance` (null khi không có).

**Mở rộng có chủ đích so với envelope tổng quát của SRS v0.3:** mode=code trả từng dòng nguồn trong `exactMatches`; luôn `candidates=[]`, `questions=[]`, không sinh điểm khớp hoặc câu hỏi thuộc tính. Không gọi đây là ứng viên mô tả. `exactMatches=[]` khi không OK.

| Status | HTTP | Điều kiện |
|---|---:|---|
| OK | 200 | Có ít nhất một dòng khớp đúng trong snapshot đã kiểm chứng. |
| NOT_FOUND | 404 | Mã đúng dạng nhưng không có trong snapshot này; không kết luận mã không tồn tại pháp lý. |
| EMPTY_INPUT | 400 | `inputRaw=""`; khoảng trắng không phải chuỗi rỗng. |
| UNSUPPORTED_INPUT | 422 | Thiếu/sai kiểu trường, body quá 8 KiB; mã 4/6 số, khoảng trắng, Unicode digits hoặc dạng khác. |
| UNSUPPORTED_MODE | 501 | `mode` là chuỗi khác `code`, gồm `description`; không giả lập questions/HS. |
| SOURCE_UNAVAILABLE | 503 | Snapshot thiếu, sai hash/schema/count hoặc không đọc được; không biến thành NOT_FOUND. |
| ERROR | 500 | Lỗi xử lý bất ngờ; không trả stack trace, đường dẫn nội bộ hoặc dữ liệu tự tạo. |

Thứ tự: kiểm tra kiểu/trường bắt buộc → mode → rỗng → định dạng → nguồn → lookup. Request sai JSON/body shape trả UNSUPPORTED_INPUT với ba trường mode/inputRaw/normalizedInput null. Lỗi 500/503 vẫn giữ đầu vào chuỗi và normalizedInput đã xác thực nếu có.

## 3. Snapshot và kết quả

Nguồn: `BIEU THUE XNK 2026.04.05.xlsx`, SHA-256 `2b55f20eed3f913ed4952a339f19629edbc50aab5efab4913f0012edeed0418f`, sheet BT2026, `sourceVersion="2026.04.05"`. Đọc workbook gốc, kiểm tra hash; inventory chỉ là oracle kiểm kê, không thay workbook làm dữ liệu trả kết quả. Không ghi đè snapshot đang dùng hoặc âm thầm đổi kết quả lịch sử.

- Khóa dòng `sourceRecordId=<full SHA-256>:BT2026:<row>`; mỗi exactMatch là một dòng, sắp theo row tăng dần. Giữ mọi dòng trùng HS cùng mô tả/ngữ cảnh/thuế riêng; không chọn hoặc gộp thuế. `98050000` phải giữ chín dòng 19076–19084.
- Mỗi kết quả có hsRaw/hsNormalized, descriptionRawParts dạng `{raw,sheet,cell,row}`, descriptionComposed, unitRaw, taxes, provenance `{file,sha256,sheet,row,cell}` và reviewStatus=VALIDATED_LEXICAL. Căn cứ đặt tại từng tax. Với `55142300`, mô tả kế thừa G8557/G8562/G8565; đơn vị I8565 giữ `kg/m/m2`. Chuỗi kế thừa là trình bày nguồn, không tự bổ sung diễn giải pháp lý.
- Giữ dòng cha 4/6 số để dựng mô tả, không trả chúng như mã hàng trong slice. Giữ raw/provenance dòng bất thường trong quarantine, normalized=null và NEEDS_SOURCE_REVIEW. Bốn F19499/F19501/F19502/F19512 có bảy số + NBSP không được sửa/pad hoặc đưa vào chỉ mục exact tám số; dòng header/ghi chú không tự thành mã lỗi.
- `taxes` có đúng tax_01–tax_33 theo mapping SRS §5, kể cả ô trống; sáu RCEPT ở BV–CA giữ nhãn nguồn. Mỗi tax giữ fieldId, sourceLabelRaw, displayLabel, column, rawValue (chuỗi), normalizedValue=null, rateType=unknown, availability=PRESENT|BLANK_IN_SOURCE, legalRaw, sourceDateRaw, dateKind, effectiveDateRaw và provenance. Raw rỗng `""` khác raw `"0"`; nếu gặp ô không tồn tại thì giữ dấu vết `provenance.cellPresent=false`, không khẳng định là raw rỗng được lưu. Không tự chọn VAT/FTA, đổi chuỗi phức hợp thành phần trăm hoặc suy miễn thuế; điều kiện raw chưa giải nghĩa phải còn nguyên trong nguồn.
- Căn cứ K→L/M, N→O/P, Q→R/S; BV–CA dùng chung CB/CC. M/P/S có dateKind=source_declared_effective_date theo nhãn nguồn; CC có dateKind=unknown và effectiveDateRaw=null. Mapping chưa có chứng cứ để null kèm issue, không đoán cột kế bên. Provenance giữ file/hash/sheet/row/cell/version, sourceDateRaw/dateKind; page chỉ điền physicalPage1Based/printedPageLabel khi thực sự có nguồn trang. Không xác nhận áp dụng phụ lục hoặc hiệu lực hiện hành.

`GET /v0.1/source` trả metadata nguồn: status, snapshot (`"2026.04.05"`), file, sha256, sheet, counts, limitations; thiếu nguồn trả SOURCE_UNAVAILABLE/503. Counts thực đo phải đối chiếu baseline: 19.901 row XML, 15.115 dòng digit-only (1.081 mã 4 số, 2.034 mã 6 số, 12.000 mã 8 số); 78 mã tám số lặp/207 dòng thuộc nhóm lặp, bốn anomalies nêu trên. Tên/ý nghĩa count cố định theo importer và thống nhất API/test. Công khai phạm vi BT2026, 33 trường, SEN chưa có, chú giải/phụ lục chưa đối chiếu hết và chưa xác minh pháp lý hiện hành. `GET /healthz` trả 200 `{"status":"ok"}` khi process hoạt động; không thay kiểm tra sẵn sàng nguồn. Không log đầu vào/kết quả người dùng mặc định.

## 4. Lịch sử và chứng cứ hoàn thành

Adapter IndexedDB lưu snapshot của lần tra OK sau thành công, gồm inputRaw/normalizedInput, toàn envelope, sourceVersion, id cục bộ và thời điểm lưu. Tạo phiên mới rỗng, liệt kê/mở lại/xóa đúng phiên, reload và đóng/mở lại cùng browser/profile/origin phải xem được bản đã lưu khi dữ liệu trình duyệt còn tồn tại. Mở lại không gọi tra lại hoặc thay snapshot. Không lưu nháp/lần lỗi trong prototype; lỗi lưu phải báo rõ, không báo đã lưu. Không account, API history, đồng bộ hoặc lời hứa khôi phục/độ bền. Không tự hết hạn theo tuổi trong prototype; retention cuối, mã hóa/quyền trên browser dùng chung và xóa vật lý vẫn chờ Q-04/Q-12/Security.

Kiểm chứng tối thiểu trước báo hoàn thành: đối chiếu hash/count/mapping từ workbook; mã thường/dotted/leading-zero; NOT_FOUND trong snapshot; rỗng, số, 4/6 số, khoảng trắng, Unicode digits; nguồn lỗi tách 404/503/500; description→501; mô tả kế thừa/33 taxes, trống/0/8/10/chuỗi phức hợp; chín dòng 98050000 và bốn anomalies; metadata; tạo/mở/xóa/reload/mở lại lịch sử, bảo toàn snapshot và lỗi lưu. Ghi lệnh, kết quả thực thi và giới hạn; tài liệu này chưa chứng minh runtime, Security, độ chính xác phân loại hoặc production readiness.

## 5. Engineering amendment EC-001 — count và source readiness

Phiên bản amendment `exact-slice-2026-10-20.1-EC001`, ngày 20/10/2026; áp dụng trên bản gốc `exact-slice-2026-10-20.1`, giữ nguyên phiên bản và nội dung lịch sử phía trên. Khi chi tiết kỹ thuật trùng nhau, mục này làm rõ contract làm việc hiện tại. Không thay D-002/D-003, không đóng câu hỏi sản phẩm, không thay hồ sơ requirements v0.2/v0.3. Đầu vào là `importer-static-review.json` và `api-static-review.json`: review tĩnh, `accepted=false`, runtime **UNRUN**; Data/API bundle đã nhận, các bản sửa còn xếp hàng. Amendment không chứng minh lỗi đã được sửa hoặc app đã chạy.

### 5.1 Đối chiếu tên count

`GET /v0.1/source.counts` dùng tên importer; `source.expectedCounts` trong bản JSON gốc tiếp tục là tên baseline. Không đổi nhãn một giá trị expected thành measured. Bảng sau áp dụng cho đúng workbook/hash đã pin; fixture nhỏ có số thực đo riêng.

| Importer/biểu thức | Baseline hoặc giá trị dẫn xuất của bản gốc | Đo lại độc lập từ DB? |
|---|---|---|
| `xmlRows` | `storedXmlRows` = 19.901 | Không; tổng row XML workbook, gồm header/blank. |
| `pureAsciiCode4` / `pureAsciiCode6` | `fourDigitCodeRows` = 1.081 / `sixDigitCodeRows` = 2.034 | Không; các node cha không lưu thành record. |
| `pureAsciiCode8` | `eightDigitCodeRows` = 12.000 | Có; record mã đúng tám ASCII digits, không tính quarantine. |
| `pureAsciiCode4 + pureAsciiCode6 + pureAsciiCode8` | `digitOnlyCodeRows` = 15.115 | Không từ DB riêng; đẳng thức này dựa vào baseline không có độ dài digit-only khác. |
| `distinctCode8` | Dẫn xuất `12.000 - extraEightDigitDuplicateRowsBeyondFirst(129)` = 11.871; baseline gốc không có khóa riêng | Có; distinct mã tám số. |
| `duplicateCode8Groups` | `distinctDuplicateEightDigitCodes` = 78 | Có; số nhóm mã tám số có multiplicity >1. |
| `duplicateCode8GroupsPrefix98` | 78; baseline đã quan sát mọi nhóm trùng tám số đều prefix 98 | Có; lọc nhóm trùng theo prefix 98. |
| Tổng multiplicity của nhóm trùng | `eightDigitRowsInDuplicateGroups` = 207; importer chưa có scalar riêng | Có; group-by mã, cộng số dòng của nhóm >1. |
| Tổng multiplicity−1 của nhóm trùng | `extraEightDigitDuplicateRowsBeyondFirst` = 129; cũng bằng `pureAsciiCode8 - distinctCode8` | Có. |
| `quarantinedDigitLike` | Chỉ bằng `knownWhitespaceNumericLikeAnomalies` = 4 sau khi kiểm đúng bốn raw/row đã nêu | Có cho số record quarantine; predicate importer rộng hơn “bảy số + NBSP”, không đồng nhất hai ý nghĩa. |
| `storedRecords` | Dẫn xuất `pureAsciiCode8 + quarantinedDigitLike` = 12.004 | Có; tổng record DB, khác `xmlRows`. |
| `flaggedRecords` | Không có expected cố định; công bố số thực đo | Có; record JSON có `sourceFlags` không rỗng. |
| `otherNonBlankF` / `blankFHeadingRows` | Không có mapping trực tiếp tới expectedCounts | Không; predicate workbook riêng, không suy từ các record đã giữ. |
| Bộ khóa taxes của từng record | `logicalTaxFieldsPerItem` = 33 | Có qua kiểm tra JSON từng record; đây là cardinality cấu trúc, không phải số row workbook. |

Count metadata là số nguyên không âm với định nghĩa nhất quán. API kiểm tra schema và các quan hệ đếm, đối chiếu các count có thể tính lại với bảng `records` thực tế, cùng source/provenance/JSON hợp lệ. Các count workbook-only phải do importer đo từ workbook và runner đối chiếu baseline; DB/API chỉ kiểm tra được metadata khai báo, không tự biến nó thành một lần đọc lại workbook. Với nguồn gốc đã pin, runner phải giữ bằng chứng đối chiếu baseline trước preview. DB rỗng, count thiếu/sai hoặc bất nhất không được trả NOT_FOUND; trả SOURCE_UNAVAILABLE/503. Fixture không bị ép bằng số của workbook thật.

### 5.2 Pin nguồn và vòng đời kiểm tra

Chữ ký hiệu lực: `create_app(db_path, static_dir=None, *, expected_source_sha256=None)`; hai tham số cũ giữ tương thích. Tham số mới chỉ dành cho fixture/admin gọi trực tiếp; không nhận qua HTTP/header/query/body. App toàn cục luôn truyền SHA-256 workbook gốc cố định `2b55f20eed3f913ed4952a339f19629edbc50aab5efab4913f0012edeed0418f`. `None` cho fixture/admin không pin vào SHA gốc; vẫn phải kiểm SHA khai báo đúng dạng, snapshot/schema/count và provenance nhất quán, không có nghĩa bỏ validation nguồn. Fixture có thể truyền hash fixture để pin rõ; kết quả fixture không là bằng chứng workbook thật.

SHA workbook xác định nguồn; SHA toàn file SQLite xác định artifact đã materialize, hai giá trị khác mục đích. Runner kiểm full DB hash với artifact pin trước preview, rồi giữ namespace DB chỉ đọc trong vòng đời preview; SQLite mở `mode=ro`. API giữ source-readiness validation, không hash lại toàn DB cho từng request. Đổi/thay artifact cần runner xác minh lại và khởi tạo readiness cho bản mới; không âm thầm tin DB thay thế. Chưa có receipt runner hoặc kiểm chứng namespace trong amendment này.

`GET /healthz` giữ nguyên liveness 200 với chính xác `{"status":"ok"}`, kể cả nguồn chưa sẵn sàng. Source readiness thuộc `/v0.1/source` và lookup: status OK chỉ sau kiểm tra phù hợp; lỗi identity/schema/count/read trả SOURCE_UNAVAILABLE/503. Các phép kiểm/runtime, bản sửa IMPORT-01/02 và API-01–06, nghiệm thu nghiệp vụ và Security tiếp tục **UNRUN / chưa chấp thuận**.

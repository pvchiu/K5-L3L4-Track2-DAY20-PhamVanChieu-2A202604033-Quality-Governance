# Báo cáo công bố orders

Trả lời năm câu R7 bằng kết quả của chính lần chạy đã nộp. Mỗi câu 3–6 câu văn, toàn báo cáo tối đa 2 trang. Nêu số đo hoặc ID, đường dẫn và cơ chế tạo kết quả.

Giữ các tiêu đề và viết câu trả lời ngay dưới dòng nguồn số liệu.

## R1 · Chất lượng và đối soát

Trên dữ liệu tích hợp, từng chiều có bao nhiêu đơn vị lỗi và action nào được áp dụng? Rule nào dùng `WARN` thay cho `HOLD`, và điều gì xảy ra nếu đổi mức? Vì sao Gold so theo nhóm? Dẫn chênh lệch O-1042.

Nguồn số liệu: `results/quality.json` (khóa `integration`), `results/integration.json`, `results/gate.json` (`hold.order_diffs`).

Trong lô tích hợp, Q01 lỗi 32/4.054 và Q02 lỗi 8/2.000 đơn vị, đều `HOLD`; Q03 lỗi 9/4.252 và Q04 lỗi 27/4.252, đều `QUARANTINE`. Q05 lỗi 162/4.090 và trả `WARN`; Q06 lỗi 60/4.252 nhưng vẫn `PASS` vì tỷ lệ đúng hạn là 98,59%, cao hơn ngưỡng 95%, đồng thời có cảnh báo trễ riêng. Nếu nâng action Q05 thành `HOLD`, ngay cả lô chỉ có replay có thể khử an toàn cũng bị chặn; nhóm thật sự xung đột đã được cổng Silver xử lý riêng. Gold đối soát theo mốc chốt, ngày UTC, vùng và tiền tệ để chênh lệch trái dấu giữa hai nhóm không triệt tiêu trong tổng lô. Ở ca hold, O-1042 bị tính 480.000 VND ở ứng viên thay vì 240.000 VND ở Silver, nên Gold giữ `gold-prev`.

## R2 · Nguồn đối chứng

Chỉ ra một đơn cụ thể bị Q01 bắt nhưng qua Q04. Vì sao validity chưa đủ để bảo đảm accuracy và hệ thật cần nguồn đối chứng gì?

Nguồn số liệu: `results/quarantine.jsonl` (dòng `rule_id` = `Q01`), `data/integration/order_events.jsonl` (đọc dòng theo `raw_ref`), `data/integration/payments_ledger.csv`.

Q01 bắt đơn O-00141, `source_seq=2`; mục quarantine trỏ đến `order_events.jsonl#L817`. Sự kiện ghi 261.500 VND và trạng thái `paid`, qua Q04 vì số tiền là số nguyên không âm và trạng thái hợp lệ. Ledger cùng khóa ghi 261.000 VND, lệch 500 VND: kiểm kiểu và miền giá trị không chứng minh số tiền đúng. Khi vận hành thật, cần đối chiếu với sổ thanh toán tin cậy độc lập với luồng đơn, ghép đúng khóa phiên bản và xác định rõ cách xử lý khi thiếu bản ghi đối chứng.

## R3 · Hợp đồng và RACI

Giải thích ba kết quả bằng reason trong JUnit. Đề xuất version, thời gian giữ song song hai cột và người duyệt khi đổi `status` sang `order_status`. Ghi một dòng RACI từ ownership, có đúng một A. Nếu làm S2, đối chiếu với datacontract-cli.

Nguồn số liệu: `results/ci/results.xml`, `results/ci/summary.json`, `contracts/ownership.yaml`.

JUnit chặn ca 1.5.0 với `BREAKING_REQUIRES_MAJOR` vì đổi tên tương đương bỏ `status` và thêm cột bắt buộc; ca 2.0.0 thiếu duyệt bị chặn với `MISSING_CONSUMER_APPROVAL`. Ca 2.0.0 được duyệt cho đúng SHA-256 của candidate vượt qua kiểm migration và fixture với `MIGRATION_VERIFIED`. Phương án chuyển tiếp là thêm `order_status` dạng optional ở 1.5.0, giữ song song hai cột trong ít nhất một chu kỳ phát hành và chỉ bỏ `status` ở 2.0.0 khi cả ba consumer đã xác nhận chuyển đổi. Registry yêu cầu phê duyệt của `revenue_dashboard`, `cancel_training_set` và `orders_agent`. RACI theo ownership: A — `orders_owner`; R — `orders_steward`, `platform_custodian`; C — `privacy_officer` và ba consumer nêu trên.

## R4 · Lineage và độ phủ

Nêu run ID thật của `normalize_orders` và đường tới `serving.orders_agent/order_status`. Coverage 2/3 cho phép kết luận gì về view và cần sự kiện nào để xác nhận?

Nguồn số liệu: `results/lineage/deck/events.jsonl`, `results/lineage/deck/impact.json`, `results/lineage/full/impact.json`.

Run `normalize_orders` trong ca deck có ID `7924f02e-8cad-5692-bb04-7b3993fccb16`. Hai cạnh quan sát nối `bronze.order_events/after.status` → `silver.orders/status` → `serving.orders_agent/order_status`, nên tác động từ Bronze tới view đã được xác nhận. Độ phủ 2/3 thiếu cạnh từ `source.orders/status` vào Bronze, nên tác động từ nguồn tới view mới là `POSSIBLE_IMPACT`. Ca full bổ sung cặp START và COMPLETE của ingest, trong đó COMPLETE mang cạnh cấp cột còn thiếu, nâng độ phủ lên 3/3 và xác nhận đường từ nguồn.

## R5 · Quyền đọc và lưu giữ

Đối chiếu một allow và một deny theo request ID. Nêu một ca detector báo nhầm hoặc bỏ sót, hoặc ghi rõ kết quả quan sát nếu không có lỗi. Nhãn hợp đồng bảo vệ gì khi detector bỏ sót? Dựa trên Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP, trường nào cần bảo vệ, view đáp ứng đến đâu và đề xuất giữ quarantine bao lâu? Dẫn điều khoản theo [LEGAL_NOTES](../docs/LEGAL_NOTES.md).

Nguồn số liệu: `results/audit.jsonl`, `results/access.json`, `results/pii.json` (`errors`), `docs/LEGAL_NOTES.md`.

`req-01` được `ALLOW_REGION` và trả một hàng NORTH; `req-03` bị `REGION_DENIED` vì cùng principal NORTH yêu cầu SOUTH, trả 0 hàng và không gọi SQL. Bộ mẫu công khai ghi 78 span đúng, không có báo nhầm hoặc bỏ sót, nhưng nhãn hợp đồng và danh sách cột được phép vẫn bảo vệ các định danh mà detector có thể bỏ qua. Theo [Luật 91/2025/QH15](https://vanban.chinhphu.vn/?docid=214590&pageid=27160), Điều 2 khoản 1, 11, và [Nghị định 356/2025/NĐ-CP](https://vanban.chinhphu.vn/?docid=216387&pageid=27160), Điều 3 khoản 1, 7, 11, khi dùng dữ liệu thật cần bảo vệ họ tên, điện thoại, số định danh, email và cả mã khách hàng hay ghi chú nếu chúng giúp nhận diện một người. View loại cột gốc không cần thiết, che email và span trong ghi chú, rồi giới hạn hàng theo vùng qua gateway; đây là giảm lộ dữ liệu, không phải khử nhận dạng hoàn toàn. Theo Điều 3 khoản 2–4 và Điều 14 khoản 1, 3 của Luật, áp dụng đề xuất trong LEGAL_NOTES cho lab: giữ quarantine tối đa 30 ngày để đối soát và phát lại, xóa an toàn sớm khi xong mục đích, và ghi lý do cùng người phê duyệt cho ngoại lệ lưu giữ; 30 ngày không phải thời hạn luật ấn định.

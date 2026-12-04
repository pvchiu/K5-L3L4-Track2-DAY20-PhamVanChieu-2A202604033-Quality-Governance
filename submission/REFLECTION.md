# Phản tư kỹ thuật

| Nội dung | Ghi nhận |
|---|---|
| Một quyết định kỹ thuật đã đổi sau phép kiểm. Ghi tên phép kiểm và thay đổi. | Ở CP1, đối chiếu ca thiếu dòng ledger trong `test_q01_unmatched_reference_is_violation` dẫn tới việc truy vấn giữ các đơn ở phía trái bằng LEFT JOIN và đánh dấu khóa không ghép được là lỗi, thay vì chỉ so số tiền của các cặp có đối chứng. |
| Một giới hạn còn lại và tình huống ảnh hưởng đến kết quả. | Detector nhận diện theo mẫu; ghi chú chứa tên viết tự do hoặc số có định dạng ngoài mẫu có thể không được che. Kết quả 78/78 span đúng trên bộ mẫu công khai không chứng minh ghi chú thực tế đã được khử nhận dạng. |
| Mức dùng AI theo RULES, công cụ và phần đã dùng nếu có, cùng cách tự kiểm. | Dùng Codex để đọc đặc tả, hỗ trợ kiểm tra lỗi CP1–CP5, kiểm tra CP6 và soát báo cáo/phản tư từ kết quả thật. Bằng chứng kiểm tra: các checkpoint, `run.py test`, `run.py all` và `evaluate.py`; khi rà bản nháp, đối chiếu lại số liệu, ID và kết luận với các tệp kết quả được dẫn. |

**Stretch S7 và S9:** Codex hỗ trợ chạy ba kiểm thử công khai. Ca S7 trả `HOLD` vì có feature đến muộn và một đơn xuất hiện ở cả hai split. Hai ca S9 xác nhận đổi `km` sang `m` là `major`, tỷ lệ trung vị ×1.000 bị `BLOCK`, và dữ liệu nền rỗng trả `NO_DATA`.

**Stretch S6:** Codex hỗ trợ chạy kiểm thử công khai. Ca mẫu cảnh báo khi khối lượng còn 26% mức nền, dữ liệu đã 19 phút so với ngưỡng 15 phút, khối lượng rơi dưới dải nền và tỷ trọng `paid` còn 4%. SLO vẫn đạt với 199/200 lượt tốt và còn một nửa ngân sách lỗi.

**Stretch S8 và S11:** Codex hỗ trợ chạy kiểm thử công khai. [Kế hoạch S8](../results/stretch/erasure_plan.json) ghi hai đề xuất xóa, một tài sản giữ theo legal hold và một tài sản chuyển cấp vì thiếu owner; đây là kế hoạch, không thực thi xóa. S11 mô phỏng 10 sự kiện hợp lệ và suy ra 3 cạnh khi DAG thành công; khi publish_gold lỗi, chỉ có 8 sự kiện và task phục vụ agent không chạy.

**Stretch S10 và S13:** Codex hỗ trợ chạy kiểm thử công khai. Ca S10 xác nhận charter có một A; sự cố INC-20 cần phản hồi trước 07:40 UTC và chỉ thông báo consumer đọc cột bị ảnh hưởng. Ca S13 kiểm tra định dạng metric, nhãn có dấu nháy, và việc batch HOLD không cập nhật mốc thành công.

**Stretch S5, S12 và S14:** Codex hỗ trợ chạy kiểm thử công khai. S5 dùng chế độ mock và phát hiện bốn sai lệch trong [kết quả rà bản nháp](../results/stretch/draft_review.json). S12 chặn huấn luyện khi Gold HOLD và nối snapshot đã công bố với sự kiện lineage; phép thử SQLite tùy chọn cần extra obs. S14 kiểm tra hạn lưu, legal hold và hạn xử lý yêu cầu theo quy ước fixture; mã chỉ lập kế hoạch, không xóa dữ liệu.

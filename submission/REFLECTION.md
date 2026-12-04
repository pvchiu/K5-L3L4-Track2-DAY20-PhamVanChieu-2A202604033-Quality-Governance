# Phản tư kỹ thuật

| Nội dung | Ghi nhận |
|---|---|
| Một quyết định kỹ thuật đã đổi sau phép kiểm. Ghi tên phép kiểm và thay đổi. | Ở CP1, đối chiếu ca thiếu dòng ledger trong `test_q01_unmatched_reference_is_violation` dẫn tới việc truy vấn giữ các đơn ở phía trái bằng LEFT JOIN và đánh dấu khóa không ghép được là lỗi, thay vì chỉ so số tiền của các cặp có đối chứng. |
| Một giới hạn còn lại và tình huống ảnh hưởng đến kết quả. | Detector nhận diện theo mẫu; ghi chú chứa tên viết tự do hoặc số có định dạng ngoài mẫu có thể không được che. Kết quả 78/78 span đúng trên bộ mẫu công khai không chứng minh ghi chú thực tế đã được khử nhận dạng. |
| Mức dùng AI theo RULES, công cụ và phần đã dùng nếu có, cùng cách tự kiểm. | Dùng Codex để đọc đặc tả, hỗ trợ kiểm tra lỗi CP1–CP5, kiểm tra CP6 và soát báo cáo/phản tư từ kết quả thật. Bằng chứng kiểm tra: các checkpoint, `run.py test`, `run.py all` và `evaluate.py`; khi rà bản nháp, đối chiếu lại số liệu, ID và kết luận với các tệp kết quả được dẫn. |

**Stretch S7 và S9:** Codex hỗ trợ chạy ba kiểm thử công khai. Ca S7 trả `HOLD` vì có feature đến muộn và một đơn xuất hiện ở cả hai split. Hai ca S9 xác nhận đổi `km` sang `m` là `major`, tỷ lệ trung vị ×1.000 bị `BLOCK`, và dữ liệu nền rỗng trả `NO_DATA`.

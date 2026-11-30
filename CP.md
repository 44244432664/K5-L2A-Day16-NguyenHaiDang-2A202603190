# Checkpoint tiến độ — Day 16, Đề A

**Mục tiêu:** Tìm ảnh có người nhỏ mà detector bỏ sót; so sánh phương pháp nhóm với chọn ngẫu nhiên trên cùng một kho ứng viên và cùng ngân sách `K`.

**Trạng thái cập nhật:** 2026-11-30  
**Nhóm:** 5 người  
**Trạng thái:** CP0–CP4 hoàn tất. CP5 đã hoàn thiện phần kỹ thuật và chạy thử demo. Nhóm sẽ điền đóng góp và tình trạng trình bày.

## Tình hình hiện tại

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Chọn đề A | ✅ Xong | Khai thác ảnh có người nhỏ bị bỏ sót. |
| Tập dev | ✅ Đã chốt | 57/70 ảnh tải được. Loại 10 ảnh thiếu hướng và 3 ảnh do quyền. |
| Kho ứng viên | ✅ Đã chốt | 113/133 ảnh tải được. Loại 9 ảnh thiếu hướng và 11 ảnh do quyền. Pool lấy từ metadata với seed `1616`. |
| Ghi nguồn/quyền | ✅ Đã kiểm | 170 ảnh dùng trong lab có tác giả, trang nguồn và CC BY 2.0 trong `data_manifest.csv`. |
| Định nghĩa lỗi và ngưỡng | ✅ CP0 đã chốt | Chi tiết ở `protocol.md`: người nhỏ <32 px; confidence 0,30; IoU 0,50. |
| Kiểm tra dữ liệu | ✅ Xong | 203 ảnh mở được, checksum/kích thước khớp; dev/pool không trùng; 19 ảnh Rotation rỗng đã loại. |
| Mô hình và chạy dự đoán | ✅ Đã chạy trên 57 ảnh dev và 113 ảnh pool | Torchvision SSDlite320 MobileNetV3 Large, COCO_V1; xem `protocol.md`. |
| Chốt danh sách 2 phương pháp | ✅ Đã khóa | 10 ảnh mỗi cách, 2 ảnh trùng giữa hai danh sách. |
| Đối chiếu ground truth | ✅ Đã xác minh | Đã đối chiếu 18 ID sau khi kiểm tra mã khóa CP3. |
| Kết quả/ảnh minh họa/báo cáo | ✅ Có kết quả CP4 | Nhóm 2/10, ngẫu nhiên 1/10. README có ba hình minh họa và phân tích ca sai. |

## Vị trí dữ liệu

- `dataset/dev_image_ids.txt` — 57 ID dùng để đọc ảnh từ `dataset/images_dev/`.
- `dataset/dev_person_boxes_active_oriented.csv` — nhãn dev với tọa độ/hộp đã đổi theo hướng ảnh; dùng cột `small_person_oriented_lt32px` để áp dụng ngưỡng sau xoay. `dev_person_boxes_active.csv` giữ tọa độ nguồn ban đầu.
- `dataset/images_pool/` giữ 133 ảnh tải được. Chỉ nạp các ID còn trong danh sách pool.
- `dataset/pool_image_ids.txt` — danh sách 113 ID pool dùng chung cho hai phương pháp.
- `dataset/dev_manifest.csv`, `dataset/pool_manifest.csv` — nguồn, tác giả, URL, license, checksum và role active/excluded.
- `dataset/ground_truth_holdout/validation-annotations-bbox.csv` — nhãn đầy đủ; **không mở trước khi khóa ảnh đã chọn**.
- `dataset/cp1_data_audit.md`, `dataset/orientation_rights_audit.csv`, `dataset/download_attempts.csv`, `dataset/landing_page_probe.csv` — kết quả kiểm CP1.

Ảnh là thumbnail Open Images. Tra tác giả, tiêu đề, URL nguồn và giấy phép theo ID trong `dataset/pool_manifest.csv`.
## Việc tiếp theo — theo thứ tự

### CP0 — Chốt quy tắc thử nghiệm

- [x] Chọn detector: Torchvision `ssdlite320_mobilenet_v3_large`, `COCO_V1`; `torch==2.9.0`, `torchvision==0.24.0`, CPU.
- [x] Chốt `small_person`: chiều cao GT `< 32 px` trên thumbnail đã hiệu chỉnh hướng, trước resize nội bộ của detector.
- [x] Chốt ngưỡng xác nhận: confidence `>= 0.30`; IoU `>= 0.50`. Giữ proposal từ `score_thresh=0.05` để xếp hạng.
- [x] Định nghĩa ảnh lỗi: có ít nhất một GT Person nhỏ (`IsGroupOf=0`, `IsDepiction=0`) không được ghép với detection hợp lệ.
- [x] Chốt phương pháp: xếp hạng proposal Person nhỏ dưới ngưỡng; baseline lấy ngẫu nhiên; cùng `K=10`.
- [x] Lưu cấu hình, seed và thời điểm chốt trong `protocol.md`; đồng bộ `submission.json`.

### CP1 — Rà quyền và chất lượng dữ liệu

- [x] Đối chiếu trang Flickr của 184 ảnh có thông tin hướng. Ghi ID, quyền và vai trò của cả 203 ảnh tải được vào `data_manifest.csv`.
- [x] Loại URL tải lỗi khỏi active ID list; giữ ID, URL và trạng thái tải trong `dataset/download_attempts.csv`.
- [x] Kiểm ảnh mở được, checksum/kích thước khớp manifest; ID list khớp manifest; dev/pool không giao nhau.
- [x] Loại 19 ảnh thiếu hướng. Đối chiếu hai thumbnail có `Rotation=270` với ảnh Open Images: giữ nguyên pixels của thumbnail và xoay tọa độ nhãn nguồn.
- [x] Loại thêm 14 ảnh ngoài tiêu chí CC BY đã chọn hoặc có trang nguồn không truy cập được. Chốt 57 ảnh dev và 113 ảnh pool trước khi chạy detector.

### CP2 — Phát triển phương pháp trên dev

- [x] Chạy detector theo 57 ID trong `dataset/dev_image_ids.txt` và xác định ca bỏ sót trên dev.
- [x] Đối chiếu nhãn dev: 56/57 ảnh có ít nhất một người nhỏ bị bỏ sót.
- [x] Xếp hạng theo điểm dự đoán người nhỏ dưới ngưỡng. Bảng kết quả: `evidence/dev_results.csv`.
- [x] Giữ phương pháp và quy tắc phá hòa đã chốt ở CP0 để chạy CP3.

### CP3 — Chạy so sánh trên pool

- [x] Chạy detector/phương pháp đã chốt trên toàn bộ 113 ảnh pool active.
- [x] Lưu điểm xếp hạng và seed; chưa mở file nhãn trong `dataset/ground_truth_holdout/`.
- [x] Chọn top `K` của phương pháp đề xuất.
- [x] Chọn `K` ảnh baseline ngẫu nhiên từ đúng 113 ảnh active, bằng seed đã ghi.
- [x] Ghi hai danh sách ID vào `evidence/selected.csv`; xác nhận không thiếu/không lặp rank.
- [x] Khóa các tệp lựa chọn trước khi đối chiếu ground truth.

### CP4 — Mở nhãn và tính kết quả

- [x] Sau khi khóa danh sách, mở nhãn gốc và xác minh từng ảnh.
- [x] Ghi `verified=true/false` cùng tham chiếu nhãn/ảnh.
- [x] Tính mỗi cách: `số ảnh có lỗi / K`.
- [x] Tính chênh lệch theo điểm phần trăm; nếu baseline bằng 0 thì chỉ báo chênh lệch tuyệt đối.
- [x] Minh họa ít nhất 3 ID khác nhau đã xác minh trong `evidence/selected.csv` và có `share_allowed=yes`. Ghi tiêu đề, tác giả, link ảnh, link giấy phép và các chỉnh sửa thực tế.
- [x] Mô tả ít nhất một ảnh phương pháp chọn sai hoặc giới hạn của detector/phương pháp.

### CP5 — Hoàn thiện và demo

- [ ] Điền `submission.json`, `data_manifest.csv`, `evidence/selected.csv` và README báo cáo.
- [x] Ghi tài liệu kỹ thuật đã đọc, nguồn dữ liệu/nhãn/mô hình, phiên bản thư viện, lệnh chạy và seed.
- [x] Đã chạy lại detector trên ba ảnh từ bộ tệp nộp bằng `run_pool.py --demo` và đối chiếu điểm với CP3.
- [ ] Cả 5 thành viên hiểu phần mình phụ trách và kết quả không bị trình bày thành “recall tăng” nếu chưa huấn luyện/đánh giá mô hình mới.

## Phân công nhóm 5 người

| Thành viên | Vai trò | Đầu ra chính |
|---|---|---|
| Người 1 | Protocol/nghiên cứu | Định nghĩa lỗi, ngưỡng, giả thuyết, tài liệu tham khảo. |
| Người 2 | Dữ liệu/quyền | Rà manifest, landing page, attribution và ảnh minh họa được phép. |
| Người 3 | Detector | Chạy dự đoán trên dev/pool, lưu confidence và bounding boxes. |
| Người 4 | Phương pháp + baseline | Xếp hạng đề xuất, chọn ngẫu nhiên cùng `K`, khóa danh sách ID. |
| Người 5 | Đánh giá/báo cáo/demo | Đối chiếu sau khi khóa, tính tỷ lệ, làm hình và hoàn thiện báo cáo. |

## Lịch thực hành 120 phút

| Phút | Checkpoint | Kết quả cần có |
|---|---|---|
| 00–15 | CP0 | Protocol, giả thuyết, `K`, ngưỡng và phân vai. |
| 15–35 | CP1 | Rà nguồn/giấy phép, xác nhận tập dev và pool. |
| 35–75 | CP2–CP3 | Chạy detector, phương pháp đề xuất, baseline và khóa ID. |
| 75–100 | CP4 | Mở nhãn, tính kết quả, kiểm tra ảnh và lỗi. |
| 100–110 | CP5 | Hoàn thiện README, manifest, CSV và lệnh chạy. |
| 110–120 | Demo | Trình bày kết quả và giải thích một ca sai. |

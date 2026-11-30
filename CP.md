# Checkpoint tiến độ — Day 16, Đề A

**Mục tiêu:** Tìm ảnh có người nhỏ mà detector bỏ sót; so sánh phương pháp nhóm với chọn ngẫu nhiên trên cùng một kho ứng viên và cùng ngân sách `K`.

**Trạng thái cập nhật:** 2026-11-30  
**Nhóm:** 5 người  
**Trạng thái:** 🟡 Đã đối chiếu 20 ảnh đã chọn; CP5 báo cáo/demo còn chờ.

## Tình hình hiện tại

| Hạng mục                     | Trạng thái   | Ghi chú                                                                                   |
| ---------------------------- | ------------ | ----------------------------------------------------------------------------------------- |
| Chọn đề A                    | ✅ Xong      | Khai thác ảnh có người nhỏ bị bỏ sót.                                                     |
| Tập dev                      | ✅ Đã tải    | 70 thumbnail; được chọn theo nhãn người nhỏ nên chỉ dùng phát triển phương pháp/ảnh mẫu.  |
| Kho ứng viên                 | ✅ Đã tải    | 133 thumbnail từ validation, rút ngẫu nhiên theo seed `1616`; không dùng bbox để chọn ID. |
| Ghi nguồn                    | 🟡 Cần rà    | Manifest có URL, tác giả, tiêu đề, license; quyền chia sẻ còn `review`.                   |
| Định nghĩa lỗi và ngưỡng     | ✅ Đã chốt   | Quy tắc, detector, confidence, IoU và `K` đã ghi trong `protocol.md`.                     |
| Mô hình và chạy dev          | ✅ Đã chạy   | SSDLite trên 70 ảnh dev; kết quả ở `open_images_v7/dev_*.csv`.                             |
| Phát triển phương pháp       | ✅ Đã chạy   | Ranking near-miss đã tạo; 60/70 ảnh dev có proposal dưới ngưỡng xác nhận.                 |
| Chạy dự đoán trên pool       | ✅ Đã chạy  | Xếp hạng đủ 133 ảnh; nhánh pool không đọc ground truth.                                   |
| Chốt danh sách 2 phương pháp | ✅ Đã khóa  | 10 ảnh mỗi cách, seed baseline `1616`, không trùng ảnh giữa hai danh sách.                |
| Đối chiếu ground truth       | ✅ Đã xong   | Đối chiếu 20 ảnh sau khi khóa; evidence có số bbox, match và miss theo ảnh.                |
| Kết quả                       | ✅ Đã tính   | Baseline 0/10; proposed 2/10; chênh lệch tuyệt đối +20 điểm phần trăm.                    |
| Ảnh minh họa/báo cáo/demo    | ⬜ Chưa làm  | Chờ rà quyền chia sẻ; CP5 cần ít nhất 3 ví dụ, lỗi và giới hạn.                            |

## Vị trí dữ liệu

- `images_dev/` — 70 ảnh phát triển.
- `dev_person_boxes.csv` — nhãn người nhỏ của tập dev.
- `images_pool/` — 133 ảnh ứng viên.
- `pool_image_ids.txt` — danh sách ID pool.
- `dev_manifest.csv`, `pool_manifest.csv` — nguồn, tác giả, URL, license và checksum.
- `ground_truth_holdout/validation-annotations-bbox.csv` — nhãn đã mở sau khi khóa danh sách; chỉ dùng để đối chiếu 20 ảnh trong `selected.csv`.
- `pool_evaluation.csv`, `pool_gt_matches.csv` — kết quả CP4, số lượng bbox nhỏ và trạng thái ghép.
- `team5_data_plan.md` — kế hoạch dữ liệu và vai trò nhóm.

Ảnh là thumbnail Open Images. Metadata liệt kê license CC BY 2.0 cho ảnh và CC BY 4.0 cho annotation; vẫn phải kiểm tra trang nguồn từng ảnh trước khi chia sẻ. Các trạng thái quyền trong manifest chưa được xác nhận.

## Việc tiếp theo — theo thứ tự

### CP0 — Chốt quy tắc thử nghiệm

- [x] Chọn detector và ghi phiên bản/trọng số.
- [x] Chốt định nghĩa `small_person`: chiều cao hộp `< 32 px` trên thumbnail đã tải.
- [x] Chốt `confidence threshold` và `IoU threshold` để ghép dự đoán với nhãn; dùng cùng quy tắc cho mọi ảnh.
- [x] Định nghĩa ảnh có lỗi mục tiêu: có ít nhất một nhãn người nhỏ không được ghép với dự đoán hợp lệ.
- [x] Chốt phương pháp đề xuất và đối chứng ngẫu nhiên; chọn cùng `K=10`.
- [x] Lưu cấu hình, seed và thời điểm chốt vào `protocol.md` hoặc trong báo cáo.

### CP1 — Rà quyền và chất lượng dữ liệu

- [ ] Rà landing page, license, tác giả của ảnh thực sự sẽ đưa vào minh họa.
- [ ] Loại ảnh không tải được hoặc quyền chưa rõ khỏi danh sách chia sẻ; giữ URL và lý do trong manifest.
- [ ] Kiểm tra ảnh mở được, kích thước thumbnail và không trùng ID giữa dev/pool.
- [ ] Không đưa ảnh gốc/ảnh không rõ quyền vào repo hoặc slide công khai.

### CP2 — Phát triển phương pháp trên dev

- [x] Chạy detector trên `open_images_v7/images_dev/` và đối chiếu nhãn dev theo protocol.
- [x] Dùng các ca bỏ sót trên dev để phát triển phương pháp; ghi nhận 150/150 nhãn người nhỏ chưa được phát hiện ở ngưỡng xác nhận.
- [x] Thử xếp hạng near-miss theo confidence/size; kết quả ở `open_images_v7/dev_ranking.csv`.
- [x] Chốt phương pháp near-miss trong protocol; không chỉnh theo nhãn của pool.

### CP3 — Chạy so sánh trên pool

- [x] Chạy detector/phương pháp đã chốt trên toàn bộ 133 ảnh pool.
- [x] Lưu điểm xếp hạng và seed; chưa mở file nhãn trong `ground_truth_holdout/`.
- [x] Chọn top `K` của phương pháp đề xuất.
- [x] Chọn `K` ảnh baseline ngẫu nhiên từ đúng 133 ảnh, bằng seed đã ghi.
- [x] Ghi hai danh sách ID vào `evidence/selected.csv`; xác nhận không thiếu/không lặp rank.
- [x] Khóa các tệp lựa chọn trước khi đối chiếu ground truth.

SHA-256 của `evidence/selected.csv` tại thời điểm khóa CP3: `2ca6b3524622f48231b06f4f024d9424d9f54779b0542ca1bea7aae348e7b059`.

### CP4 — Mở nhãn và tính kết quả

- [x] Sau khi khóa danh sách, mở nhãn gốc và xác minh 20 ảnh đã chọn theo protocol.
- [x] Ghi `verified=true/false` cùng tham chiếu kết quả đối chiếu.
- [x] Tính mỗi cách: baseline `0/10`, proposed `2/10`.
- [x] Tính chênh lệch tuyệt đối: `+20` điểm phần trăm vì baseline bằng 0.
- [ ] Tạo ít nhất 3 ảnh minh họa được phép chia sẻ; ghi attribution.
- [ ] Mô tả ít nhất một ảnh phương pháp chọn sai hoặc giới hạn của detector/phương pháp.
- SHA-256 của `evidence/selected.csv` sau CP4: `50e6bb9f2aa993ef9b5f4c81e1df66da94d52d6339e85c28544d3b472cbe0d6a`.

**Lưu ý kết quả:** metric dựa trên bbox Person có trong annotation Open Images. Ảnh không có bbox người nhỏ được ghi `verified=false` theo bộ nhãn hiện có; nếu người nhỏ có thật nhưng thiếu annotation thì kết quả này không ghi nhận được và cần nêu như giới hạn.

### CP5 — Hoàn thiện và demo

- [ ] Điền `submission.json`, `data_manifest.csv`, `evidence/selected.csv` và README báo cáo.
- [ ] Ghi tài liệu kỹ thuật đã đọc, nguồn dữ liệu/nhãn/mô hình, phiên bản thư viện, lệnh chạy và seed.
- [ ] Chạy lại được một bước demo từ README/notebook.
- [ ] Cả 5 thành viên hiểu phần mình phụ trách và kết quả không bị trình bày thành “recall tăng” nếu chưa huấn luyện/đánh giá mô hình mới.

## Phân công nhóm 5 người

| Thành viên | Vai trò                | Đầu ra chính                                                        |
| ---------- | ---------------------- | ------------------------------------------------------------------- |
| Người 1    | Protocol/nghiên cứu    | Định nghĩa lỗi, ngưỡng, giả thuyết, tài liệu tham khảo.             |
| Người 2    | Dữ liệu/quyền          | Rà manifest, landing page, attribution và ảnh minh họa được phép.   |
| Người 3    | Detector               | Chạy dự đoán trên dev/pool, lưu confidence và bounding boxes.       |
| Người 4    | Phương pháp + baseline | Xếp hạng đề xuất, chọn ngẫu nhiên cùng `K`, khóa danh sách ID.      |
| Người 5    | Đánh giá/báo cáo/demo  | Đối chiếu sau khi khóa, tính tỷ lệ, làm hình và hoàn thiện báo cáo. |

## Lịch thực hành 120 phút

| Phút    | Checkpoint | Kết quả cần có                                           |
| ------- | ---------- | -------------------------------------------------------- |
| 00–15   | CP0        | Protocol, giả thuyết, `K`, ngưỡng và phân vai.           |
| 15–35   | CP1        | Rà nguồn/giấy phép, xác nhận tập dev và pool.            |
| 35–75   | CP2–CP3    | Chạy detector, phương pháp đề xuất, baseline và khóa ID. |
| 75–100  | CP4        | Mở nhãn, tính kết quả, kiểm tra ảnh và lỗi.              |
| 100–110 | CP5        | Hoàn thiện README, manifest, CSV và lệnh chạy.           |
| 110–120 | Demo       | Trình bày kết quả và giải thích một ca sai.              |

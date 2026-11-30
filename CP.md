# Checkpoint tiến độ — Day 16, Đề A

**Mục tiêu:** Tìm ảnh có người nhỏ mà detector bỏ sót; so sánh phương pháp nhóm với chọn ngẫu nhiên trên cùng một kho ứng viên và cùng ngân sách `K`.

**Trạng thái cập nhật:** 2026-11-30  
**Nhóm:** 5 người  
**Trạng thái:** 🟡 Đã chuẩn bị dữ liệu; chưa chạy mô hình và chưa đo kết quả.

## Tình hình hiện tại

| Hạng mục                     | Trạng thái   | Ghi chú                                                                                   |
| ---------------------------- | ------------ | ----------------------------------------------------------------------------------------- |
| Chọn đề A                    | ✅ Xong      | Khai thác ảnh có người nhỏ bị bỏ sót.                                                     |
| Tập dev                      | ✅ Đã tải    | 70 thumbnail; được chọn theo nhãn người nhỏ nên chỉ dùng phát triển phương pháp/ảnh mẫu.  |
| Kho ứng viên                 | ✅ Đã tải    | 133 thumbnail từ validation, rút ngẫu nhiên theo seed `1616`; không dùng bbox để chọn ID. |
| Ghi nguồn                    | 🟡 Cần rà    | Manifest có URL, tác giả, tiêu đề, license; quyền chia sẻ còn `review`.                   |
| Định nghĩa lỗi và ngưỡng     | ⬜ Chưa chốt | Nhóm cần ghi chiều cao người nhỏ, confidence, IoU và cách xác định bỏ sót.                |
| Mô hình và chạy dự đoán      | ⬜ Chưa làm  | Chạy cùng một detector trên 133 ảnh pool.                                                 |
| Chốt danh sách 2 phương pháp | ⬜ Chưa làm  | Chọn cùng `K` ảnh; lưu ID trước khi mở nhãn pool.                                         |
| Đối chiếu ground truth       | 🔒 Đang giữ  | Chỉ mở sau khi khóa danh sách chọn của phương pháp nhóm và baseline.                      |
| Kết quả/ảnh minh họa/báo cáo | ⬜ Chưa làm  | Cần số đếm, mẫu số, chênh điểm phần trăm, ít nhất 3 ảnh, lỗi và giới hạn.                 |

## Vị trí dữ liệu

- `images_dev/` — 70 ảnh phát triển.
- `dev_person_boxes.csv` — nhãn người nhỏ của tập dev.
- `images_pool/` — 133 ảnh ứng viên.
- `pool_image_ids.txt` — danh sách ID pool.
- `dev_manifest.csv`, `pool_manifest.csv` — nguồn, tác giả, URL, license và checksum.
- `ground_truth_holdout/validation-annotations-bbox.csv` — nhãn đầy đủ, **không mở trước khi chốt ảnh đã chọn**.
- `team5_data_plan.md` — kế hoạch dữ liệu và vai trò nhóm.

Ảnh là thumbnail Open Images. Metadata liệt kê license CC BY 2.0 cho ảnh và CC BY 4.0 cho annotation; vẫn phải kiểm tra trang nguồn từng ảnh trước khi chia sẻ. Các trạng thái quyền trong manifest chưa được xác nhận.

## Việc tiếp theo — theo thứ tự

### CP0 — Chốt quy tắc thử nghiệm

- [ ] Chọn detector và ghi phiên bản/trọng số.
- [ ] Chốt định nghĩa `small_person`: khuyến nghị chiều cao hộp `< 32 px` sau resize/letterbox ở đầu vào 640.
- [ ] Chốt `confidence threshold` và `IoU threshold` để ghép dự đoán với nhãn; dùng cùng quy tắc cho mọi ảnh.
- [ ] Định nghĩa ảnh có lỗi mục tiêu: có ít nhất một nhãn người nhỏ không được ghép với dự đoán hợp lệ.
- [ ] Chốt phương pháp đề xuất và đối chứng ngẫu nhiên; chọn cùng `K` (đề xuất ban đầu: `K=10`).
- [ ] Lưu cấu hình, seed và thời điểm chốt vào `protocol.md` hoặc trong báo cáo.

### CP1 — Rà quyền và chất lượng dữ liệu

- [ ] Rà landing page, license, tác giả của ảnh thực sự sẽ đưa vào minh họa.
- [ ] Loại ảnh không tải được hoặc quyền chưa rõ khỏi danh sách chia sẻ; giữ URL và lý do trong manifest.
- [ ] Kiểm tra ảnh mở được, kích thước thumbnail và không trùng ID giữa dev/pool.
- [ ] Không đưa ảnh gốc/ảnh không rõ quyền vào repo hoặc slide công khai.

### CP2 — Phát triển phương pháp trên dev

- [ ] Chạy detector trên `images_dev/` và xác định các ca bỏ sót theo protocol.
- [ ] Dùng ảnh lỗi đã xác minh làm mẫu phát triển (nếu có).
- [ ] Thử một phương pháp xếp hạng: embedding similarity, tín hiệu confidence/size, hoặc phương pháp nhóm giải thích được.
- [ ] Chốt một phương pháp cuối; không chỉnh theo nhãn của pool.

### CP3 — Chạy so sánh trên pool

- [ ] Chạy detector/phương pháp đã chốt trên toàn bộ 133 ảnh pool.
- [ ] Lưu điểm xếp hạng và seed; chưa mở file nhãn trong `ground_truth_holdout/`.
- [ ] Chọn top `K` của phương pháp đề xuất.
- [ ] Chọn `K` ảnh baseline ngẫu nhiên từ đúng 133 ảnh, bằng seed đã ghi.
- [ ] Ghi hai danh sách ID vào `evidence/selected.csv`; xác nhận không thiếu/không lặp rank.
- [ ] Khóa các tệp lựa chọn trước khi đối chiếu ground truth.

### CP4 — Mở nhãn và tính kết quả

- [ ] Sau khi khóa danh sách, mở nhãn gốc và xác minh từng ảnh.
- [ ] Ghi `verified=true/false` cùng tham chiếu nhãn/ảnh.
- [ ] Tính mỗi cách: `số ảnh có lỗi / K`.
- [ ] Tính chênh lệch theo điểm phần trăm; nếu baseline bằng 0 thì chỉ báo chênh lệch tuyệt đối.
- [ ] Tạo ít nhất 3 ảnh minh họa được phép chia sẻ; ghi attribution.
- [ ] Mô tả ít nhất một ảnh phương pháp chọn sai hoặc giới hạn của detector/phương pháp.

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

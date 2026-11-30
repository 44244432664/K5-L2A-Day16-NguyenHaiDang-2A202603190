# Protocol thử nghiệm — Day 16, Đề A

## Mục tiêu và giả thuyết

Kiểm tra liệu xếp hạng ảnh theo dự đoán người nhỏ có độ tin cậy thấp của detector có tìm được nhiều ảnh chứa lỗi bỏ sót người nhỏ hơn lấy ảnh ngẫu nhiên hay không. Kết quả chỉ đo khả năng ưu tiên ảnh để kiểm tra/gán nhãn, không phải mức tăng recall sau huấn luyện.

## Dữ liệu và tách tập

- Nguồn: Open Images V7 validation, ảnh tải dưới dạng `Thumbnail300KURL`.
- Kho ứng viên: `open_images_v7/images_pool/`, 133 ảnh, ID được lấy ngẫu nhiên từ metadata bằng seed `1616`; danh sách cố định ở `open_images_v7/pool_image_ids.txt`.
- Tập dev: `open_images_v7/images_dev/`, 70 ảnh đã được chọn dựa trên nhãn người nhỏ. Chỉ dùng để phát triển/kiểm tra phương pháp; không tính vào kết quả cuối.
- Hai tập không giao nhau. Không dùng nhãn hộp của pool để xếp hạng hoặc chọn ảnh. Lưu các ID đã chọn vào `evidence/selected.csv` trước khi đọc `open_images_v7/ground_truth_holdout/validation-annotations-bbox.csv`.
- Dùng thumbnail theo hướng đã tải xuống. Nhãn chuẩn hóa được chuyển sang pixel theo kích thước thực của thumbnail; không xoay thumbnail lần hai.

## Detector và ngưỡng

- Mô hình: Torchvision `ssdlite320_mobilenet_v3_large`, trọng số `SSDLite320_MobileNet_V3_Large_Weights.COCO_V1`; lớp `person` có ID `1`.
- Môi trường đã kiểm tra: Python 3.13, `torch==2.8.0+cpu`, `torchvision==0.23.0+cpu`; không huấn luyện lại.
- Đặt ngưỡng phát sinh đầu ra detector `score_thresh=0.05` để giữ proposal độ tin cậy thấp. Ngưỡng xác nhận detection là `confidence >= 0.30`.
- Ghép GT/dự đoán theo lớp `person`, IoU `>= 0.50`. Dùng hộp trong tọa độ ảnh thumbnail đã định hướng đúng.

## Chạy phát triển trên dev

- Chạy `python train.py` để dự đoán và đối chiếu trên `open_images_v7/images_dev/` cùng `open_images_v7/dev_person_boxes.csv`. Lệnh này chỉ chạy trên dev, không đọc nhãn holdout.
- Kết quả được ghi vào `open_images_v7/dev_predictions.csv`, `open_images_v7/dev_evaluation.csv` và `open_images_v7/dev_ranking.csv`.
- Lần chạy ngày 2026-11-30: 70 ảnh, 5.727 dự đoán người có confidence `>=0.05`; 150/150 nhãn người nhỏ không được ghép với dự đoán confidence `>=0.30` và IoU `>=0.50`. Đây là kết quả phát triển trên tập dev đã chọn theo nhãn, không phải kết quả so sánh cuối.

## Khóa lựa chọn trên pool

- Chạy `python train.py --split pool` trên 133 ảnh trong `open_images_v7/images_pool/`. Nhánh này chỉ đọc ảnh, `pool_image_ids.txt` và `pool_manifest.csv`, không đọc ground truth holdout.
- Lưu toàn bộ dự đoán và xếp hạng tại `open_images_v7/pool_predictions.csv` và `open_images_v7/pool_ranking.csv`.
- Khóa top 10 của phương pháp đề xuất và 10 ảnh baseline lấy ngẫu nhiên không lặp với seed `1616` trong `evidence/selected.csv`. Hai danh sách không trùng ảnh ở lượt chạy này. Để trống `verified` và `reference` cho đến CP4.
- SHA-256 của `evidence/selected.csv`: `2ca6b3524622f48231b06f4f024d9424d9f54779b0542ca1bea7aae348e7b059`.

## CP4 — Đối chiếu 20 ảnh đã chọn

- Chạy `python train.py --split evaluate` sau khi lựa chọn đã khóa. Chương trình nối `selected.csv.sample_id` qua `pool_manifest.csv.source_item_id` với `ImageID` trong holdout, rồi chỉ tính 20 ảnh đã chọn.
- Quy tắc: lọc `LabelName=/m/01g317`, `IsGroupOf=0`, `IsDepiction=0`; đổi bbox chuẩn hóa sang pixel theo kích thước thumbnail; người nhỏ có chiều cao `<32 px`. Ghép với prediction person có confidence `>=0.30` và IoU `>=0.50`, mỗi prediction chỉ ghép tối đa một GT.
- Chi tiết từng ảnh ở `open_images_v7/pool_evaluation.csv`; đối chiếu từng bbox ở `open_images_v7/pool_gt_matches.csv`. `evidence/selected.csv` đã được điền `verified` và `reference`.
- Kết quả theo các bbox Person nhỏ trong annotation Open Images: baseline `0/10`, proposed `2/10`, chênh lệch tuyệt đối `+20 điểm phần trăm`. Hai ảnh proposed có tổng cộng 5 bbox nhỏ; cả 5 không có prediction đạt ngưỡng xác nhận.
- Diễn giải giới hạn: đây là phép đo trên annotation hiện có. Ảnh không có bbox Person nhỏ được tính là không có target failure theo protocol; nếu ảnh thực tế có người nhỏ nhưng annotation bỏ sót thì phép đo này không ghi nhận được. Không diễn giải kết quả thành tăng recall của mô hình.
- SHA-256 của `evidence/selected.csv` sau CP4: `50e6bb9f2aa993ef9b5f4c81e1df66da94d52d6339e85c28544d3b472cbe0d6a`.

## Định nghĩa lỗi mục tiêu

- GT người nhỏ: nhãn Open Images `Person` (`/m/01g317`), `IsGroupOf=0`, `IsDepiction=0`, chiều cao hộp `< 32 pixel` trên thumbnail đã tải.
- Một ảnh được đánh dấu `verified=true` nếu có ít nhất một GT người nhỏ không ghép được với detection `person` có confidence `>=0.30` và IoU `>=0.50`.
- Nếu ảnh được kiểm nhưng không có lỗi như trên, ghi `verified=false`. Ảnh chưa được xác minh không được gán `false`.

## Hai phương pháp và ngân sách

- `K=10` ảnh mỗi phương pháp, đều lấy từ cùng 133 ảnh pool.
- Đề xuất: **near-miss small-person ranking**. Với mỗi ảnh, lấy điểm cao nhất trong các prediction `person` có chiều cao `<32 px` và `0.05 <= confidence < 0.30`; xếp giảm dần theo điểm. Nếu bằng điểm, xếp theo `sample_id` tăng dần. Chọn top 10. Nếu ảnh không có proposal phù hợp, điểm bằng 0.
- Baseline: lấy ngẫu nhiên 10 ảnh không lặp từ toàn pool, seed `1616`.
- Ghi danh sách và rank của cả hai phương pháp trước khi mở nhãn pool. Hai danh sách có thể trùng ảnh; ghi nhận số ảnh trùng khi báo cáo.

## Chỉ số và giới hạn

- Đơn vị: ảnh. Tỷ lệ mỗi phương pháp = số ảnh `verified=true` / 10.
- Báo chênh lệch theo điểm phần trăm; nếu baseline bằng 0, chỉ báo chênh lệch tuyệt đối.
- Minh họa ít nhất 3 ảnh và ghi ít nhất một ca phương pháp chọn không đúng.
- Hạn chế cần nêu: trọng số COCO được đánh giá trên Open Images; hai bộ có thể khác phân phối. Heuristic không tìm được ca bỏ sót nếu detector không tạo proposal nhỏ với confidence từ 0.05 đến dưới 0.30. Pool nhỏ nên kết quả là PoC, không đại diện hiệu năng ngoài thực tế.
- Quyền: metadata liệt kê ảnh CC BY 2.0, annotation CC BY 4.0; quyền chia sẻ từng ảnh và điều khoản trọng số cần được rà trước khi đưa ảnh/model lên slide hoặc phân phối.

## Tài liệu kỹ thuật

- Torchvision, mô hình và trọng số SSDlite: https://docs.pytorch.org/vision/main/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html
- Torchvision, cấu hình ngưỡng score mặc định và tham số model: https://github.com/pytorch/vision/blob/main/torchvision/models/detection/ssdlite.py
- PyTorch, cặp phiên bản cài đặt: https://pytorch.org/get-started/previous-versions/
- Open Images V7, nhãn hộp/giấy phép: https://storage.googleapis.com/openimages/web/factsfigures_v7.html

**Ngày chốt protocol:** 2026-11-30  
**Trạng thái:** CP0–CP4 hoàn tất cho 20 ảnh đã chọn; CP5 báo cáo/demo còn chờ.

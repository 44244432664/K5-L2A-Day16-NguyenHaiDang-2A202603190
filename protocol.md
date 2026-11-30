# Protocol thử nghiệm — Day 16, Đề A

## Mục tiêu và giả thuyết

Kiểm tra liệu xếp hạng ảnh theo dự đoán người nhỏ có độ tin cậy thấp của detector có tìm được nhiều ảnh chứa lỗi bỏ sót người nhỏ hơn lấy ảnh ngẫu nhiên hay không. Kết quả chỉ đo khả năng ưu tiên ảnh để kiểm tra/gán nhãn, không phải mức tăng recall sau huấn luyện.

## Dữ liệu và tách tập

- Nguồn: Open Images V7 validation, ảnh tải dưới dạng `Thumbnail300KURL`.
- Kho ứng viên gồm 113 ảnh. Lấy ID từ metadata với seed `1616`, tải được 133 ảnh, loại 9 ảnh thiếu hướng và 11 ảnh do quyền. Hai phương pháp dùng chung danh sách trong `dataset/pool_image_ids.txt`.
- Tập dev gồm 57 ảnh. Mẫu ban đầu được chọn theo nhãn người nhỏ để phát triển phương pháp. Trong 70 ảnh tải được, loại 10 ảnh thiếu hướng và 3 ảnh do quyền. Danh sách dùng cho CP2 nằm trong `dataset/dev_image_ids.txt`.
- Hai tập không giao nhau. Không dùng nhãn hộp của pool để xếp hạng hoặc chọn ảnh. Lưu các ID đã chọn vào `evidence/selected.csv` trước khi đọc `dataset/ground_truth_holdout/validation-annotations-bbox.csv`.
- Dùng thumbnail Flickr đúng như đã tải. Với hai ID có `Rotation=270` (dev `d289222f0d5e87ce`, pool `8193d6dd6369df6e`), đối chiếu ảnh tham chiếu Open Images xác nhận thumbnail đã đúng hướng. Với hai ảnh này, chỉ xoay **hộp nhãn nguồn** 270° ngược chiều kim đồng hồ: `[xmin,xmax,ymin,ymax] → [1-ymax,1-ymin,xmin,xmax]`. Tính chiều cao hộp theo chiều cao thực tế của thumbnail. CP2 dùng trực tiếp `dataset/dev_person_boxes_active_oriented.csv`. Áp dụng cùng quy tắc cho nhãn pool ở CP4.

## Detector và ngưỡng

- Mô hình: Torchvision `ssdlite320_mobilenet_v3_large`, trọng số `SSDLite320_MobileNet_V3_Large_Weights.COCO_V1`; lớp `person` có ID `1`.
- Môi trường dự kiến: `torch==2.9.0`, `torchvision==0.24.0`, chạy CPU; không huấn luyện lại.
- Đặt ngưỡng phát sinh đầu ra detector `score_thresh=0.05` để giữ proposal độ tin cậy thấp. Ngưỡng xác nhận detection là `confidence >= 0.30`.
- Ghép GT/dự đoán theo lớp `person`, IoU `>= 0.50`. Dùng hộp trong tọa độ ảnh thumbnail đã định hướng đúng.

## Định nghĩa lỗi mục tiêu

- GT người nhỏ: nhãn Open Images `Person` (`/m/01g317`), `IsGroupOf=0`, `IsDepiction=0`, chiều cao hộp `< 32 pixel` trên thumbnail sau hiệu chỉnh hướng.
- Một ảnh được đánh dấu `verified=true` nếu có ít nhất một GT người nhỏ không ghép được với detection `person` có confidence `>=0.30` và IoU `>=0.50`.
- Nếu ảnh được kiểm nhưng không có lỗi như trên, ghi `verified=false`. Ảnh chưa được xác minh không được gán `false`.

## Hai phương pháp và ngân sách

- `K=10` ảnh mỗi phương pháp, đều lấy từ cùng 113 ảnh pool đã chốt.
- Đề xuất: **near-miss small-person ranking**. Với mỗi ảnh, lấy điểm cao nhất trong các prediction `person` có chiều cao `<32 px` và `0.05 <= confidence < 0.30`; xếp giảm dần theo điểm. Nếu bằng điểm, xếp theo `sample_id` tăng dần. Chọn top 10. Nếu ảnh không có proposal phù hợp, điểm bằng 0.
- Baseline: lấy ngẫu nhiên 10 ảnh không lặp từ toàn pool, seed `1616`. Dùng Python 3.11, `random.Random(1616).sample(sorted(sample_ids), 10)`.
- SHA-256 của ba cột `method,rank,sample_id` đã khóa (CSV gồm tiêu đề, UTF-8, xuống dòng LF kể cả dòng cuối) là `853ee22ccb245a10cb754b739bb46e0c63e7474bf8df8644ef458f1ab462f3a5`.
- Ghi danh sách và rank của cả hai phương pháp trước khi mở nhãn pool. Hai danh sách có thể trùng ảnh; ghi nhận số ảnh trùng khi báo cáo.

## Chỉ số và giới hạn

- Đơn vị: ảnh. Tỷ lệ mỗi phương pháp = số ảnh `verified=true` / 10.
- Báo chênh lệch theo điểm phần trăm; nếu baseline bằng 0, chỉ báo chênh lệch tuyệt đối.
- Minh họa ít nhất 3 ảnh và ghi ít nhất một ca phương pháp chọn không đúng.
- Hạn chế cần nêu: trọng số COCO được đánh giá trên Open Images; hai bộ có thể khác phân phối. Heuristic không tìm được ca bỏ sót nếu detector không tạo proposal nhỏ với confidence từ 0.05 đến dưới 0.30. Pool nhỏ nên kết quả là PoC, không đại diện hiệu năng ngoài thực tế.
- Manifest nộp bài `data_manifest.csv` lưu ID, vai trò, nguồn, quyền và checksum. Cả 170 ảnh dev/pool đều có giấy phép CC BY 2.0 trên trang ảnh Flickr khi kiểm tra. Nhãn Open Images của Google LLC dùng CC BY 4.0. Khi công bố hình, ghi tiêu đề, tác giả, nguồn, giấy phép và các chỉnh sửa thực tế. Rà quyền trọng số trước khi phân phối.

## Tài liệu kỹ thuật

- Torchvision, mô hình và trọng số SSDlite: https://docs.pytorch.org/vision/main/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html
- Torchvision, cấu hình ngưỡng score mặc định và tham số model: https://github.com/pytorch/vision/blob/main/torchvision/models/detection/ssdlite.py
- PyTorch, cặp phiên bản cài đặt: https://pytorch.org/get-started/previous-versions/
- Open Images V7, nhãn hộp/giấy phép: https://storage.googleapis.com/openimages/web/factsfigures_v7.html
- Open Images, hướng ảnh và trường Rotation: https://storage.googleapis.com/openimages/web/2018-05-17-rotation-information.html

**Ngày chốt protocol:** 2026-11-30  
**Trạng thái:** CP0–CP4 hoàn tất. Đã khóa lựa chọn trước khi mở nhãn pool. Khi kiểm dev, duyệt dự đoán theo confidence giảm dần và ghép mỗi dự đoán với tối đa một hộp người nhỏ còn trống có IoU cao nhất đạt ngưỡng.

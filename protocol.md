# Protocol thử nghiệm — Day 16, Đề A

## Mục tiêu và giả thuyết

Kiểm tra liệu xếp hạng ảnh theo dự đoán người nhỏ có độ tin cậy thấp của detector có tìm được nhiều ảnh chứa lỗi bỏ sót người nhỏ hơn lấy ảnh ngẫu nhiên hay không. Kết quả chỉ đo khả năng ưu tiên ảnh để kiểm tra/gán nhãn, không phải mức tăng recall sau huấn luyện.

## Dữ liệu và tách tập

- Nguồn: Open Images V7 validation, ảnh tải dưới dạng `Thumbnail300KURL`.
- Kho ứng viên: `dataset/images_pool/`, 133 ảnh, ID được lấy ngẫu nhiên từ metadata bằng seed `1616`; danh sách cố định ở `dataset/pool_image_ids.txt`.
- Tập dev: `dataset/images_dev/`, 70 ảnh đã được chọn dựa trên nhãn người nhỏ. Chỉ dùng để phát triển/kiểm tra phương pháp; không tính vào kết quả cuối.
- Hai tập không giao nhau. Không dùng nhãn hộp của pool để xếp hạng hoặc chọn ảnh. Lưu các ID đã chọn vào `evidence/selected.csv` trước khi đọc `dataset/ground_truth_holdout/validation-annotations-bbox.csv`.
- Ảnh được định hướng theo trường `Rotation` trong metadata; cùng phép quay phải áp dụng cho ảnh và hộp nhãn. Nếu `Rotation` rỗng, giữ nguyên ảnh như đã tải và ghi giới hạn này.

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
**Trạng thái:** CP0 hoàn tất; chưa chạy mô hình, chưa chọn ID kết quả, chưa mở nhãn pool.

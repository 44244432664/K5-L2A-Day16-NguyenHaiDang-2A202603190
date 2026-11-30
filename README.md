# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

**NHOM42.** Với ngân sách kiểm tra 10 ảnh trong kho 113 ảnh, cách xếp hạng của nhóm tìm được 2 ảnh chứa người nhỏ bị SSDlite bỏ sót. Chọn ngẫu nhiên tìm được 1 ảnh.

## Vấn đề và nghiên cứu

Khi chỉ đủ thời gian kiểm tra 10 ảnh, có thể dùng đầu ra của detector để ưu tiên ảnh nào? Giả thuyết của nhóm là một khung người nhỏ có điểm ngay dưới ngưỡng phát hiện có thể báo hiệu ca bỏ sót. SSDlite320 với trọng số COCO_V1 trả về hộp, lớp và điểm tin cậy, đủ để thử giả thuyết này trên CPU. [Tài liệu SSDlite của Torchvision 0.24](https://docs.pytorch.org/vision/0.24/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html)

Nhóm lấy điểm cao nhất trong các dự đoán người có chiều cao dưới 32 px và độ tin cậy từ 0,05 đến dưới 0,30. Ảnh không có dự đoán phù hợp nhận điểm 0. Nhóm chọn 10 ảnh có điểm cao nhất, phá hòa theo ID tăng dần. Đối chứng chọn ngẫu nhiên 10 ảnh từ cùng kho với seed 1616. Sau khi khóa hai danh sách, một ảnh được tính có lỗi nếu ít nhất một hộp người nhỏ hợp lệ trong nhãn gốc không ghép được với dự đoán người đạt độ tin cậy ≥ 0,30 và IoU ≥ 0,50. [Quy tắc thử nghiệm](protocol.md)

## Dữ liệu và quyền sử dụng

Nhóm dùng Open Images V7 validation vì có nhãn khung người để kiểm chứng ca bỏ sót. Dev được chọn từ ảnh có nhãn người nhỏ. Pool lấy mẫu từ metadata (seed `1616`) trước khi đối chiếu nhãn. Trong 203 ảnh tải được, 19 ảnh thiếu hướng và 14 ảnh chưa xác nhận được giấy phép CC BY theo tiêu chí của nhóm. Hai tập cuối gồm **57 ảnh dev và 113 ảnh pool**, tách biệt theo ID ảnh và checksum. Chưa xác định được nhóm cảnh độc lập.

Tra ID dùng cho mỗi tập bằng cột `role` của [data_manifest.csv](data_manifest.csv). Mỗi ảnh sử dụng đều đã đối chiếu giấy phép CC BY 2.0 và tác giả trên trang Flickr của chính ảnh đó. Khi minh họa, ghi công và mô tả mọi chỉnh sửa. Nhãn khung do Google LLC cung cấp theo CC BY 4.0. [Nguồn và giấy phép Open Images](https://storage.googleapis.com/openimages/web/factsfigures_v7.html#licenses) · [Điều kiện CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

## Cài đặt và chạy lại

Demo chạy trên CPU với Python 3.11. Từ thư mục repo, tạo môi trường riêng và chạy lại mô hình trên ba ảnh minh họa. Lần chạy đầu cần kết nối mạng để Torchvision tải trọng số COCO_V1. Các trọng số huấn luyện sẵn có thể chịu điều khoản của dữ liệu huấn luyện. [Thông tin của Torchvision về quyền sử dụng trọng số](https://github.com/pytorch/vision#pre-trained-model-license)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.9.0 torchvision==0.24.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -B run_pool.py --demo
```

Demo đối chiếu điểm vừa tính với bảng CP3 và báo lỗi nếu chênh quá 0,000001. Kết quả chạy thử từ bộ tệp nộp:

```text
a8852b93fac788d4  0.198823
465cc20ecb9331de  0.073507
8af0b106463da353  0.084254
```

Để chạy lại toàn bộ thí nghiệm trên máy nhóm, dùng cùng môi trường và thư mục `dataset/` đã chuẩn bị ở CP1. Chạy lần lượt `run_dev.py` (57 ảnh dev), `run_pool.py` (xếp hạng và khóa lựa chọn), rồi `verify_pool.py` (đối chiếu nhãn). Các đầu vào cho từng tập được mô tả trong [protocol.md](protocol.md).

## Đối chứng và kết quả

Trên dev, SSDlite bỏ sót cả 127 hộp người nhỏ đủ điều kiện, phân bố trên 56/57 ảnh. Có 51/57 ảnh có điểm xếp hạng dương. Ảnh `oi-277f8ab65ddf8eaf` có một người nhỏ bị bỏ sót dù điểm xếp hạng bằng 0. Dev được chọn theo nhãn người nhỏ. CP3 đã chạy trên 113 ảnh pool bằng `python -B run_pool.py` trong cùng môi trường CPU với CP2. Mỗi phương pháp chọn 10 ảnh, hai danh sách trùng 2 ảnh. CP4 đã xác minh 18 ảnh riêng biệt bằng nhãn Open Images sau khi kiểm tra mã khóa CP3. Chạy lại bằng `python -B verify_pool.py` với dữ liệu CP1 và tệp nhãn validation đã tải. [Điểm của toàn pool](evidence/pool_scores.csv) · [Danh sách đã khóa](evidence/selected.csv). [Kết quả từng ảnh dev](evidence/dev_results.csv)

| Cách chọn | Ảnh có ít nhất một người nhỏ bị bỏ sót / số ảnh chọn | Tỷ lệ |
|---|---:|---:|
| Chọn ngẫu nhiên, seed 1616 | 1/10 | 10% |
| Xếp hạng theo điểm dự đoán người nhỏ dưới ngưỡng | 2/10 | 20% |

Nhóm tìm thêm một ảnh có lỗi với cùng ngân sách, chênh **+10 điểm phần trăm**. Hai ảnh xuất hiện ở cả hai danh sách đều có `verified=false`. [Đối chiếu nhãn của từng ảnh](evidence/verification.csv)

## Phân tích lỗi và bước tiếp theo

![Cách nhóm, hạng 3. Detector bỏ sót cả bốn người nhỏ có nhãn. Ảnh đóng góp một ca đúng.](evidence/a8852b93fac788d4.jpg)

Cách nhóm, hạng 3. Detector bỏ sót cả bốn người nhỏ có nhãn. Ảnh đóng góp một ca đúng. *Edificio Inteligente EPM and Parque de los Pies Descalzos* — Jorge Láscar. Dùng nguyên thumbnail Flickr. [Ảnh nguồn](https://www.flickr.com/photos/jlascar/5082436535) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

![Ngẫu nhiên, hạng 7. Có một người nhỏ được gán nhãn và detector bỏ sót người này.](evidence/465cc20ecb9331de.jpg)

Ngẫu nhiên, hạng 7. Có một người nhỏ được gán nhãn và detector bỏ sót người này. *DSC05475.JPG* — Mark Hardie. Dùng nguyên thumbnail Flickr. [Ảnh nguồn](https://www.flickr.com/photos/markhardie/2106215098) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

![Cách nhóm, hạng 10. Ảnh có 10 hộp người hợp lệ nhưng cả 10 đều cao từ 32 px trở lên. Đây là một ca chọn sai.](evidence/8af0b106463da353.jpg)

Cách nhóm, hạng 10. Ảnh có 10 hộp người hợp lệ nhưng cả 10 đều cao từ 32 px trở lên. Đây là một ca chọn sai. *ITU Telecom World 2013 Showfloor* — ITU Pictures. Dùng nguyên thumbnail Flickr. [Ảnh nguồn](https://www.flickr.com/photos/itupictures/10957902793) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

Một khung dự đoán nhỏ có điểm gần ngưỡng vẫn có thể xuất hiện khi các hộp người thật đều lớn. Kết quả phụ thuộc vào các hộp được gán nhãn trong Open Images. Với 10 lượt chọn mỗi cách, một ảnh đã làm thay đổi tỷ lệ 10 điểm phần trăm. Có thể kiểm tra độ ổn định bằng một pool độc lập với cùng quy tắc.

## Demo và đóng góp

Bước demo đã chạy thử: tính lại điểm cho ba ảnh đi kèm và đối chiếu với CP3. Ca để giải thích là ảnh hạng 10 của nhóm: điểm 0,084254 giúp ảnh lọt vào danh sách, nhưng cả 10 hộp người có nhãn đều cao từ 32 px trở lên. Demo minh họa khả năng ưu tiên ảnh để kiểm tra, không phải mức tăng recall của detector.

Đóng góp dưới đây được tổng hợp theo phân công của nhóm và các đầu ra hiện có. Repo ghi nhận đã chạy thử demo; chưa có xác nhận về buổi trình bày.

| Thành viên | Phần việc và minh chứng |
|---|---|
| Nguyễn Hải Đăng | Phối hợp xây dựng phương pháp và baseline: xếp hạng ảnh, chọn ngẫu nhiên cùng ngân sách `K=10`, khóa danh sách ID. Minh chứng: [danh sách đã khóa](evidence/selected.csv). |
| Cao Quang Linh | Chạy detector trên dev/pool, phối hợp xếp hạng và chọn baseline; viết mã xác minh `verify_pool.py`. Minh chứng: [mã chạy dev](run_dev.py), [mã chạy pool và demo](run_pool.py), [mã xác minh](verify_pool.py), [điểm toàn pool](evidence/pool_scores.csv). |
| Đặng Quốc Thái | Đề xuất ý tưởng xác minh và kiểm tra đầu ra của `verify_pool.py`; phụ trách đánh giá, báo cáo và demo: đối chiếu nhãn sau khi khóa, tính tỷ lệ, chuẩn bị ảnh minh họa và phân tích ca sai. Minh chứng: [kết quả từng ảnh](evidence/verification.csv) và phần phân tích lỗi ở trên. |
| Đặng Minh Quân | Phụ trách protocol/nghiên cứu: định nghĩa lỗi, ngưỡng, giả thuyết và tài liệu tham khảo. Minh chứng: [protocol](protocol.md), [tổng hợp thí nghiệm](submission.json). |
| Nguyễn Tuấn Hưng | Phụ trách dữ liệu/quyền: rà nguồn, giấy phép, ghi công và ảnh minh họa được phép chia sẻ. Minh chứng: [manifest dữ liệu](data_manifest.csv) và ghi công ba ảnh ở trên. |

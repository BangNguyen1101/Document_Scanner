# Mini Document Scanner

Dự án quét tài liệu tự động từ ảnh chụp, hỗ trợ nhiều trang trong một ảnh. Ứng dụng tự động phát hiện các trang tài liệu, chỉnh sửa góc nhìn (perspective correction), và xuất ra file PNG hoặc PDF chất lượng cao.

## 📋 Mục lục

- [Tính năng](#tính-năng)
- [Cấu trúc dự án](#cấu-trúc-dự-án)
- [Yêu cầu hệ thống](#yêu-cầu-hệ-thống)
- [Cài đặt](#cài-đặt)
- [Cách sử dụng](#cách-sử-dụng)
  - [Sử dụng Command Line](#sử-dụng-command-line)
  - [Sử dụng Web Interface](#sử-dụng-web-interface)
- [Giải thích các tham số](#giải-thích-các-tham-số)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)

## ✨ Tính năng

- **Tự động phát hiện nhiều trang**: Tìm và xử lý nhiều trang tài liệu trong một ảnh
- **Chỉnh sửa góc nhìn**: Tự động chỉnh sửa góc nghiêng và biến dạng của tài liệu
- **Tăng cường chất lượng**: Tăng tương phản và độ nét trước khi xử lý
- **Xuất nhiều định dạng**: Hỗ trợ xuất PNG cho từng trang và PDF tổng hợp
- **Giao diện web**: Ứng dụng web Flask với UI đẹp mắt, dễ sử dụng
- **Chế độ debug**: Xem các bước trung gian trong quá trình xử lý

## Cấu trúc dự án

```
NMXLA_NEW/
├── DocumentScanner.py    # Module chính xử lý scan tài liệu
├── web_app.py            # Ứng dụng web Flask
├── uploads/              # Thư mục lưu ảnh upload (tự động tạo)
├── output/               # Thư mục lưu kết quả scan
│   ├── scan_01.png      # Các trang đã scan
│   ├── scan_02.png
│   ├── ...
│   ├── scanned.pdf      # File PDF tổng hợp
│   └── debug/           # Các bước trung gian (khi bật debug)
│       ├── resized.png
│       ├── edged.png
│       ├── overlay.png
│       └── scan_XX_*.png
└── README.md           
```

## Yêu cầu hệ thống

- Python 3.7 trở lên
- Các thư viện Python (xem phần Cài đặt)

## Cài đặt
### 1. Clone hoặc tải project về máy
### 2. Cài đặt các thư viện cần thiết

```bash
pip install opencv-python imutils numpy scikit-image Pillow flask
```

Hoặc tạo file `requirements.txt` với nội dung:

```
opencv-python>=4.5.0
imutils>=0.5.4
numpy>=1.19.0
scikit-image>=0.18.0
Pillow>=8.0.0
flask>=2.0.0
```

Sau đó chạy:

```bash
pip install -r requirements.txt
```

## Cách sử dụng

### Sử dụng Command Line

Chạy script trực tiếp từ terminal:

```bash
python DocumentScanner.py --image <đường_dẫn_ảnh> [các_tham_số]
```

**Ví dụ cơ bản:**

```bash
# Scan ảnh mặc định 
python DocumentScanner.py

# Scan ảnh cụ thể
python DocumentScanner.py --image uploads/a.png

# Scan với các tham số tùy chỉnh
python DocumentScanner.py --image uploads/a.png --max-pages 10 --block-size 15 --offset 12

# Bật chế độ debug để xem các bước trung gian
python DocumentScanner.py --image uploads/a.png --debug

# Tắt tăng cường chất lượng
python DocumentScanner.py --image uploads/a.png --no-enhance

# Không xuất PDF, chỉ xuất PNG
python DocumentScanner.py --image uploads/a.png --no-pdf
```

**Các tham số có sẵn:**

| Tham số | Mô tả | Mặc định |
|---------|-------|----------|
| `--image` | Đường dẫn đến file ảnh đầu vào | `b.jpg` |
| `--max-pages` | Số trang tối đa cần tìm | `5` |
| `--min-area` | Ngưỡng diện tích/tổng ảnh (0-1) | `0.02` |
| `--block-size` | Kích thước lân cận cho threshold (phải là số lẻ) | `11` |
| `--offset` | Offset cho threshold | `10` |
| `--no-enhance` | Tắt tăng tương phản/nét | `False` |
| `--clahe-clip` | Độ clip CLAHE (tương phản cục bộ) | `2.0` |
| `--sharpen-alpha` | Hệ số sharpen (unsharp mask) | `1.5` |
| `--debug` | Lưu các bước trung gian | `False` |
| `--out-dir` | Thư mục lưu kết quả | `output` |
| `--no-pdf` | Không xuất PDF | `False` |

### Sử dụng Web Interface

Khởi động ứng dụng web:

```bash
python web_app.py
```

Sau đó mở trình duyệt và truy cập: **http://localhost:5000**

**Các bước sử dụng:**

1. **Upload ảnh**: Chọn file ảnh từ máy tính của bạn
2. **Cấu hình tham số**: Điều chỉnh các tham số xử lý nếu cần:
   - **Block size**: Kích thước lân cận cho threshold (số lẻ)
   - **Offset**: Độ offset cho threshold
   - **Max pages**: Số trang tối đa cần tìm
   - **Min area ratio**: Ngưỡng diện tích tối thiểu
   - **CLAHE clip**: Độ tăng tương phản cục bộ
   - **Sharpen alpha**: Hệ số làm nét
   - **Enable enhance**: Bật/tắt tăng cường chất lượng
3. **Nhấn nút "Scan"**: Chờ quá trình xử lý hoàn tất
4. **Xem kết quả**: 
   - Xem các trang đã scan trong accordion
   - Click vào từng trang để xem chi tiết các bước xử lý
   - Tải file PDF tổng hợp bằng nút "Tải PDF"

## 📖 Giải thích các tham số

### Block Size
- **Mô tả**: Kích thước vùng lân cận để tính toán ngưỡng threshold
- **Giá trị**: Phải là số lẻ (3, 5, 7, 9, 11, 13, ...)
- **Ảnh hưởng**: 
  - Giá trị nhỏ: Nhạy cảm hơn với chi tiết nhỏ, có thể tạo nhiều nhiễu
  - Giá trị lớn: Mượt mà hơn nhưng có thể mất chi tiết

### Offset
- **Mô tả**: Độ lệch ngưỡng để điều chỉnh độ sáng/tối
- **Giá trị**: Số nguyên dương
- **Ảnh hưởng**:
  - Giá trị nhỏ: Ảnh tối hơn
  - Giá trị lớn: Ảnh sáng hơn

### Max Pages
- **Mô tả**: Số lượng trang tối đa mà thuật toán sẽ tìm kiếm
- **Giá trị**: Số nguyên dương
- **Lưu ý**: Nếu ảnh có nhiều trang hơn giá trị này, chỉ các trang lớn nhất sẽ được phát hiện

### Min Area Ratio
- **Mô tả**: Tỷ lệ diện tích tối thiểu của một trang so với toàn bộ ảnh
- **Giá trị**: Số thập phân từ 0.01 đến 1.0
- **Ảnh hưởng**:
  - Giá trị nhỏ: Phát hiện được nhiều trang nhỏ hơn
  - Giá trị lớn: Chỉ phát hiện các trang lớn

### CLAHE Clip
- **Mô tả**: Độ clip cho thuật toán CLAHE (Contrast Limited Adaptive Histogram Equalization)
- **Giá trị**: Số thập phân (thường từ 1.0 đến 4.0)
- **Ảnh hưởng**: Điều chỉnh độ tương phản cục bộ

### Sharpen Alpha
- **Mô tả**: Hệ số làm nét ảnh (unsharp mask)
- **Giá trị**: Số thập phân ≥ 1.0
- **Ảnh hưởng**:
  - Giá trị 1.0: Không làm nét
  - Giá trị > 1.0: Làm nét mạnh hơn

## 📂 Cấu trúc thư mục

### Thư mục `output/`
Chứa các file kết quả sau khi scan:
- `scan_01.png`, `scan_02.png`, ...: Các trang đã scan (định dạng PNG)
- `scanned.pdf`: File PDF tổng hợp tất cả các trang

### Thư mục `output/debug/` (khi bật `--debug`)
Chứa các bước trung gian trong quá trình xử lý:
- `resized.png`: Ảnh đã resize để xử lý nhanh hơn
- `edged.png`: Ảnh sau khi phát hiện cạnh (Canny edge detection)
- `overlay.png`: Ảnh với các điểm góc được đánh dấu
- `scan_XX_warped.png`: Ảnh sau khi chỉnh góc nhìn (perspective correction)
- `scan_XX_gray.png`: Ảnh xám
- `scan_XX_enhanced.png`: Ảnh sau khi tăng cường chất lượng

### Thư mục `uploads/`
Chứa các file ảnh được upload qua web interface (tự động tạo khi cần)

## 🔍 Quy trình xử lý

1. **Đọc ảnh**: Load ảnh từ file
2. **Resize**: Giảm kích thước để xử lý nhanh hơn
3. **Chuyển sang xám**: Chuyển đổi sang ảnh xám
4. **Làm mờ**: Áp dụng Gaussian blur để giảm nhiễu
5. **Phát hiện cạnh**: Sử dụng Canny edge detection
6. **Tìm contour**: Tìm các đường viền và lọc ra các tứ giác
7. **Sắp xếp**: Sắp xếp các trang theo diện tích
8. **Chỉnh góc nhìn**: Áp dụng perspective transformation cho từng trang
9. **Tăng cường**: Tăng tương phản và độ nét (nếu bật)
10. **Threshold**: Áp dụng adaptive threshold để tạo ảnh đen trắng
11. **Xuất file**: Lưu kết quả dưới dạng PNG và PDF

## ⚠️ Lưu ý

- Ảnh đầu vào nên có độ phân giải tốt và ánh sáng đều
- Tài liệu trong ảnh nên có đường viền rõ ràng để thuật toán phát hiện tốt hơn
- Nếu không phát hiện được trang, thử điều chỉnh `--min-area` xuống thấp hơn
- Block size phải là số lẻ, nếu nhập số chẵn sẽ tự động được tăng lên 1



# ⏱️ Timeora — Focus Timer

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-2C5282?style=for-the-badge)
![Matplotlib](https://img.shields.io/badge/Charts-Matplotlib-11557C?style=for-the-badge)

> **Timeora** là ứng dụng desktop nhỏ gọn viết bằng Python (Tkinter + Matplotlib) hỗ trợ đếm ngược thời gian tập trung, đếm số phiên hoàn thành và trực quan hóa kết quả theo phiên làm việc hiện tại.

---

## 📖 Mục lục

- [Tổng quan](#-tổng-quan)
- [Tính năng](#-tính-năng)
- [Cấu trúc dự án](#-cấu-trúc-dự-án)
- [Bản đồ chức năng trong mã nguồn](#-bản-đồ-chức-năng-trong-mã-nguồn)
- [Cài đặt & Chạy ứng dụng](#-cài-đặt--chạy-ứng-dụng)
- [Hướng dẫn sử dụng](#-hướng-dẫn-sử-dụng)
- [Giấy phép](#-giấy-phép)

---

## 🎯 Tổng quan

**Timeora** được thiết kế tối giản, không cần cơ sở dữ liệu hay cài đặt phức tạp:
- Chạy trực tiếp trên desktop với giao diện **Tkinter** gọn nhẹ.
- Ghi nhận số phiên hoàn thành ngay trong phiên chạy (lưu tạm trong bộ nhớ RAM qua danh sách `history`).
- Hiển thị biểu đồ cột thống kê thời lượng từng phiên bằng **Matplotlib**.

---

## ✨ Tính năng

- **4 mốc thời gian phổ biến có sẵn:** `15 phút`, `25 phút` (Pomodoro), `45 phút` và `60 phút`.
- **Tùy chỉnh thời gian linh hoạt:** Nhập số phút bất kỳ từ `1` đến `180` phút (có kiểm tra dữ liệu đầu vào).
- **Điều khiển đồng hồ:** Hỗ trợ **Bắt đầu (Start)**, **Tạm dừng (Pause)** và **Đặt lại (Reset)**.
- **Đếm số phiên hoàn thành:** Tự động cập nhật số phiên và tổng số phút đã hoàn thành trên giao diện.
- **Âm thanh thông báo:** Phát tiếng chuông khi hết giờ (`winsound` trên Windows, fallback `bell()` trên macOS/Linux).
- **Biểu đồ thống kê:** Vẽ biểu đồ cột hiển thị thời lượng của từng phiên hoàn thành bằng Matplotlib.

---

## 📂 Cấu trúc dự án

```text
Timeora/
│
├── main.py              # Giao diện Tkinter và toàn bộ logic đồng hồ
├── statistics.py        # Biểu đồ cột Matplotlib
├── requirements.txt     # Thư viện phụ thuộc (matplotlib)
├── .gitignore           # Bỏ qua file cache/tạm khi đưa lên GitHub
└── README.md            # Tài liệu hướng dẫn dự án
```

---

## 🗺️ Bản đồ chức năng trong mã nguồn

| Chức năng | File | Vị trí (Hàm / Biến) |
| :--- | :--- | :--- |
| Xây dựng giao diện chính | `main.py` | `TimeoraApp.build_ui()` |
| 4 mốc thời gian có sẵn (`15`, `25`, `45`, `60` phút) | `main.py` | `PRESETS`, `TimeoraApp.set_time()` |
| Tùy chỉnh thời gian nhập tay (`1–180` phút) | `main.py` | `TimeoraApp.apply_custom()` |
| Điều khiển Start / Pause / Reset | `main.py` | `start()`, `pause()`, `reset()` |
| Vòng lặp đếm ngược từng giây | `main.py` | `countdown()`, `update_display()` |
| Đếm số phiên & xử lý khi hết giờ | `main.py` | `self.history`, `complete_session()` |
| Âm thanh thông báo | `main.py` | `TimeoraApp.play_sound()` |
| Biểu đồ cột Matplotlib | `statistics.py` | `show_chart()` |

---

## ⚙️ Cài đặt & Chạy ứng dụng

### Yêu cầu
- **Python 3.8+** (đã tích hợp sẵn `tkinter` và `winsound` trên Windows).
- Thư viện `matplotlib`.

### Các bước thực hiện

```bash
# 1. Clone dự án về máy
git clone https://github.com/<ten-tai-khoan>/Timeora.git
cd Timeora

# 2. Cài đặt thư viện
pip install -r requirements.txt

# 3. Chạy ứng dụng
python main.py
```

---

## 🚀 Hướng dẫn sử dụng

1. **Chọn thời gian:** Nhấn một trong 4 nút `15p`, `25p`, `45p`, `60p` hoặc nhập số phút tùy chỉnh rồi nhấn **Đặt** (hoặc `Enter`).
2. **Điều khiển:** Nhấn **Bắt đầu** để đếm ngược, **Tạm dừng** khi cần nghỉ, hoặc **Đặt lại** để quay về mốc thời gian ban đầu.
3. **Hoàn thành phiên:** Khi đồng hồ về `00:00`, ứng dụng phát âm thanh thông báo, hiện hộp thoại chúc mừng và tự động cộng vào bộ đếm số phiên.
4. **Xem thống kê:** Nhấn **Xem biểu đồ thống kê** để xem biểu đồ cột thời lượng các phiên đã hoàn thành trong lần chạy hiện tại.

---

## 📄 Giấy phép

Dự án phục vụ mục đích học tập và thuyết trình học phần, phát hành theo giấy phép **MIT License**.

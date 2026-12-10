# ⏱️ Timeora — Focus Timer

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-2C5282?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-None-22C55E?style=for-the-badge)

> **Timeora** là ứng dụng desktop đếm ngược thời gian tập trung tối giản viết bằng Python & Tkinter — **không cần cài thêm thư viện ngoài**, không cần cơ sở dữ liệu, chạy trực tiếp ngay sau khi tải về.

---

## 📖 Mục lục

- [Tổng quan](#-tổng-quan)
- [Tính năng](#-tính-năng)
- [Cấu trúc dự án](#-cấu-trúc-dự-án)
- [Bản đồ chức năng trong mã nguồn](#-bản-đồ-chức-năng-trong-mã-nguồn)
- [Cách chạy ứng dụng](#-cách-chạy-ứng-dụng)
- [Hướng dẫn sử dụng](#-hướng-dẫn-sử-dụng)
- [Giấy phép](#-giấy-phép)

---

## 🎯 Tổng quan

**Timeora** được xây dựng hoàn toàn bằng thư viện chuẩn của Python (`tkinter`, `ctypes`, `winsound`) với mục tiêu gọn nhẹ, dễ đọc và dễ trình bày:
- Hiển thị sắc nét trên màn hình Windows độ phân giải cao (hỗ trợ HiDPI).
- Toàn bộ mã nguồn nằm gọn trong một file `main.py` duy nhất, chia thành 4 phần rõ ràng.

---

## ✨ Tính năng

- **4 mốc thời gian phổ biến có sẵn:** `15p`, `25p` (Pomodoro), `45p` và `60p`.
- **Tùy chỉnh thời gian linh hoạt:** Nhập số phút bất kỳ từ `1` đến `180` phút (có kiểm tra dữ liệu đầu vào).
- **Điều khiển đồng hồ:** Hỗ trợ **Bắt đầu (Start)**, **Tạm dừng (Pause)** và **Đặt lại (Reset)**.
- **Đếm số phiên hoàn thành:** Tự động cộng dồn số phiên và tổng số phút đã hoàn thành ngay trên giao diện.
- **Âm thanh thông báo:** Phát tiếng chuông khi hết giờ (`winsound` trên Windows, fallback `bell()` trên macOS/Linux).

---

## 📂 Cấu trúc dự án

```text
Timeora/
│
├── main.py        # Toàn bộ giao diện Tkinter và logic ứng dụng
├── .gitignore     # Bỏ qua file tạm khi đẩy lên GitHub
└── README.md      # Tài liệu giới thiệu & hướng dẫn sử dụng
```

---

## 🗺️ Bản đồ chức năng trong mã nguồn

| Chức năng | Vị trí trong `main.py` |
| :--- | :--- |
| Tối ưu độ nét HiDPI trên Windows | `SetProcessDpiAwareness(1)` (đầu file) |
| Xây dựng giao diện chính | `TimeoraApp.build_ui()` |
| 4 mốc thời gian có sẵn (`15`, `25`, `45`, `60` phút) | `PRESETS`, `TimeoraApp.set_time()` |
| Nhập thời gian tùy chỉnh (`1–180` phút) | `TimeoraApp.apply_custom()` |
| Điều khiển Start / Pause / Reset | `start()`, `pause()`, `reset()` |
| Vòng lặp đếm ngược từng giây | `countdown()`, `update_display()` |
| Đếm số phiên & phát âm thanh khi hoàn thành | `complete_session()` |

---

## ⚙️ Cách chạy ứng dụng

Chỉ cần **Python 3.8+** (không cần cài đặt thêm bất kỳ gói `pip` nào):

```bash
# 1. Clone dự án về máy
git clone https://github.com/<ten-tai-khoan>/Timeora.git
cd Timeora

# 2. Chạy ứng dụng
python main.py
```

---

## 🚀 Hướng dẫn sử dụng

1. **Chọn thời gian:** Nhấn một trong 4 nút `15p`, `25p`, `45p`, `60p` hoặc nhập số phút tùy chỉnh rồi nhấn **Đặt** (hoặc phím `Enter`).
2. **Điều khiển:** Nhấn **Bắt đầu** để đếm ngược, **Tạm dừng** khi cần nghỉ, hoặc **Đặt lại** để quay về mốc thời gian ban đầu.
3. **Hoàn thành phiên:** Khi đồng hồ về `00:00`, ứng dụng phát âm thanh thông báo, hiện hộp thoại chúc mừng và tự động tăng bộ đếm số phiên.

---

## 📄 Giấy phép

Dự án phục vụ mục đích học tập và thuyết trình học phần, phát hành theo giấy phép **MIT License**.

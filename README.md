# ⏱️ Timeora — Focus Timer

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-2C5282?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-None-22C55E?style=for-the-badge)

> **Timeora** là ứng dụng desktop đếm ngược thời gian tập trung theo phương pháp Pomodoro viết bằng Python & Tkinter — tách rõ từng chức năng theo module, **không cần cài thư viện ngoài**, không cần cơ sở dữ liệu.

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

**Timeora** được xây dựng hoàn toàn bằng thư viện chuẩn của Python (`tkinter`, `ctypes`, `winsound`) và tách gọn thành **3 module độc lập** (Giao diện – Logic đồng hồ – Âm thanh), giúp mã nguồn ngắn gọn, dễ đọc và dễ thuyết trình từng tính năng:
- Hỗ trợ **HiDPI** hiển thị sắc nét trên màn hình Windows độ phân giải cao.
- Không sinh thư mục tạm `__pycache__` khi chạy.

---

## ✨ Tính năng

- **Chế độ Tập trung / Nghỉ ngắn (Pomodoro):** Chuyển nhanh giữa phiên tập trung và phiên nghỉ ngắn `5 phút` (chỉ cộng số phiên hoàn thành khi kết thúc phiên tập trung).
- **4 mốc thời gian phổ biến có sẵn:** `15p`, `25p`, `45p` và `60p`.
- **Tùy chỉnh thời gian linh hoạt:** Nhập số phút bất kỳ từ `1` đến `180` phút (có kiểm tra dữ liệu đầu vào).
- **Đổi màu đồng hồ theo thời gian còn lại:**
  - ⚪ **Trắng:** Khi thời gian còn nhiều (`> 1/3` tổng thời gian).
  - 🟡 **Vàng:** Khi còn `≤ 1/3` tổng thời gian.
  - 🔴 **Đỏ dịu:** Khi còn `≤ 5 phút cuối` (hoặc `≤ 20%` đối với các phiên ngắn dưới 25 phút).
- **Hiển thị trạng thái trực quan:** Hiện rõ biểu tượng và chữ trạng thái ngay dưới đồng hồ (`● Sẵn sàng`, `▶ Đang chạy`, `⏸ Tạm dừng (Paused)`).
- **Điều khiển đồng hồ & Phím tắt:** Hỗ trợ **Bắt đầu (Start)**, **Tạm dừng (Pause)**, **Đặt lại (Reset)** cùng phím tắt `Space` (Chạy/Dừng) và `R` (Đặt lại).
- **Đếm số phiên hoàn thành:** Tự động cộng dồn số phiên và tổng số phút tập trung trên giao diện.
- **Âm thanh thông báo (có nút Bật/Tắt):** Phát chuông báo khi hết giờ (`winsound` trên Windows, fallback `bell()` trên macOS/Linux) và cho phép tắt tiếng khi học nơi yên tĩnh.
- **Ghim cửa sổ (Always on Top):** Giữ đồng hồ luôn nổi trên cùng để dễ theo dõi khi học tập hoặc làm việc.

---

## 📂 Cấu trúc dự án

```text
Timeora/
│
├── main.py        # Giao diện Tkinter, hiển thị trạng thái, phím tắt & ghim cửa sổ
├── timer.py       # Logic đồng hồ: Focus/Break, đổi màu theo thời gian, Start/Pause/Reset & đếm phiên
├── sound.py       # Tính năng phát âm thanh thông báo (hỗ trợ bật/tắt)
├── .gitignore     # Bỏ qua file tạm khi đẩy lên GitHub
└── README.md      # Tài liệu giới thiệu & hướng dẫn sử dụng
```

---

## 🗺️ Bản đồ chức năng trong mã nguồn

| Chức năng | File | Vị trí (Hàm / Biến) |
| :--- | :--- | :--- |
| Giao diện chính, HiDPI & không tạo `__pycache__` | `main.py` | `TimeoraApp.build_ui()`, `SetProcessDpiAwareness(1)` |
| Chuyển chế độ Tập trung / Nghỉ ngắn (Pomodoro) | `timer.py`, `main.py` | `FocusTimer.set_mode()`, `switch_mode()` |
| 4 mốc thời gian chọn nhanh (`15`, `25`, `45`, `60` phút) | `timer.py` | `PRESETS`, `FocusTimer.set_minutes()` |
| Tùy chỉnh thời gian nhập tay (`1–180` phút) | `main.py` | `TimeoraApp.apply_custom()` |
| Đổi màu đồng hồ (Trắng → Vàng → Đỏ dịu) | `timer.py`, `main.py` | `FocusTimer.get_time_color()`, `update_display()` |
| Trạng thái Sẵn sàng / Đang chạy / Paused | `timer.py`, `main.py` | `self.state`, `STATUS_STYLES`, `self.status_label` |
| Điều khiển Start / Pause / Reset & đếm ngược | `timer.py` | `start()`, `pause()`, `reset()`, `_countdown()` |
| Phím tắt bàn phím (`Space`, `R`) | `main.py` | `TimeoraApp.on_key()` |
| Đếm số phiên hoàn thành (chỉ tính phiên Tập trung) | `timer.py` | `sessions`, `total_minutes`, `_countdown()` |
| Ghim cửa sổ luôn nổi trên cùng (Always on Top) | `main.py` | `self.topmost`, `attributes("-topmost", ...)` |
| Âm thanh thông báo & bật/tắt tiếng (Mute) | `sound.py`, `main.py` | `play_done_sound()`, `self.sound_enabled` |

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

1. **Chọn chế độ & thời gian:** Chọn **Tập trung** (mốc nhanh `15p`, `25p`, `45p`, `60p` hoặc tự nhập `1–180` phút) hoặc chuyển sang **Nghỉ ngắn (5p)**.
2. **Điều khiển đồng hồ:** Nhấn nút **Bắt đầu / Tạm dừng / Đặt lại**, hoặc dùng phím tắt `Space` (Chạy/Dừng) và `R` (Đặt lại).
3. **Quan sát trạng thái & màu sắc:** Dòng trạng thái dưới đồng hồ cho biết đang **Đang chạy** hay **Tạm dừng (Paused)**; chữ số đồng hồ tự đổi sang **vàng** khi còn 1/3 thời gian và **đỏ dịu** khi sắp hết giờ.
4. **Tùy chọn nhanh:** Tích/bỏ tích **Âm thanh** để bật/tắt chuông báo, hoặc tích **Ghim cửa sổ** để đồng hồ luôn hiện trên các ứng dụng khác.

---

## 📄 Giấy phép

Dự án phục vụ mục đích học tập và thuyết trình học phần, phát hành theo giấy phép **MIT License**.

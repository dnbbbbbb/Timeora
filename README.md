# ⏱️ Timeora — Focus Timer

> *Focus better. Achieve more.*

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-2C5282?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-0EA5E9?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-None-22C55E?style=for-the-badge)

**Timeora** là ứng dụng desktop đếm ngược thời gian tập trung theo phương pháp Pomodoro viết bằng Python & Tkinter — tách rõ từng chức năng theo module, **không cần cài thư viện ngoài**, hỗ trợ chạy trực tiếp bằng file `.exe` trên Windows (không cần cài Python) và chạy mượt trên macOS / Linux.

---

## 📖 Mục lục

- [⏱️ Timeora — Focus Timer](#️-timeora--focus-timer)
  - [📖 Mục lục](#-mục-lục)
  - [📸 Hình ảnh \& Video demo](#-hình-ảnh--video-demo)
  - [🎯 Tổng quan](#-tổng-quan)
  - [✨ Tính năng](#-tính-năng)
  - [📂 Cấu trúc dự án](#-cấu-trúc-dự-án)
  - [🗺️ Bản đồ chức năng trong mã nguồn](#️-bản-đồ-chức-năng-trong-mã-nguồn)
  - [⚡ Cách tải \& chạy nhanh](#-cách-tải--chạy-nhanh)
    - [🪟 Cách 1: Dành cho người dùng Windows (Không cần cài Python)](#-cách-1-dành-cho-người-dùng-windows-không-cần-cài-python)
    - [🍎 Cách 2: Dành cho người dùng macOS / Linux (hoặc chạy từ mã nguồn)](#-cách-2-dành-cho-người-dùng-macos--linux-hoặc-chạy-từ-mã-nguồn)
  - [📦 Đóng gói lại ứng dụng](#-đóng-gói-lại-ứng-dụng)
  - [🛠️ Khắc phục lỗi thường gặp](#️-khắc-phục-lỗi-thường-gặp)
    - [Lỗi: `Python was not found; run without arguments to install from the Microsoft Store...`](#lỗi-python-was-not-found-run-without-arguments-to-install-from-the-microsoft-store)
  - [🚀 Hướng dẫn sử dụng](#-hướng-dẫn-sử-dụng)
  - [👤 Tác giả \& Liên hệ](#-tác-giả--liên-hệ)

---

## 📸 Hình ảnh & Video demo

> 🎬 **Video demo & hướng dẫn sử dụng (1 phút 30 giây):** Xem hoặc tải trực tiếp tại **[assets/Timeora_Demo.mp4](assets/Timeora_Demo.mp4)** *(kèm giọng thuyết minh tiếng Việt & hiệu ứng thao tác chuột/bàn phím)*.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="assets/preview.png" alt="Tổng quan giao diện Timeora" width="290" /><br />
      <b>1. Tổng quan & Trạng thái Sẵn sàng</b><br />
      <sub>Chọn nhanh 4 mốc thời gian hoặc nhập tùy chỉnh theo phút & giây; nút <code>⏸ Tạm dừng</code> & <code>↺ Đặt lại</code> tự động mờ khi chưa bắt đầu.</sub>
    </td>
    <td align="center" width="50%">
      <img src="assets/running.png" alt="Trạng thái Đang chạy và cảnh báo vàng" width="290" /><br />
      <b>2. Đang chạy & Cảnh báo 1/3 thời gian (Vàng)</b><br />
      <sub>Khi ấn <code>▶ Bắt đầu</code>, nút bắt đầu và phần chọn thời gian mờ đi; chỉ còn <code>⏸ Tạm dừng</code> và <code>↺ Đặt lại</code> hoạt động.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="assets/paused.png" alt="Trạng thái Tạm dừng, nút Hủy dừng và cảnh báo đỏ" width="290" /><br />
      <b>3. Tạm dừng (Hủy dừng) & Cảnh báo sắp hết giờ (Đỏ)</b><br />
      <sub>Hiện trạng thái <code>⏸ Tạm dừng (Paused)</code>, nút giữa tự đổi thành <code>▶ Hủy dừng</code>; đồng hồ chuyển đỏ dịu khi còn ≤ 5 phút cuối.</sub>
    </td>
    <td align="center" width="50%">
      <img src="assets/break.png" alt="Chế độ Nghỉ ngắn Pomodoro và Đếm số phiên" width="290" /><br />
      <b>4. Chế độ Nghỉ ngắn (5p), Đếm phiên & Ghim cửa sổ</b><br />
      <sub>Chuyển nhanh sang <code>☕ Nghỉ ngắn (5p)</code>, hiển thị số phiên đã hoàn thành và hỗ trợ ghim cửa sổ luôn nổi trên cùng.</sub>
    </td>
  </tr>
</table>

---

## 🎯 Tổng quan

**Timeora** được xây dựng hoàn toàn bằng thư viện chuẩn của Python (`tkinter`, `ctypes`, `winsound`, `subprocess`, `webbrowser`) và tách gọn thành **3 module độc lập** (Giao diện – Logic đồng hồ – Âm thanh):
- **Dễ dùng cho mọi người:** Đóng gói sẵn file độc lập `release/Timeora.exe` (~12.5 MB) cho Windows — nhấp đúp là chạy ngay, không cần cài Python.
- **Tương thích đa nền tảng:** Hỗ trợ HiDPI sắc nét trên Windows; tự động tối ưu font chữ, nút bấm và âm thanh (`afplay`) trên macOS.

---

## ✨ Tính năng

- **Giao diện có icon & điều khiển thông minh theo trạng thái:**
  - Khi **Sẵn sàng (`● Sẵn sàng`)**: Cho phép chọn chế độ/thời gian và ấn `▶ Bắt đầu`; 2 nút `⏸ Tạm dừng` và `↺ Đặt lại` tự động mờ.
  - Khi **Đang chạy (`▶ Đang chạy`)**: Nút `▶ Bắt đầu` và toàn bộ phần chọn thời gian tự động mờ để tránh bấm nhầm; chỉ bật `⏸ Tạm dừng` và `↺ Đặt lại`.
  - Khi **Tạm dừng (`⏸ Tạm dừng (Paused)`)**: Nút giữa tự đổi thành `▶ Hủy dừng` để tiếp tục chạy ngay lập tức; các nút không liên quan vẫn giữ trạng thái mờ cho đến khi bấm `↺ Đặt lại`.
- **Chế độ Tập trung / Nghỉ ngắn (Pomodoro):** Chuyển nhanh giữa `🎯 Tập trung` và `☕ Nghỉ ngắn (5p)` (chỉ cộng số phiên hoàn thành khi kết thúc phiên tập trung).
- **4 mốc chọn nhanh & Tùy chỉnh cả phút và giây:** Chọn nhanh `⏱ 15p`, `25p`, `45p`, `60p` hoặc tự nhập linh hoạt theo **phút (`p`) và giây (`s`)** trong khoảng `1 giây – 180 phút`.
- **Đổi màu đồng hồ theo thời gian còn lại:**
  - ⚪ **Trắng:** Khi thời gian còn nhiều (`> 1/3` tổng thời gian).
  - 🟡 **Vàng:** Khi còn `≤ 1/3` tổng thời gian.
  - 🔴 **Đỏ dịu:** Khi còn `≤ 5 phút cuối` (hoặc `≤ 20%` với phiên ngắn dưới 25 phút).
- **Phím tắt bàn phím:** `Space` (Bắt đầu / Tạm dừng / Hủy dừng) và `R` (Đặt lại).
- **Đếm số phiên hoàn thành:** Tự động cộng dồn số phiên và tổng thời gian tập trung (hiển thị chính xác đến phút/giây).
- **Âm thanh thông báo & Ghim cửa sổ:** Có tùy chọn `🔊 Âm thanh` (hỗ trợ Windows `winsound`, macOS `afplay`, Linux `bell`) và `📌 Ghim cửa sổ` (Always on Top).

---

## 📂 Cấu trúc dự án

```text
Timeora/
│
├── main.py                # Giao diện Tkinter, icon, khóa/mờ nút theo trạng thái & HiDPI
├── timer.py               # Logic đồng hồ: Focus/Break, đổi màu, Start/Pause/Hủy dừng/Reset & đếm phiên
├── sound.py               # Phát âm thanh thông báo đa nền tảng (Windows / macOS / Linux)
├── assets/                # Ảnh chụp minh họa và video demo
│   ├── Timeora_Demo.mp4   # Video demo & hướng dẫn sử dụng (1 phút 30 giây, kèm thuyết minh & SFX)
│   ├── preview.png        # Tổng quan (Sẵn sàng)
│   ├── running.png        # Đang chạy & cảnh báo vàng
│   ├── paused.png         # Tạm dừng (Hủy dừng) & cảnh báo đỏ
│   └── break.png          # Chế độ nghỉ ngắn & đếm phiên
├── release/
│   └── Timeora.exe        # Bản chạy trực tiếp cho Windows (không cần cài Python)
├── .gitignore             # Bỏ qua file tạm/build khi đẩy lên GitHub
└── README.md              # Tài liệu giới thiệu & hướng dẫn sử dụng
```

---

## 🗺️ Bản đồ chức năng trong mã nguồn

| Chức năng | File | Vị trí (Hàm / Biến) |
| :--- | :--- | :--- |
| Giao diện chính, icon, HiDPI, Slogan & Credit | `main.py` | `TimeoraApp.build_ui()`, `make_button()` |
| Khóa/mờ nút không liên quan & đổi `Tạm dừng` ↔ `Hủy dừng` | `main.py` | `set_btn_state()`, `update_display()` |
| Chuyển chế độ Tập trung / Nghỉ ngắn (Pomodoro) | `timer.py` | `FocusTimer.set_mode()` |
| 4 mốc thời gian chọn nhanh (`15`, `25`, `45`, `60` phút) | `timer.py` | `PRESETS`, `FocusTimer.set_minutes()` |
| Tùy chỉnh thời gian nhập tay theo phút & giây (`1 giây – 180 phút`) | `main.py`, `timer.py` | `min_entry`, `sec_entry`, `apply_custom()`, `MAX_SECONDS` |
| Đổi màu đồng hồ (Trắng → Vàng → Đỏ dịu) | `timer.py`, `main.py` | `FocusTimer.get_time_color()`, `update_display()` |
| Trạng thái Sẵn sàng / Đang chạy / Paused | `timer.py`, `main.py` | `self.state`, `STATUS_STYLES`, `self.status_label` |
| Điều khiển Start / Pause / Hủy dừng / Reset | `timer.py` | `start()`, `pause()`, `toggle_pause()`, `reset()` |
| Phím tắt bàn phím (`Space`, `R`) | `main.py` | `TimeoraApp.on_key()` |
| Đếm số phiên & tổng thời gian tập trung (chỉ tính phiên Tập trung) | `timer.py` | `sessions`, `total_seconds`, `format_duration()`, `_countdown()` |
| Ghim cửa sổ luôn nổi trên cùng (Always on Top) | `main.py` | `self.topmost`, `attributes("-topmost", ...)` |
| Âm thanh thông báo đa nền tảng & bật/tắt tiếng | `sound.py`, `main.py` | `play_done_sound()`, `self.sound_enabled` |

---

## ⚡ Cách tải & chạy nhanh

### 🪟 Cách 1: Dành cho người dùng Windows (Không cần cài Python)

1. Mở thư mục `release/` trên GitHub và tải file **[Timeora.exe](release/Timeora.exe)** về máy (nhấn nút **Download raw file**).
2. **Nhấp đúp vào `Timeora.exe`** để sử dụng ngay — không cần cài đặt gì thêm.

> *(Nếu Windows SmartScreen hiện cảnh báo lần đầu do app tự đóng gói chưa ký chứng chỉ số, nhấn **More info → Run anyway**.)*

### 🍎 Cách 2: Dành cho người dùng macOS / Linux (hoặc chạy từ mã nguồn)

macOS không chạy trực tiếp file `.exe` của Windows, bạn chạy trực tiếp từ mã nguồn Python (không cần `pip install` bất kỳ thư viện nào):

```bash
# 1. Clone dự án về máy
git clone https://github.com/dnbbbbbb/Timeora.git
cd Timeora

# 2. Chạy ứng dụng
python3 main.py
```

> **Lưu ý cho macOS:** Nếu máy báo thiếu `tkinter`, cài bản Python chính thức từ [python.org/downloads/macos](https://www.python.org/downloads/macos/) hoặc chạy `brew install python-tk`.

---

## 📦 Đóng gói lại ứng dụng

Nếu bạn chỉnh sửa mã nguồn và muốn đóng gói lại file thực thi độc lập:

- **Trên Windows (tạo `release/Timeora.exe`):**
  ```bash
  pip install pyinstaller
  pyinstaller --onefile --windowed --clean --name Timeora --distpath release main.py
  ```
- **Trên macOS (tạo `release/Timeora.app`):**
  ```bash
  pip3 install pyinstaller
  pyinstaller --windowed --clean --name Timeora --distpath release main.py
  ```

---

## 🛠️ Khắc phục lỗi thường gặp

### Lỗi: `Python was not found; run without arguments to install from the Microsoft Store...`

Trên Windows 10/11, hệ thống bật sẵn lối tắt mặc định trỏ lệnh `python` sang Microsoft Store.

- **Cách nhanh nhất:** Chạy trực tiếp bản **[release/Timeora.exe](release/Timeora.exe)** (không cần Python).
- **Nếu muốn chạy từ mã nguồn `.py`:**
  1. Mở **Settings → Apps → Advanced app settings → App execution aliases**.
  2. **Tắt** hai mục `App Installer (python.exe)` và `App Installer (python3.exe)`.
  3. Cài Python từ [python.org/downloads](https://www.python.org/downloads/) và nhớ tích ô **"Add python.exe to PATH"**.

---

## 🚀 Hướng dẫn sử dụng

1. **Chọn chế độ & thời gian:** Chọn `🎯 Tập trung` (mốc nhanh `15p`, `25p`, `45p`, `60p` hoặc tự nhập phút `p` / giây `s` từ `1 giây` đến `180 phút` rồi nhấn `Enter` hoặc `✓ Đặt`) hoặc chuyển sang `☕ Nghỉ ngắn (5p)`.
2. **Điều khiển đồng hồ:** Nhấn `▶ Bắt đầu` để chạy; nhấn `⏸ Tạm dừng` để tạm nghỉ và `▶ Hủy dừng` để tiếp tục; nhấn `↺ Đặt lại` để hủy phiên và chọn thời gian mới (hoặc dùng phím tắt `Space` và `R`).
3. **Quan sát trạng thái & màu sắc:** Dòng trạng thái dưới đồng hồ cho biết đang **Đang chạy** hay **Tạm dừng (Paused)**; chữ số đồng hồ tự đổi sang **vàng** khi còn 1/3 thời gian và **đỏ dịu** khi sắp hết giờ.
4. **Tùy chọn nhanh:** Tích/bỏ tích `🔊 Âm thanh` để bật/tắt chuông báo, hoặc tích `📌 Ghim cửa sổ` để đồng hồ luôn hiện trên các ứng dụng khác.

---

## 👤 Tác giả & Liên hệ

Nếu phát hiện lỗi hoặc có góp ý cải thiện dự án, vui lòng liên hệ qua GitHub:

- **Tác giả / Credit:** [@dnbbbbbb](https://github.com/dnbbbbbb)
- **Giấy phép:** MIT License

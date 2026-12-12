# Tài liệu Chi tiết Chức năng & Mã nguồn — Timeora (Windows)

Tài liệu này mô tả đầy đủ kiến trúc, luồng hoạt động, logic xử lý của từng tính năng và giải thích chi tiết **từng dòng mã nguồn** trong cả 3 tệp của dự án Timeora:

- `sound.py` (6 dòng) — Phát âm thanh thông báo bằng `winsound` của Windows.
- `timer.py` (95 dòng) — Bộ máy đếm ngược, quản lý trạng thái, đổi màu cảnh báo và thống kê phiên.
- `main.py` (231 dòng) — Giao diện Tkinter, bắt phím tắt, nhập liệu phút/giây, đồng bộ trạng thái nút và tích hợp HiDPI Windows.

---

## Mục lục

1. [Kiến trúc tổng thể & Luồng dữ liệu](#1-kiến-trúc-tổng-thể--luồng-dữ-liệu)
2. [Máy trạng thái (State Machine)](#2-máy-trạng-thái-state-machine)
3. [Phân tích chi tiết từng chức năng](#3-phân-tích-chi-tiết-từng-chức-năng)
4. [Giải thích từng dòng mã nguồn — `sound.py`](#4-giải-thích-từng-dòng-mã-nguồn--soundpy)
5. [Giải thích từng dòng mã nguồn — `timer.py`](#5-giải-thích-từng-dòng-mã-nguồn--timerpy)
6. [Giải thích từng dòng mã nguồn — `main.py`](#6-giải-thích-từng-dòng-mã-nguồn--mainpy)
7. [Hành trình thực thi mẫu (Execution Trace)](#7-hành-trình-thực-thi-mẫu-execution-trace)

---

## 1. Kiến trúc tổng thể & Luồng dữ liệu

Timeora áp dụng mô hình **tách biệt Giao diện (View/Controller) và Logic nghiệp vụ (Model/Engine)** thông qua 2 hàm callback (`on_update`, `on_finish`):

```mermaid
flowchart LR
    User["Người dùng (Chuột / Phím tắt)"] --> Main["main.py (TimeoraApp)"]
    Main -- "Gọi lệnh: start / pause / reset / set_mode" --> Timer["timer.py (FocusTimer)"]
    Timer -- "Lập lịch 1000ms: root.after()" --> Loop["Tkinter Event Loop"]
    Loop -- "Gọi lại _countdown()" --> Timer
    Timer -- "Callback on_update()" --> Main
    Timer -- "Callback on_finish()" --> Main
    Main -- "play_done_sound(enabled)" --> Sound["sound.py (winsound.Beep)"]
```

### Nguyên tắc thiết kế chính
- **Không đóng băng giao diện (Non-blocking):** Tuyệt đối không dùng `time.sleep(1)` vì sẽ làm treo cửa sổ Tkinter. Thay vào đó, `FocusTimer` dùng `root.after(1000, self._countdown)` để chạy đếm ngược ngay trên vòng lặp sự kiện (event loop) của Tkinter.
- **Một nguồn chân lý duy nhất (Single Source of Truth):** Mọi thay đổi ở `FocusTimer` đều đi qua `self.state` (`"ready"`, `"running"`, `"paused"`) và gọi `self.on_update()`. Nhờ đó, `TimeoraApp.update_display()` luôn đồng bộ đồng hồ, màu sắc, dòng trạng thái và tình trạng bật/mờ của toàn bộ nút chỉ ở một nơi duy nhất.
- **Tối ưu thuần Windows:** Sử dụng trực tiếp `ctypes.windll.shcore` (bật HiDPI), font gốc `Segoe UI` / `Consolas` và `winsound.Beep` mà không cần bất kỳ thư viện ngoài nào.

---

## 2. Máy trạng thái (State Machine)

Mọi hành vi của đồng hồ và giao diện đều phụ thuộc vào 3 trạng thái của `self.timer.state`:

```mermaid
stateDiagram-v2
    [*] --> ready
    ready --> running : start() / Space
    running --> paused : pause() / toggle_pause() / Space
    paused --> running : start() / toggle_pause() / Space
    running --> ready : reset() / R / Hết giờ (00:00)
    paused --> ready : reset() / R
    ready --> ready : set_mode() / set_minutes() / apply_custom()
```

### Ma trận trạng thái giao diện (Widget Matrix)

| Thành phần giao diện | `state == "ready"` | `state == "running"` | `state == "paused"` |
| :--- | :--- | :--- | :--- |
| Dòng trạng thái (`status_label`) | `● Sẵn sàng` (`#94A3B8`) | `▶ Đang chạy` (`#22C55E`) | `⏸ Tạm dừng (Paused)` (`#F59E0B`) |
| `btn_focus` / `btn_break` | Bật (nút đang chọn nổi màu) | Mờ / Khóa (`disabled`) | Mờ / Khóa (`disabled`) |
| 4 nút mốc nhanh (`15p`..`60p`) | Bật (`normal`) | Mờ / Khóa (`disabled`) | Mờ / Khóa (`disabled`) |
| `min_entry`, `sec_entry`, `btn_apply` | Bật (`normal`) | Mờ / Khóa (`disabled`) | Mờ / Khóa (`disabled`) |
| `btn_start` (`▶ Bắt đầu`) | Bật (xanh lá `#22C55E`) | Mờ / Khóa (`disabled`) | Mờ / Khóa (`disabled`) |
| `btn_pause` | Mờ (`⏸ Tạm dừng`) | Bật (cam `#F59E0B`, `⏸ Tạm dừng`) | Bật (xanh dương `#38BDF8`, **`▶ Hủy dừng`**) |
| `btn_reset` (`↺ Đặt lại`) | Mờ / Khóa (`disabled`) | Bật (đỏ `#EF4444`) | Bật (đỏ `#EF4444`) |
| Phím tắt `Space` | Gọi `start()` | Gọi `toggle_pause()` → tạm dừng | Gọi `toggle_pause()` → chạy tiếp |
| Phím tắt `R` | Bỏ qua | Gọi `reset()` | Gọi `reset()` |

---

## 3. Phân tích chi tiết từng chức năng

### 3.1. Chế độ Tập trung / Nghỉ ngắn (Pomodoro)
- `mode = "focus"`: Mặc định 25 phút (`1500` giây). Khi đếm về `00:00`, tăng `sessions += 1` và cộng `duration_seconds` vào `total_seconds`.
- `mode = "break"`: Mặc định 5 phút (`BREAK_MINUTES * 60 = 300` giây). Khi kết thúc chỉ báo chuông và hiện hộp thoại `"Hết giờ nghỉ!"`, **không cộng** vào thống kê số phiên tập trung.

### 3.2. Chọn thời gian nhanh & Tùy chỉnh phút/giây
- **4 mốc nhanh (`PRESETS = [15, 25, 45, 60]`):** Bấm nút gọi `timer.set_minutes(m)` → tự chuyển về chế độ `"focus"` và đặt `duration_seconds = m * 60`.
- **Tùy chỉnh phút & giây (`min_entry`, `sec_entry`):**
  - Cho phép nhập riêng phút (để trống giây), riêng giây (để trống phút), hoặc nhập cả hai (ví dụ `1` phút `30` giây → `01:30`).
  - Ràng buộc kiểm tra trong `apply_custom()`:
    1. Chỉ hoạt động khi `state == "ready"`.
    2. Không được bỏ trống cả hai ô.
    3. Ô nào có dữ liệu phải toàn chữ số nguyên không âm (`isdigit()`).
    4. Tổng số giây `total = mins * 60 + secs` phải thỏa `1 <= total <= 10800` (từ 1 giây đến 180 phút).
  - Sau khi đặt thành công, xóa nội dung cả 2 ô và gọi `self.root.focus()` để rút con trỏ ra khỏi `Entry`, giúp phím tắt `Space` dùng được ngay lập tức.

### 3.3. Quy tắc đổi màu đồng hồ theo thời gian còn lại
Hàm `FocusTimer.get_time_color()` tính ngưỡng dựa trên tổng thời lượng `total = self.duration_seconds`:

| Điều kiện | Màu hiển thị | Mã màu Hex | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| `seconds_left <= min(300, total * 0.2)` | Đỏ dịu | `#F87171` | Sắp hết giờ (≤ 5 phút cuối hoặc ≤ 20% nếu phiên ngắn) |
| `seconds_left <= total / 3` | Vàng sáng | `#FACC15` | Còn từ 1/3 thời gian trở xuống |
| Còn lại (`> total / 3`) | Trắng | `#F8FAFC` | Thời gian còn nhiều |

**Ví dụ cụ thể với từng thời lượng:**

| Thời lượng phiên | Bắt đầu chuyển Vàng | Bắt đầu chuyển Đỏ dịu |
| :--- | :--- | :--- |
| **60 phút** (`3600s`) | `20:00` (`1200s`) | `05:00` (`300s`, do `min(300, 720) = 300`) |
| **25 phút** (`1500s`) | `08:20` (`500s`) | `05:00` (`300s`, do `min(300, 300) = 300`) |
| **15 phút** (`900s`) | `05:00` (`300s`) | `03:00` (`180s`, do `min(300, 180) = 180`) |
| **1 phút 30 giây** (`90s`) | `00:30` (`30s`) | `00:18` (`18s`, do `min(300, 18) = 18`) |

---

## 4. Giải thích từng dòng mã nguồn — `sound.py`

```python
import winsound


def play_done_sound(enabled: bool = True):
    if enabled:
        winsound.Beep(1000, 500)
```

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **1** | `import winsound` | Import module phát âm thanh có sẵn trong thư viện chuẩn Python trên Windows. |
| **4** | `def play_done_sound(enabled: bool = True):` | Định nghĩa hàm phát chuông kết thúc phiên, nhận tham số boolean `enabled` (mặc định `True`). |
| **5** | `if enabled:` | Kiểm tra người dùng có đang bật tùy chọn `🔊 Âm thanh` hay không; nếu tắt thì thoát hàm ngay. |
| **6** | `winsound.Beep(1000, 500)` | Phát tiếng bíp qua loa hệ thống Windows với tần số `1000 Hz` trong thời lượng `500 ms` (0.5 giây). |

---

## 5. Giải thích từng dòng mã nguồn — `timer.py`

### 5.1. Hằng số & Hàm định dạng thời lượng (Dòng 1–12)

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **1** | `PRESETS = [15, 25, 45, 60]` | Danh sách 4 mốc thời gian tập trung chọn nhanh (đơn vị: phút). |
| **2** | `BREAK_MINUTES = 5` | Thời lượng mặc định cho chế độ Nghỉ ngắn (5 phút). |
| **3** | `MAX_SECONDS = 180 * 60` | Giới hạn thời gian tối đa cho phép nhập tùy chỉnh (`10800` giây = 180 phút). |
| **6** | `def format_duration(total_seconds: int) -> str:` | Hàm chuyển tổng số giây thành chuỗi tiếng Việt tự nhiên để hiển thị ở bộ đếm phiên và hộp thoại hoàn thành. |
| **7–8** | `if total_seconds <= 0: return "0 phút"` | Xử lý trường hợp ban đầu chưa hoàn thành phiên nào (`0` giây → `"0 phút"`). |
| **9** | `mins, secs = divmod(total_seconds, 60)` | Chia lấy nguyên (`mins` = số phút) và chia lấy dư (`secs` = số giây lẻ) trong một phép toán duy nhất. |
| **10–11** | `if mins and secs: return f"{mins} phút {secs} giây"` | Nếu có cả phút lẫn giây (ví dụ `90s`), trả về `"1 phút 30 giây"`. |
| **12** | `return f"{mins} phút" if mins else f"{secs} giây"` | Nếu tròn phút trả về `"25 phút"`, nếu dưới 1 phút chỉ trả về `"45 giây"`. |

### 5.2. Khởi tạo `FocusTimer` & Hủy lịch đếm (Dòng 15–32)

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **15–16** | `class FocusTimer:` / `def __init__(self, root, on_update, on_finish):` | Lớp quản lý toàn bộ logic đồng hồ. Nhận đối tượng cửa sổ `root` (để gọi `after`/`after_cancel`) và 2 callback báo ngược ra giao diện. |
| **17–19** | `self.root = root` / `self.on_update = ...` / `self.on_finish = ...` | Lưu tham chiếu đến cửa sổ chính và 2 hàm callback (`TimeoraApp.update_display` và `TimeoraApp.on_session_done`). |
| **21** | `self.mode = "focus"` | Chế độ mặc định lúc mở app là Tập trung (`"focus"`). |
| **22** | `self.state = "ready"` | Trạng thái khởi đầu là Sẵn sàng (`"ready"`). |
| **23** | `self.duration_seconds = 25 * 60` | Thời lượng đã cấu hình của phiên hiện tại (mặc định 25 phút = 1500 giây). |
| **24** | `self.seconds_left = self.duration_seconds` | Số giây còn lại đang đếm ngược (lúc mới mở bằng đúng `duration_seconds`). |
| **25** | `self.timer_id = None` | Lưu mã định danh tác vụ trả về bởi `root.after(...)` để có thể hủy lịch chính xác khi tạm dừng hoặc đặt lại. |
| **26** | `self.sessions = 0` | Số phiên tập trung đã hoàn thành từ lúc mở ứng dụng. |
| **27** | `self.total_seconds = 0` | Tổng số giây tập trung tích lũy qua các phiên đã hoàn thành. |
| **29–32** | `def _cancel_timer(self): ...` | Hàm nội bộ kiểm tra nếu đang có lịch `after` tồn tại (`self.timer_id`) thì gọi `root.after_cancel(...)` rồi gán lại `None`, tránh lỗi chạy song song 2 bộ đếm. |

### 5.3. Thiết lập chế độ & Điều khiển đếm ngược (Dòng 34–83)

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **34–38** | `def set_mode(self, mode: str, duration_seconds=None):` | Đổi giữa `"focus"` và `"break"`. Nếu không truyền `duration_seconds`, tự chọn 5 phút cho `"break"` hoặc 25 phút cho `"focus"`, sau đó gọi `self.reset()` để cập nhật lại `seconds_left` và giao diện. |
| **40–41** | `def set_minutes(self, minutes: int):` | Hàm rút gọn cho 4 nút preset (`15p`, `25p`, `45p`, `60p`): gọi `set_mode("focus", minutes * 60)`. |
| **43–48** | `def start(self):` | Bắt đầu hoặc tiếp tục chạy. Dòng 44–45 chặn việc gọi trùng nếu đang `"running"`. Dòng 46–47 đổi trạng thái sang `"running"` và vẽ lại giao diện ngay. Dòng 48 hẹn gọi `_countdown` sau `1000 ms`. |
| **50–55** | `def pause(self):` | Tạm dừng khi đang `"running"`. Hủy tác vụ hẹn giờ qua `_cancel_timer()`, đổi `state` sang `"paused"` và cập nhật giao diện (nút giữa đổi thành `▶ Hủy dừng`). |
| **57–61** | `def toggle_pause(self):` | Nút bấm đa năng: nếu đang `"running"` thì tạm dừng, nếu đang `"paused"` thì gọi `start()` để chạy tiếp từ đúng `seconds_left` đang dừng. |
| **63–67** | `def reset(self):` | Hủy lịch đếm, đưa `state` về `"ready"`, khôi phục `seconds_left = self.duration_seconds` và mở khóa lại toàn bộ nút trên giao diện. |
| **69–73** | `def _countdown(self):` | Chu kỳ đếm ngược mỗi giây: kiểm tra an toàn `state == "running"`, giảm `seconds_left` đi 1 giây và cập nhật đồng hồ trên màn hình. |
| **75–77** | `if self.seconds_left > 0: ... return` | Nếu vẫn còn thời gian, tiếp tục hẹn `root.after(1000, self._countdown)` cho giây kế tiếp và kết thúc hàm. |
| **79–83** | `self.timer_id = None` ... `self.on_finish()` | Chạy khi đồng hồ chạm `00:00`: xóa `timer_id`; nếu là phiên `"focus"` thì cộng `sessions += 1` và `total_seconds += duration_seconds`; cuối cùng gọi callback `on_finish()` để phát chuông và hiện thông báo. |

### 5.4. Định dạng hiển thị & Tính màu cảnh báo (Dòng 85–95)

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **85–87** | `def format_time(self) -> str:` | Tách `seconds_left` thành `(mins, secs)` bằng `divmod` và định dạng luôn đủ 2 chữ số `MM:SS` (ví dụ `04:09`). |
| **89–95** | `def get_time_color(self) -> str:` | Xét từ điều kiện khẩn cấp nhất trước: nếu còn `<= min(300, total * 0.2)` trả về đỏ dịu `#F87171`; nếu còn `<= total / 3` trả về vàng `#FACC15`; ngược lại trả về trắng `#F8FAFC`. |

---

## 6. Giải thích từng dòng mã nguồn — `main.py`

### 6.1. Import, HiDPI & Bảng hằng số giao diện (Dòng 1–26)

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **1–3** | `import sys` / `sys.dont_write_bytecode = True` | Ngăn Python sinh thư mục `__pycache__` khi import `timer` và `sound`, giữ thư mục dự án sạch. |
| **5–8** | `import ctypes`, `tkinter as tk`, `webbrowser`, `messagebox` | Các thư viện chuẩn Windows/Python: `ctypes` bật HiDPI, `tkinter` dựng giao diện, `webbrowser` mở link GitHub, `messagebox` hiện hộp thoại cảnh báo/hoàn thành. |
| **10–11** | `import sound` / `from timer import ...` | Nạp 2 module nội bộ vừa tách biệt. |
| **13–16** | `ctypes.windll.shcore.SetProcessDpiAwareness(1)` | Gọi API của Windows để báo rằng ứng dụng hỗ trợ DPI hệ thống, giúp chữ và nút sắc nét trên màn hình scale 125%/150% thay vì bị mờ. Bọc `try/except` để an toàn trên bản Windows cũ. |
| **18** | `FONT, MONO = "Segoe UI", "Consolas"` | Font giao diện chuẩn Windows (`Segoe UI`) và font đơn cách (`Consolas`) giúp các chữ số đồng hồ không bị rung lắc ngang khi nhảy giây. |
| **19–20** | `BG, FG, ACCENT, BTN` / `DISABLED_BG, DISABLED_FG` | Bảng màu Dark Mode thống nhất toàn ứng dụng: nền `#1E1E2E`, chữ trắng `#F8FAFC`, nhấn xanh dương `#38BDF8`, nút `#334155`, và cặp màu xám mờ cho nút bị khóa. |
| **22–26** | `STATUS_STYLES = { ... }` | Từ điển ánh xạ trạng thái (`ready`, `running`, `paused`) sang cặp `(chuỗi hiển thị, mã màu chữ)` dùng trực tiếp trong `update_display()`. |

### 6.2. Khởi tạo cửa sổ & Các hàm dựng widget rút gọn (Dòng 29–67)

| Dòng | Nội dung | Giải thích chi tiết |
| :---: | :--- | :--- |
| **29–34** | `class TimeoraApp:` / `def __init__(self, root: tk.Tk):` | Thiết lập tiêu đề `"Timeora"`, màu nền tối, lề trong (`padx=28, pady=18`) và khóa thay đổi kích thước cửa sổ (`resizable(False, False)`) để bố cục không bị vỡ. |
| **36–37** | `self.sound_enabled` / `self.topmost` | Hai biến `tk.BooleanVar` liên kết trực tiếp với 2 ô tích `🔊 Âm thanh` (mặc định bật) và `📌 Ghim cửa sổ` (mặc định tắt). |
| **38** | `self.preset_buttons = []` | Danh sách lưu 4 nút mốc nhanh để dễ dàng duyệt bật/tắt hàng loạt trong `update_display()`. |
| **39** | `self.timer = FocusTimer(root, self.update_display, self.on_session_done)` | Khởi tạo bộ đếm và gắn 2 callback giao diện. |
| **41–43** | `self.build_ui()` / `self.update_display()` / `self.root.bind("<Key>", self.on_key)` | Dựng toàn bộ giao diện, áp trạng thái ban đầu (`ready`) và đăng ký lắng nghe phím bấm trên toàn cửa sổ. |
| **45–46** | `def make_button(...)` | Hàm tạo nút phẳng (`relief="flat"`) gọn nhẹ, tránh lặp lại cấu hình nút trên toàn bộ `build_ui()`. |
| **48–54** | `def make_entry(self, parent, width):` | Tạo ô nhập số căn giữa (`justify="center"`), cấu hình sẵn màu nền/chữ khi bị khóa (`disabledbackground`/`disabledforeground`) và gắn sẵn sự kiện nhấn `<Return>` (`Enter`) gọi `apply_custom()`. |
| **56–60** | `def make_checkbox(self, parent, text, var, cmd=None):` | Tạo ô tích có màu nền tối đồng bộ (`selectcolor`, `activebackground`) tránh bị lóe nền trắng mặc định của Tkinter khi di chuột. |
| **62–67** | `def set_btn_state(self, btn, enabled, bg, fg):` | Bật (`normal`) hoặc khóa (`disabled`) một nút bấm đồng thời chuyển đổi cặp màu nổi / màu mờ tương ứng. |

### 6.3. Xây dựng bố cục giao diện `build_ui()` (Dòng 69–156)

| Dòng | Khu vực giao diện | Giải thích chi tiết |
| :---: | :--- | :--- |
| **70–71** | Tiêu đề & Slogan | Hiển thị chữ `TIMEORA` cỡ 20 in đậm màu xanh `#38BDF8` và dòng khẩu hiệu in nghiêng bên dưới. |
| **73–84** | Hàng chọn chế độ (`mode_row`) | Khung ngang chứa 2 nút `🎯 Tập trung` và `☕ Nghỉ ngắn (5p)`, gắn lệnh `timer.set_mode("focus" / "break")`. |
| **86–89** | Đồng hồ & Trạng thái | `timer_label` dùng font `Consolas` cỡ 52 in đậm hiển thị `MM:SS`; ngay dưới là `status_label` hiển thị trạng thái hiện tại. |
| **91–99** | 4 mốc thời gian nhanh (`preset_row`) | Vòng lặp tạo 4 nút từ `PRESETS`. Lưu ý kỹ thuật `lambda x=m:` dùng tham số mặc định `x=m` để bắt đúng giá trị `m` tại từng vòng lặp (tránh lỗi closure của Python khiến cả 4 nút đều nhận `60`). |
| **101–116** | Nhập tùy chỉnh phút & giây (`custom_row`) | Tạo nhãn `Tùy chỉnh:`, ô nhập phút `self.min_entry` (rộng 4 ký tự) + nhãn `p`, ô nhập giây `self.sec_entry` (rộng 3 ký tự) + nhãn `s`, và nút `✓ Đặt` gọi `self.apply_custom`. |
| **118–134** | 3 nút điều khiển (`ctrl_row`) | Gồm `▶ Bắt đầu` (xanh lá → `timer.start`), `⏸ Tạm dừng` (cam → `timer.toggle_pause`) và `↺ Đặt lại` (đỏ → `timer.reset`). |
| **136–139** | Bộ đếm phiên (`session_label`) | Nhãn thống kê số phiên tập trung đã xong, ban đầu là `"Hoàn thành: 0 phiên (0 phút)"`. |
| **141–147** | Hàng tùy chọn (`opt_row`) | Checkbox `🔊 Âm thanh` và `📌 Ghim cửa sổ`. Khi tích ghim cửa sổ, gọi ngay `self.root.attributes("-topmost", self.topmost.get())` để ghim/bỏ ghim cửa sổ Windows luôn trên cùng. |
| **149** | Dòng gợi ý phím tắt | Hiển thị nhắc nhanh `"Phím tắt: Space (Chạy/Dừng) • R (Đặt lại)"`. |
| **151–156** | Credit tác giả | Nhãn gạch chân đổi con trỏ thành bàn tay (`cursor="hand2"`), bấm chuột trái (`<Button-1>`) mở trang GitHub bằng trình duyệt mặc định. |

### 6.4. Xử lý nhập liệu, phím tắt, đồng bộ UI & kết thúc phiên (Dòng 158–231)

| Dòng | Phương thức | Giải thích chi tiết |
| :---: | :--- | :--- |
| **158–160** | `apply_custom()` — kiểm tra trạng thái | Chặn áp dụng nếu đồng hồ không ở trạng thái `"ready"`. |
| **161–168** | `apply_custom()` — đọc & xác thực chuỗi | Lấy nội dung 2 ô `min_entry` và `sec_entry`, xóa khoảng trắng hai đầu (`strip()`). Báo `messagebox.showwarning` nếu cả 2 ô đều trống hoặc có ô chứa ký tự không phải số nguyên không âm. |
| **170–173** | `apply_custom()` — quy đổi tổng giây | Tính `total = phút * 60 + giây` (ô trống tính là `0`). Kiểm tra `1 <= total <= MAX_SECONDS` (`10800s`). Nếu vượt ngưỡng thì báo lỗi và giữ nguyên thời gian cũ. |
| **175–178** | `apply_custom()` — áp dụng & dọn ô | Đặt thời gian mới vào `timer.set_mode("focus", total)`, xóa sạch 2 ô nhập và gọi `self.root.focus()` để trả quyền bắt phím tắt về cửa sổ chính. |
| **180–182** | `on_key()` — chống xung đột nhập liệu | Nếu người dùng đang đặt con trỏ gõ chữ bên trong một `tk.Entry` (`isinstance(event.widget, tk.Entry)`), thoát hàm ngay để phím `Space` hoặc `R` không kích hoạt nhầm đồng hồ. |
| **183–186** | `on_key()` — xử lý `Space` và `R` | Nhấn `Space`: nếu đang `"ready"` thì bắt đầu chạy, ngược lại gọi `toggle_pause()` (tạm dừng hoặc hủy dừng). Nhấn `R` (không phân biệt hoa/thường qua `.lower()`): đặt lại đồng hồ nếu đang chạy hoặc tạm dừng. |
| **188–195** | `update_display()` — đồng hồ & trạng thái | Lấy `state`, `is_ready`, `is_focus`; cập nhật chữ số `MM:SS` cùng màu cảnh báo, đồng thời tra cứu `STATUS_STYLES[state]` để cập nhật dòng trạng thái. |
| **197–205** | `update_display()` — khóa/mở vùng chọn giờ | Khi `is_ready` là `False` (đang chạy/tạm dừng), tự động làm mờ nút `Tập trung`, `Nghỉ ngắn`, 4 nút preset, 2 ô nhập `min_entry`/`sec_entry` và nút `✓ Đặt`. |
| **207–214** | `update_display()` — 3 nút điều khiển | Nút `Bắt đầu` chỉ sáng khi `is_ready`. Nếu `state == "paused"`, nút giữa đổi nhãn thành `"▶ Hủy dừng"` và chuyển sang màu xanh dương `ACCENT`; ngược lại giữ `"⏸ Tạm dừng"` màu cam (sáng khi đang chạy, mờ khi sẵn sàng). Nút `Đặt lại` chỉ bật khi khác `"ready"`. |
| **216–225** | `on_session_done()` | Chạy khi đồng hồ đếm về `00:00`: gọi `sound.play_done_sound(self.sound_enabled.get())`. Nếu là phiên `"focus"`, định dạng tổng thời gian tích lũy và thời lượng vừa xong bằng `format_duration()`, cập nhật `session_label`, rồi hiện hộp thoại chúc mừng; nếu là `"break"` thì hiện thông báo hết giờ nghỉ. Sau khi người dùng bấm OK, gọi `self.timer.reset()` đưa đồng hồ về sẵn sàng. |
| **228–231** | `if __name__ == "__main__":` | Điểm vào chương trình: chỉ khởi chạy cửa sổ `tk.Tk()`, tạo `TimeoraApp(root)` và vào vòng lặp `root.mainloop()` khi chạy trực tiếp file `main.py` (không chạy khi được `import` để kiểm thử). |

---

## 7. Hành trình thực thi mẫu (Execution Trace)

Ví dụ toàn bộ chuỗi lời gọi hàm khi người dùng đặt phiên **1 phút 30 giây**, chạy, tạm dừng rồi hoàn thành:

1. **Khởi động (`python main.py` hoặc `Timeora.exe`):**
   - `main.py` bật HiDPI Windows → tạo `root = tk.Tk()` → khởi tạo `TimeoraApp(root)` → tạo `FocusTimer` (`mode="focus"`, `state="ready"`, `duration_seconds=1500`).
   - `build_ui()` dựng giao diện → `update_display()` hiển thị `25:00`, `● Sẵn sàng`, bật `▶ Bắt đầu`, làm mờ `⏸ Tạm dừng` và `↺ Đặt lại`.
2. **Nhập `1` vào ô `p`, `30` vào ô `s` rồi nhấn `Enter`:**
   - Sự kiện `<Return>` gọi `apply_custom()` → kiểm tra hợp lệ → tính `total = 1 * 60 + 30 = 90`.
   - Gọi `timer.set_mode("focus", 90)` → `reset()` → `update_display()` đổi đồng hồ thành `01:30`.
   - Xóa 2 ô nhập và gọi `self.root.focus()`.
3. **Nhấn phím `Space`:**
   - `on_key()` thấy `event.widget` không phải `tk.Entry` và `state == "ready"` → gọi `timer.start()`.
   - `state` đổi sang `"running"` → `update_display()` hiện `▶ Đang chạy`, khóa toàn bộ vùng chọn giờ & nút `▶ Bắt đầu`, bật `⏸ Tạm dừng` và `↺ Đặt lại`.
   - `root.after(1000, _countdown)` bắt đầu giảm `seconds_left` mỗi giây:
     - Từ `01:30` đến `00:31`: chữ số màu **Trắng** (`#F8FAFC`).
     - Tại `00:30` (`<= 90 / 3`): đổi sang **Vàng** (`#FACC15`).
     - Tại `00:18` (`<= min(300, 90 * 0.2)`): đổi sang **Đỏ dịu** (`#F87171`).
4. **Bấm `⏸ Tạm dừng` lúc `00:15`, sau đó bấm `▶ Hủy dừng`:**
   - Lần 1: `toggle_pause()` → `pause()` → `_cancel_timer()` hủy lịch đếm → `state = "paused"` → nút giữa đổi thành `▶ Hủy dừng` màu xanh dương.
   - Lần 2: `toggle_pause()` → `start()` → `state = "running"` → tiếp tục đếm từ `00:15`.
5. **Chạm `00:00`:**
   - `_countdown()` thấy `seconds_left == 0` → tăng `sessions = 1`, `total_seconds = 90` → gọi `on_session_done()`.
   - `sound.play_done_sound(True)` phát tiếng bíp `1000 Hz / 500 ms`.
   - `session_label` cập nhật thành `"Hoàn thành: 1 phiên (1 phút 30 giây)"` và hiện hộp thoại chúc mừng.
   - Khi người dùng bấm **OK**, `timer.reset()` đưa đồng hồ về `01:30` ở trạng thái `● Sẵn sàng`.

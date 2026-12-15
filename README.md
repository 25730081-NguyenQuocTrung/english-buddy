# English Buddy

Ứng dụng flashcard và quiz học tiếng Anh cho macOS và Windows.

> **Trạng thái:** đang ở giai đoạn khởi tạo (v0.1.0). Hiện app chỉ có một web server Flask
> với trang chủ trả về `Hello from english-buddy!`. Phần flashcard, quiz, cơ sở dữ liệu
> và cửa sổ desktop sẽ được làm tiếp.

## Công nghệ

| Thành phần | Thư viện | Trạng thái |
| --- | --- | --- |
| Web server, routing | [Flask](https://flask.palletsprojects.com/) | Đang dùng |
| Thư mục dữ liệu theo hệ điều hành | [platformdirs](https://github.com/tox-dev/platformdirs) | Có trong `config.py`, chưa nối vào app |
| Cơ sở dữ liệu (SQLite) | [Flask-SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/) | Đã cài, chưa dùng |
| Cửa sổ ứng dụng desktop | [pywebview](https://pywebview.flowrl.com/) | Đã cài, chưa dùng |
| Đóng gói file chạy | [PyInstaller](https://pyinstaller.org/) (dev) | Đã cài, chưa dùng |
| Test, lint | pytest, Ruff (dev) | Đã cấu hình |

## Yêu cầu

- Python 3.12 trở lên
- [uv](https://docs.astral.sh/uv/)

## Cài đặt

```bash
git clone <url-repo>
cd english-buddy
uv sync
```

`uv sync` tạo môi trường ảo `.venv/` và cài cả thư viện chính lẫn thư viện dev.

## Chạy ứng dụng

```bash
uv run english-buddy
```

Sau đó mở trình duyệt tại <http://127.0.0.1:5001>.

Các tùy chọn:

| Tùy chọn | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `--port PORT` | `5001` | Cổng chạy server |
| `--debug` | tắt | Bật chế độ debug của Flask: tự reload khi sửa code, hiện trang lỗi chi tiết |

Ví dụ, khi đang phát triển:

```bash
uv run english-buddy --debug
uv run english-buddy --debug --port 8000
```

> **Vì sao mặc định là 5001 chứ không phải 5000?** Trên macOS, tính năng AirPlay Receiver
> (tiến trình ControlCenter) chiếm sẵn cổng 5000.

## Cấu trúc dự án

```
english-buddy/
├── pyproject.toml          # Thông tin dự án, thư viện, script, cấu hình pytest và Ruff
├── uv.lock                 # Khóa phiên bản thư viện (do uv quản lý)
├── .python-version         # Phiên bản Python của dự án (3.12)
└── src/english_buddy/
    ├── __init__.py         # create_app(): tạo app Flask và đăng ký blueprint
    ├── server.py           # main(): đọc tham số dòng lệnh rồi chạy server
    ├── routes.py           # Blueprint "main" chứa các route (hiện có "/")
    └── config.py           # Đường dẫn file cơ sở dữ liệu SQLite
```

Luồng khởi động: lệnh `english-buddy` (khai báo trong `[project.scripts]`) gọi
`english_buddy.server:main`. Hàm này gọi `create_app()` để tạo app rồi chạy server tại
`127.0.0.1`.

### Thêm route mới

Thêm hàm vào `src/english_buddy/routes.py`:

```python
@bp.route("/flashcards")
def flashcards():
    return "Danh sách flashcard"
```

### Nơi lưu dữ liệu

`config.py` xác định vị trí file cơ sở dữ liệu `english_study.db`:

- **macOS:** `~/Library/Application Support/EnglishStudy/english_study.db`
- **Windows:** `%LOCALAPPDATA%\EnglishStudy\english_study.db`

Để dùng file khác (ví dụ khi test), đặt biến môi trường `ENGLISH_STUDY_DB`:

```bash
ENGLISH_STUDY_DB=~/tmp/test.db uv run english-buddy
```

> Lưu ý: hiện `create_app()` chưa gọi tới `config.py`, nên biến này chưa có tác dụng.

## Phát triển

```bash
uv run pytest          # Chạy test (trong thư mục tests/, chưa có file test nào)
uv run ruff check .    # Kiểm tra lỗi code
uv run ruff format .   # Định dạng code
```

Ruff được cấu hình độ dài dòng tối đa 100 ký tự, nhắm tới Python 3.12. Các nhóm luật được bật:
`E`, `F`, `I` (sắp xếp import), `UP` (cú pháp Python mới), `B` (bugbear).

Khi viết test, dùng `create_app(test_config)` để ghi đè cấu hình:

```python
from english_buddy import create_app

def test_index():
    app = create_app({"TESTING": True})
    client = app.test_client()
    assert client.get("/").status_code == 200
```

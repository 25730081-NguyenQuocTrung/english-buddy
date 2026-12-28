# English Buddy

Ứng dụng flashcard và quiz học tiếng Anh cho macOS và Windows.

> **Trạng thái (v0.1.0):** đã có quản lý bộ thẻ, ôn flashcard theo lịch lặp lại ngắt quãng và
> quiz trắc nghiệm, lưu dữ liệu bằng SQLite hoặc MySQL. Cửa sổ desktop và file cài đặt sẽ làm tiếp.

## Công nghệ

| Thành phần | Thư viện | Trạng thái |
| --- | --- | --- |
| Web server, routing | [Flask](https://flask.palletsprojects.com/) | Đang dùng |
| Thư mục dữ liệu theo hệ điều hành | [platformdirs](https://github.com/tox-dev/platformdirs) | Đang dùng |
| Cơ sở dữ liệu (SQLite hoặc MySQL) | [Flask-SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/) | Đang dùng |
| Kết nối MySQL | [PyMySQL](https://pymysql.readthedocs.io/), cryptography | Đang dùng khi chạy với MySQL |
| Cửa sổ ứng dụng desktop | [pywebview](https://pywebview.flowrl.com/) | Đã cài, chưa dùng |
| Đóng gói file chạy | [PyInstaller](https://pyinstaller.org/) (dev) | Đã cài, chưa dùng |
| Test, lint | pytest, Ruff (dev) | Đã cấu hình |

## Yêu cầu

- Python 3.12 trở lên
- [uv](https://docs.astral.sh/uv/)
- MySQL 8.4 (chỉ khi muốn dùng MySQL thay cho SQLite)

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
├── .env.example            # Mẫu cấu hình MySQL, chép thành .env để dùng
├── src/english_buddy/
│   ├── __init__.py         # create_app(): tạo app Flask, database và đăng ký blueprint
│   ├── server.py           # main(): đọc tham số dòng lệnh rồi chạy server
│   ├── config.py           # Chọn database: DATABASE_URL hoặc file SQLite
│   ├── models.py           # Các bảng: Deck, Card, AppMeta
│   ├── seed.py             # Tạo bộ thẻ mẫu ở lần chạy đầu tiên
│   ├── copy_data.py        # Chép dữ liệu từ SQLite sang MySQL
│   ├── routes.py           # Trang chủ, ôn flashcard, quiz
│   ├── manage.py           # Thêm, sửa, xoá bộ thẻ và thẻ
│   ├── srs.py              # Thuật toán lặp lại ngắt quãng
│   ├── quiz.py             # Tạo câu hỏi trắc nghiệm
│   ├── data/               # Dữ liệu của bộ thẻ mẫu
│   ├── static/             # CSS
│   └── templates/          # Giao diện HTML
└── test/                   # Test, chạy được trên cả SQLite và MySQL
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

Mặc định, app dùng SQLite và lưu vào file `english_study.db`:

- **macOS:** `~/Library/Application Support/EnglishStudy/english_study.db`
- **Windows:** `%LOCALAPPDATA%\EnglishStudy\english_study.db`

Để dùng file khác (ví dụ khi test), đặt biến môi trường `ENGLISH_STUDY_DB`:

```bash
ENGLISH_STUDY_DB=~/tmp/test.db uv run english-buddy
```

### Dùng MySQL (tuỳ chọn)

**1. Tạo database và user.** Đăng nhập MySQL 8.4 bằng `mysql -u root -p` (bỏ `-p` nếu `root` chưa có
mật khẩu), rồi chạy các lệnh sau, thay `mat_khau_cua_ban` bằng mật khẩu của bạn:

```sql
CREATE DATABASE english_study CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci;
CREATE DATABASE english_study_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci;
CREATE USER 'english_study'@'localhost' IDENTIFIED BY 'mat_khau_cua_ban';
GRANT ALL PRIVILEGES ON english_study.* TO 'english_study'@'localhost';
GRANT ALL PRIVILEGES ON english_study_test.* TO 'english_study'@'localhost';
```

**2. Tạo file `.env`** rồi điền mật khẩu vào cả hai dòng. File này chứa mật khẩu nên không được commit.

```bash
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
```

**3. Chép dữ liệu cũ từ SQLite (nếu muốn giữ).** Phải làm trước khi mở app với MySQL lần đầu, vì
script chỉ chép vào database chưa có bộ thẻ nào. File SQLite không bị thay đổi.

```bash
uv run --env-file .env python -m english_buddy.copy_data
```

**4. Chạy app với MySQL:**

```bash
uv run --env-file .env english-buddy
```

Bỏ `--env-file .env` thì app quay về dùng SQLite. Hai database độc lập: thẻ thêm ở bên này không
xuất hiện ở bên kia.

## Phát triển

```bash
uv run pytest          # Chạy test trên SQLite trong RAM
uv run ruff check .    # Kiểm tra lỗi code
uv run ruff format .   # Định dạng code
```

Chạy test trên MySQL trước khi gộp code:

```bash
uv run --env-file .env pytest
```

> Test xoá mọi bảng trong database ở `TEST_DATABASE_URL`, nên tên database này phải kết thúc bằng
> `_test`. Mỗi lúc chỉ chạy một pytest với MySQL, vì hai lần chạy song song sẽ xoá bảng của nhau.

Ruff được cấu hình độ dài dòng tối đa 100 ký tự, nhắm tới Python 3.12. Các nhóm luật được bật:
`E`, `F`, `I` (sắp xếp import), `UP` (cú pháp Python mới), `B` (bugbear).

Khi viết test, dùng fixture `client` (hoặc `app`) trong `test/conftest.py`. Fixture này tạo sẵn bộ thẻ
"Test" có 5 thẻ, trên database đã chọn:

```python
def test_index(client):
    assert client.get("/").status_code == 200
```

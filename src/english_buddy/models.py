# =============================================================================
# models.py: các bảng trong database (Deck, Card)
# =============================================================================
#
# ---- 1. Phần chung (đầu file) ----------------------------------------------
# - Import: datetime và UTC từ datetime; SQLAlchemy từ flask_sqlalchemy.
# - Tạo `db = SQLAlchemy()`, CHƯA gắn app (gắn sau trong __init__.py, xem mục 4).
# - Viết hàm `utcnow()` trả về giờ UTC KHÔNG kèm múi giờ (SQLite không lưu múi giờ).
from datetime import UTC, datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)
#
# ---- 2. class Deck(db.Model): bộ thẻ ---------------------------------------
# Deck chỉ chứa tên và mô tả. Số thẻ và tiến độ KHÔNG lưu thành cột, mà tính khi cần.
#
#   id           Integer, khoá chính (database tự tăng, không tự gán)
#   name         String(120), bắt buộc, KHÔNG trùng (unique)
#   description  Text, mặc định ""
#   cards        relationship tới "Card" (viết tên dạng chuỗi vì Card khai báo sau):
#                back_populates="deck", cascade="all, delete-orphan", lazy="dynamic"
#                -> xoá bộ thì thẻ bị xoá theo; deck.cards là câu truy vấn,
#                   gọi tiếp được .filter()/.count()
#
#   due_count(now=None) -> int
#                đếm số thẻ có due <= now (now bỏ trống thì dùng utcnow())
#
# ---- 3. class Card(db.Model): một từ vựng ---------------------------------
#   Nhóm nhận diện:
#   id             Integer, khoá chính
#   deck_id        Integer, ForeignKey("deck.id"), bắt buộc, index=True
#
#   Nhóm nội dung (người dùng nhập):
#   word           String(200), bắt buộc
#                  (KHÔNG đặt unique: cùng một từ được phép nằm ở hai bộ khác nhau,
#                   phần 06 sẽ chặn trùng từ trong cùng một bộ bằng code)
#   meaning        String(500), bắt buộc
#   phonetic       String(200), mặc định ""
#   example        Text, mặc định ""
#
#   Nhóm trạng thái ôn tập SM-2 (thuật toán cập nhật; tất cả bắt buộc):
#   ease           Float, mặc định 2.5
#   interval_days  Integer, mặc định 0
#   repetitions    Integer, mặc định 0
#   due            DateTime, mặc định utcnow, index=True
#                  !! Viết default=utcnow (truyền hàm), KHÔNG viết utcnow()
#                     (có () thì mọi thẻ dùng chung một mốc giờ lúc app khởi động)
#
#   deck           relationship tới "Deck", back_populates="cards"
class Card(db.Model):
    __tablename__ = "card"

    # Identification
    id = db.Column(db.Integer, primary_key=True)

    deck_id = db.Column(
        db.Integer,
        db.ForeignKey("deck.id"),
        nullable=False,
        index=True,
    )

    # Vocabulary content
    word = db.Column(db.String(200), nullable=False)
    meaning = db.Column(db.String(500), nullable=False)
    phonetic = db.Column(db.String(200), default="")
    example = db.Column(db.Text, default="")

    # SM-2 review state
    ease = db.Column(db.Float, nullable=False, default=2.5)
    interval_days = db.Column(db.Integer, nullable=False, default=0)
    repetitions = db.Column(db.Integer, nullable=False, default=0)

    due = db.Column(
        db.DateTime,
        nullable=False,
        default=utcnow,
        index=True,
    )

    # Relationship
    deck = db.relationship(
        "Deck",
        back_populates="cards",
    )
#
# ---- 4. Việc cần làm ngoài file này ---------------------------------------
# Trong __init__.py, hàm create_app():
#   - thêm SQLALCHEMY_DATABASE_URI=default_database_uri() (lấy từ config.py)
#   - gọi db.init_app(app)
#   - gọi db.create_all() bên trong `with app.app_context():`
#
# ---- 5. Kiểm tra --------------------------------------------------------------
#   ENGLISH_STUDY_DB=./thu.db uv run flask --app english_buddy shell
#   Trong shell: tạo 1 Deck, thêm 2 Card qua Card(deck=d, ...) rồi commit.
#   Kết quả đúng: d.cards.count() == 2 và d.due_count() == 2 (thẻ mới đến hạn ngay).
#   Tạo thêm một Deck trùng tên thì commit phải báo IntegrityError.
#   Kiểm tra xong thì xoá file thu.db.
# =============================================================================
from datetime import UTC, datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utcnow() -> datetime:
    """Naive UTC timestamp (SQLite stores datetimes without timezone)."""
    return datetime.now(UTC).replace(tzinfo=None)
    class Deck(db.Model):
    __tablename__ = "deck"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    description = db.Column(db.Text, default="")
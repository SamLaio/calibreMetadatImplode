import re

from calibre.utils.localization import get_lang

COLUMN_KEY = "#hardcover_lists"
BOOK_DETAILS_PREF = "book_display_fields"
TRANSLATED_COLUMNS_PREF = "hardcover_sync_translated_columns"

TEXT_DISPLAY = {"description": ""}

RATING_COLUMN_KEY = "#hc_rating"
RATING_DISPLAY = {"allow_half_stars": True}

REVIEW_COLUMN_KEY = "#review"
# A long-text (comments-style) column rendered as HTML, matching the column a
# user would create by hand for reviews.
REVIEW_DISPLAY = {"interpret_as": "html", "heading_position": "hide"}

NOTES_COLUMN_KEY = "#hc_notes"
QUOTES_COLUMN_KEY = "#hc_quotes"

# A long-text column shown as plain text, with the comments-style editor. Used
# for the Notes and Quotes columns, which can hold multiple journal entries.
JOURNAL_DISPLAY = {"interpret_as": "long-text", "heading_position": "side"}

# Journal entries are joined into one column with this separator; on push the
# column is split back on any line that is just dashes.
JOURNAL_SEPARATOR = "\n\n---\n\n"
_JOURNAL_SPLIT_RE = re.compile(r"(?m)^[ \t]*-{3,}[ \t]*$")
# A quote line may be prefixed with a page like "p123: ..." to set position.
_QUOTE_PAGE_RE = re.compile(r"^[ \t]*p\.?[ \t]*(\d+)[ \t]*[:\-][ \t]*", re.IGNORECASE)


def split_journal_entries(value) -> list[str]:
    """Split a Notes/Quotes column value into individual trimmed entries."""
    text = comments_to_plain_text(value)
    parts = _JOURNAL_SPLIT_RE.split(text)
    return [part.strip() for part in parts if part.strip()]


def join_journal_entries(entries) -> str:
    """Join individual entries into a single column value."""
    return JOURNAL_SEPARATOR.join(entry.strip() for entry in entries if entry.strip())


def parse_quote_page(text):
    """Return (quote_text, page or None), reading an optional 'p123:' prefix."""
    match = _QUOTE_PAGE_RE.match(text or "")
    if not match:
        return text.strip(), None
    page = int(match.group(1))
    return text[match.end():].strip(), page


def format_quote_entry(entry: str, page) -> str:
    """Render a quote entry with an optional page prefix for the column."""
    entry = (entry or "").strip()
    if page is None:
        return entry
    return f"p{page}: {entry}"


STATUS_COLUMN_KEY = "#hc_status"
# Hardcover user_book_statuses, in shelf order. The ids are stable on the API.
STATUS_VALUES = (
    (1, "Want to Read"),
    (2, "Currently Reading"),
    (3, "Read"),
    (4, "Paused"),
    (5, "Did Not Finish"),
    (6, "Ignored"),
)
STATUS_ID_TO_NAME = {sid: name for sid, name in STATUS_VALUES}
STATUS_NAME_TO_ID = {name: sid for sid, name in STATUS_VALUES}
STATUS_DISPLAY = {
    "enum_values": [name for _sid, name in STATUS_VALUES],
    "enum_colors": [],
    "use_decorations": 0,
}


def hardcover_status_to_calibre(status_id) -> str | None:
    """Map a Hardcover status_id to its enumeration name, or None if unknown."""
    if status_id is None:
        return None
    try:
        return STATUS_ID_TO_NAME.get(int(status_id))
    except (TypeError, ValueError):
        return None


def calibre_status_to_hardcover(value) -> int | None:
    """Map a status name to its Hardcover status_id, or None when blank."""
    if not value:
        return None
    return STATUS_NAME_TO_ID.get(str(value).strip())


def comments_to_plain_text(value) -> str:
    """Reduce a Comments value (usually HTML) to plain text with line breaks."""
    if value is None:
        return ""
    text = str(value)
    if "<" in text and ">" in text:
        text = re.sub(r"(?i)<\s*br\s*/?\s*>", "\n", text)
        text = re.sub(r"(?i)</\s*(p|div|li|h[1-6])\s*>", "\n", text)
        text = re.sub(r"(?s)<[^>]+>", "", text)
        import html as _html

        text = _html.unescape(text)
    return text.replace("\r\n", "\n").replace("\r", "\n")


def review_value_to_slate(value) -> dict | None:
    """Convert a Comments-field value into Hardcover's Slate document.

    Accepts plain text or HTML, returning None for blank input so callers can
    skip it. Each non-empty line becomes a paragraph block, mirroring the shape
    Hardcover stores in ``review_slate``.
    """
    text = comments_to_plain_text(value)
    lines = [line.strip() for line in text.split("\n")]
    lines = [line for line in lines if line]
    if not lines:
        return None
    children = [
        {
            "data": {},
            "type": "paragraph",
            "object": "block",
            "children": [{"text": line, "object": "text"}],
        }
        for line in lines
    ]
    return {"document": {"object": "document", "children": children}}


def hardcover_rating_to_calibre(rating) -> int | None:
    """Convert a Hardcover rating (0-5, half steps) to Calibre's 0-10 scale.

    Returns None when there is no usable rating, so the column stays blank.
    """
    if rating is None:
        return None
    try:
        value = float(rating)
    except (TypeError, ValueError):
        return None
    if value <= 0:
        return None
    return max(1, min(10, int(round(value * 2))))


def calibre_rating_to_hardcover(value) -> float | None:
    """Convert Calibre's 0-10 rating to Hardcover's 0-5 scale (half steps).

    Returns None for a blank/zero rating so callers can skip it.
    """
    if value is None:
        return None
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    if number <= 0:
        return None
    return min(5.0, max(0.5, number / 2.0))


def _db(gui):
    """Return the Calibre Cache API for library read/write operations."""
    current = gui.current_db
    if hasattr(current, "new_api"):
        return current.new_api
    return current


def _existing_custom_column(db, label):
    query = db.backend.execute(
        "SELECT id, name, datatype, is_multiple "
        "FROM custom_columns WHERE label=?",
        (label,),
    )
    row = next(iter(query), None)
    if row is None:
        return None
    return {
        "num": row[0],
        "name": row[1],
        "datatype": row[2],
        "is_multiple": bool(row[3]),
    }


def has_lists_column(db) -> bool:
    if db is None:
        return False
    field = db.field_metadata.get(COLUMN_KEY)
    return bool(field and field["datatype"] == "text" and field["is_multiple"])


def _ensure_column(gui, key, default, translated, datatype, display) -> bool:
    db = _db(gui)
    label = key[1:]
    multiple = key == COLUMN_KEY
    existing = _existing_custom_column(db, label)
    # calibre 延後到重啟才刪欄，同名重建會失敗並遺失原資料。
    if existing and (
        existing["datatype"] != datatype
        or existing["is_multiple"] != multiple
        or existing["name"] != default
    ):
        return False

    name = default
    if get_lang().lower().replace("-", "_") in ("zh_tw", "zh_hant", "zh_hant_tw"):
        # 使用者可能已將翻譯過的標題改回英文。重建的欄位則有新編號。
        done = db.pref(TRANSLATED_COLUMNS_PREF) or {}
        if existing and done.get(key) == existing["num"]:
            return False
        conflict = db.backend.execute("SELECT 1 FROM custom_columns WHERE name=?", (translated,))
        if not next(iter(conflict), None):
            name = translated

    if existing is None:
        num = db.create_custom_column(label, name, datatype, multiple, display=dict(display))
        _ensure_key_in_book_details(db, key)
    elif name != default:
        num = existing["num"]
        db.set_custom_column_metadata(num, name=name)
    else:
        return False
    if name == translated:
        db.set_pref(TRANSLATED_COLUMNS_PREF, {**done, key: num})
    gui.library_view.model().reset()
    return True


def ensure_hardcover_lists_column(gui) -> bool:
    return _ensure_column(gui, COLUMN_KEY, "Hardcover Lists", "Hardcover 書單", "text", TEXT_DISPLAY)


def ensure_hc_rating_column(gui) -> bool:
    return _ensure_column(gui, RATING_COLUMN_KEY, "Rating", "Hardcover 評分", "rating", RATING_DISPLAY)


def ensure_hc_review_column(gui) -> bool:
    return _ensure_column(gui, REVIEW_COLUMN_KEY, "Review", "書評", "comments", REVIEW_DISPLAY)


def ensure_hc_status_column(gui) -> bool:
    return _ensure_column(gui, STATUS_COLUMN_KEY, "Status", "閱讀狀態", "enumeration", STATUS_DISPLAY)


def ensure_hc_notes_column(gui) -> bool:
    return _ensure_column(gui, NOTES_COLUMN_KEY, "Notes", "筆記", "comments", JOURNAL_DISPLAY)


def ensure_hc_quotes_column(gui) -> bool:
    return _ensure_column(gui, QUOTES_COLUMN_KEY, "Quotes", "摘錄", "comments", JOURNAL_DISPLAY)


def _ensure_key_in_book_details(db, key) -> bool:
    """Show the given column in the Book Details panel, inserted after authors."""
    fieldlist = list(db.pref(BOOK_DETAILS_PREF) or ())
    if any(field == key for field, _ in fieldlist):
        return False

    insert_idx = len(fieldlist)
    for index, (field, _) in enumerate(fieldlist):
        if field == "authors":
            insert_idx = index + 1
            break
    fieldlist.insert(insert_idx, (key, True))
    db.set_pref(BOOK_DETAILS_PREF, fieldlist)
    return True

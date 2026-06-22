from data_structures import DynamicArray
from models import WordEntry


def load_from_file(file_path):
    """
    Tải các mục từ điển từ tệp văn bản.

    Định dạng mỗi dòng:
    word|meaning|example|synonym1,synonym2

    Ký tự phân tách có thể được escape bằng dấu gạch chéo ngược. Ví dụ "\\|"
    được hiểu là ký tự pipe thật trong nội dung, không phải điểm tách trường.
    Hàm này không dùng json/csv mà tự đọc toàn bộ tệp và phân tích tuần tự.
    """
    entries = DynamicArray()

    try:
        file_handle = open(file_path, "r", encoding="utf-8")
        content = file_handle.read()
        file_handle.close()
    except FileNotFoundError:
        return entries

    # Tách dòng bằng thuật toán duyệt tuyến tính O(N) trên chuỗi nội dung tệp.
    lines = _split_lines(content)
    index = 0
    while index < len(lines):
        line = lines.get(index).strip()
        if line != "":
            entry = _parse_entry_line(line)
            if entry is not None:
                entries.append(entry)
        index += 1

    return entries


def save_to_file(file_path, entries):
    """Lưu DynamicArray các WordEntry xuống tệp theo định dạng văn bản tự thiết kế."""
    file_handle = open(file_path, "w", encoding="utf-8")

    # Ghi tuần tự từng mục từ, không dùng module csv/json hoặc hàm serialize có sẵn.
    index = 0
    while index < len(entries):
        entry = entries.get(index)
        file_handle.write(_format_entry_line(entry))
        file_handle.write("\n")
        index += 1

    file_handle.close()


def load_word_list_from_file(file_path):
    """Tải tệp một từ trên một dòng vào DynamicArray các chuỗi."""
    words = DynamicArray()

    try:
        file_handle = open(file_path, "r", encoding="utf-8")
        content = file_handle.read()
        file_handle.close()
    except FileNotFoundError:
        return words

    # Lịch sử tìm kiếm và danh sách từ yêu thích đều được đọc bằng duyệt tuyến tính.
    lines = _split_lines(content)
    index = 0
    while index < len(lines):
        word = _unescape_text(lines.get(index).strip())
        if word != "":
            words.append(word)
        index += 1

    return words


def save_word_list_to_file(file_path, words):
    """Ghi DynamicArray chuỗi xuống tệp, mỗi dòng là một giá trị đã escape."""
    file_handle = open(file_path, "w", encoding="utf-8")

    # Escape trước khi ghi để bảo toàn các ký tự đặc biệt trong dữ liệu văn bản.
    index = 0
    while index < len(words):
        file_handle.write(_escape_text(words.get(index)))
        file_handle.write("\n")
        index += 1

    file_handle.close()


def _format_entry_line(entry):
    """Chuyển một WordEntry thành một dòng văn bản theo định dạng tự xây dựng."""
    synonyms_text = ""
    index = 0
    while index < len(entry.synonyms):
        # Dấu phẩy chỉ đóng vai trò phân tách sau khi từng synonym đã được escape.
        if index > 0:
            synonyms_text += ","
        synonyms_text += _escape_text(entry.synonyms.get(index))
        index += 1

    return (
        _escape_text(entry.word)
        + "|"
        + _escape_text(entry.meaning)
        + "|"
        + _escape_text(entry.example)
        + "|"
        + synonyms_text
    )


def _parse_entry_line(line):
    """Phân tích một dòng dữ liệu thành WordEntry bằng bộ tách chuỗi tự cài đặt."""
    # Tách theo dấu | nhưng bỏ qua các dấu | đã được escape.
    fields = _split_unescaped(line, "|")

    if len(fields) < 2:
        return None

    word = _unescape_text(fields.get(0)).strip()
    meaning = _unescape_text(fields.get(1)).strip()

    example = ""
    if len(fields) >= 3:
        example = _unescape_text(fields.get(2)).strip()

    synonyms = DynamicArray()
    if len(fields) >= 4:
        # Danh sách từ đồng nghĩa cũng được tách thủ công theo dấu phẩy không escape.
        synonym_fields = _split_unescaped(fields.get(3), ",")
        index = 0
        while index < len(synonym_fields):
            synonym = _unescape_text(synonym_fields.get(index)).strip()
            if synonym != "":
                synonyms.append(synonym)
            index += 1

    if word == "" or meaning == "":
        return None

    return WordEntry(word, meaning, example, synonyms)


def _split_lines(text):
    """
    Tách chuỗi thành các dòng bằng một lượt duyệt O(N).

    Hàm tự nhận diện ký tự xuống dòng thay vì dùng splitlines(), giúp minh họa
    rõ thao tác quét tuần tự trong xử lý tệp văn bản.
    """
    lines = DynamicArray()
    current = ""
    index = 0

    while index < len(text):
        char = text[index]

        if char == "\n":
            # Gặp LF thì kết thúc một dòng và đưa dòng hiện tại vào DynamicArray.
            lines.append(current)
            current = ""
        elif char != "\r":
            # Bỏ qua CR để hỗ trợ cả định dạng xuống dòng Windows CRLF.
            current += char

        index += 1

    # Nếu tệp không kết thúc bằng ký tự xuống dòng, vẫn cần lưu dòng cuối.
    if current != "":
        lines.append(current)

    return lines


def _split_unescaped(text, delimiter):
    """
    Tách chuỗi theo delimiter bằng duyệt tuyến tính O(N), có xét escape character.

    Biến escaped cho biết ký tự hiện tại có bị vô hiệu hóa vai trò đặc biệt hay
    không. Nhờ vậy chương trình tự xử lý định dạng văn bản an toàn mà không cần
    phụ thuộc vào json hoặc csv.
    """
    parts = DynamicArray()
    current = ""
    escaped = False
    index = 0

    while index < len(text):
        char = text[index]

        if escaped:
            # Giữ lại dấu escape để _unescape_text xử lý thống nhất ở bước sau.
            current += "\\" + char
            escaped = False
        elif char == "\\":
            # Ký tự kế tiếp sẽ được xem là dữ liệu thường, không phải delimiter.
            escaped = True
        elif char == delimiter:
            parts.append(current)
            current = ""
        else:
            current += char

        index += 1

    if escaped:
        # Trường hợp chuỗi kết thúc bằng dấu \ thì giữ nguyên ký tự này như dữ liệu.
        current += "\\"

    parts.append(current)
    return parts


def _escape_text(text):
    """Mã hóa các ký tự đặc biệt trước khi ghi xuống tệp văn bản."""
    result = ""
    index = 0

    while index < len(text):
        char = text[index]

        # Mỗi ký tự đặc biệt được thay bằng dạng có tiền tố \ để tránh nhầm delimiter.
        if char == "\\":
            result += "\\\\"
        elif char == "|":
            result += "\\|"
        elif char == ",":
            result += "\\,"
        elif char == "\n":
            result += "\\n"
        elif char == "\r":
            result += "\\r"
        else:
            result += char

        index += 1

    return result


def _unescape_text(text):
    """Giải mã chuỗi đã escape sau khi đọc từ tệp."""
    result = ""
    escaped = False
    index = 0

    while index < len(text):
        char = text[index]

        if escaped:
            # Chuyển các mã escape đặc biệt về ký tự điều khiển tương ứng.
            if char == "n":
                result += "\n"
            elif char == "r":
                result += "\r"
            else:
                result += char
            escaped = False
        elif char == "\\":
            escaped = True
        else:
            result += char

        index += 1

    if escaped:
        # Nếu escape bị treo ở cuối chuỗi, giữ lại dấu \ để không làm mất dữ liệu.
        result += "\\"

    return result

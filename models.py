from data_structures import DynamicArray


class WordEntry:
    """
    Mô hình dữ liệu biểu diễn một mục từ trong từ điển Anh - Việt.

    Đối tượng này đóng vai trò là dữ liệu được lưu trong mỗi nút của BST.
    Thuộc tính synonyms bắt buộc dùng DynamicArray tự cài đặt thay cho list
    chuẩn của Python để nhất quán với yêu cầu không dùng cấu trúc dữ liệu nâng cao.
    """

    def __init__(self, word, meaning, example="", synonyms=None):
        # strip() chuẩn hóa dữ liệu nhập vào, loại bỏ khoảng trắng thừa ở hai đầu.
        self.word = word.strip()
        self.meaning = meaning.strip()
        self.example = example.strip()

        # Nếu không truyền danh sách đồng nghĩa, tạo một DynamicArray rỗng.
        if synonyms is None:
            self.synonyms = DynamicArray()
        else:
            # Giữ nguyên cấu trúc DynamicArray đã được tầng gọi chuẩn bị.
            self.synonyms = synonyms

    def synonyms_as_text(self):
        """Chuyển DynamicArray chứa từ đồng nghĩa thành chuỗi hiển thị."""
        if len(self.synonyms) == 0:
            return "None"

        # Ghép chuỗi thủ công bằng vòng lặp để không phụ thuộc vào list chuẩn.
        text = ""
        index = 0
        while index < len(self.synonyms):
            if index > 0:
                text += ", "
            text += self.synonyms.get(index)
            index += 1
        return text

    def display(self):
        """Tạo biểu diễn nhiều dòng thân thiện để tầng CLI in ra màn hình."""
        # Ngay cả dữ liệu hiển thị tạm thời cũng dùng DynamicArray để giữ đúng kiến trúc.
        lines = DynamicArray()
        lines.append("Word: " + self.word)
        lines.append("Meaning: " + self.meaning)

        # Ví dụ chỉ được hiển thị khi người dùng thật sự cung cấp nội dung.
        if self.example != "":
            lines.append("Example: " + self.example)

        lines.append("Synonyms: " + self.synonyms_as_text())

        # Tự ghép các dòng thành một chuỗi hoàn chỉnh theo thứ tự đã thêm vào mảng.
        text = ""
        index = 0
        while index < len(lines):
            if index > 0:
                text += "\n"
            text += lines.get(index)
            index += 1

        return text

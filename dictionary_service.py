import os
from algorithms import find_approximate_words
from data_structures import BinarySearchTree, DynamicArray
from file_io import (
    load_from_file,
    load_word_list_from_file,
    save_to_file,
    save_word_list_to_file,
)
from models import WordEntry


class DictionaryService:
    """
    Lớp dịch vụ nghiệp vụ của ứng dụng từ điển.

    Tầng CLI chỉ gọi các phương thức của lớp này thay vì thao tác trực tiếp với
    tệp hoặc cấu trúc dữ liệu. Cách tách lớp này giúp phần giao diện, xử lý
    nghiệp vụ và lưu trữ dữ liệu độc lập hơn.
    """

    def __init__(
        self,
        dictionary_file="data/dictionary.txt",
        history_file="data/history.txt",
        favorites_file="data/favorites.txt",
        history_limit=10,
    ):
        self.dictionary_file = dictionary_file
        self.history_file = history_file
        self.favorites_file = favorites_file
        self.history_limit = history_limit

        # Tự động tạo thư mục data nếu chưa tồn tại để các tệp văn bản có nơi lưu trữ.
        os.makedirs("data", exist_ok=True)

        # BST lưu toàn bộ từ điển; lịch sử và yêu thích dùng cấu trúc DynamicArray.
        self.tree = BinarySearchTree()
        self.history = load_word_list_from_file(self.history_file)
        self.favorites = load_from_file(self.favorites_file)

        # Tải dữ liệu từ file và chèn vào BST bằng chiến lược chia đôi để giảm lệch cây.
        entries = load_from_file(self.dictionary_file)
        self._insert_balanced(entries, 0, len(entries) - 1)

    def _insert_balanced(self, entries, start, end):
        """
        Chèn dữ liệu vào BST theo hướng chia đôi đoạn dữ liệu.

        Khi entries đã được lưu theo thứ tự duyệt giữa, cách chọn phần tử giữa
        trước giúp cây ít bị suy biến thành danh sách liên kết hơn so với chèn
        tuần tự từ đầu đến cuối.
        """
        # Điều kiện dừng của đệ quy khi đoạn cần xử lý không còn phần tử.
        if start > end:
            return

        # Chọn phần tử giữa để làm nút trước, sau đó xử lý hai nửa trái/phải.
        mid = (start + end) // 2
        self.tree.insert(entries.get(mid))

        self._insert_balanced(entries, start, mid - 1)
        self._insert_balanced(entries, mid + 1, end)

    def add_word(self, word, meaning, example, synonyms):
        """Thêm hoặc cập nhật một mục từ rồi ghi lại toàn bộ từ điển xuống file."""
        entry = WordEntry(word, meaning, example, synonyms)
        self.tree.insert(entry)
        self._save_dictionary()
        return entry

    def exact_search(self, word):
        """Tìm chính xác một từ trong BST và cập nhật lịch sử nếu tìm thấy."""
        entry = self.tree.search(word.strip())
        if entry is not None:
            self.add_to_history(entry.word)
        return entry

    def approximate_search(self, word, max_distance):
        """Tìm gần đúng bằng Levenshtein và lưu truy vấn vào lịch sử nếu có kết quả."""
        matches = find_approximate_words(word.strip(), self.tree.root, max_distance)
        if len(matches) > 0:
            self.add_to_history(word.strip())
        return matches

    def add_to_history(self, word):
        """Thêm từ vào lịch sử tìm kiếm, giữ tối đa history_limit phần tử gần nhất."""
        clean_word = word.strip()
        if clean_word == "":
            return

        # Xóa bản ghi cũ trùng nhau để lần tìm kiếm mới nhất luôn nằm ở cuối danh sách.
        index = 0
        while index < len(self.history):
            if self.history.get(index).lower() == clean_word.lower():
                self.history.remove_at(index)
            else:
                index += 1

        self.history.append(clean_word)

        # Nếu vượt giới hạn, xóa từ đầu mảng động để chỉ giữ lại N truy vấn mới nhất.
        while len(self.history) > self.history_limit:
            self.history.remove_at(0)

        save_word_list_to_file(self.history_file, self.history)

    def get_history(self):
        """Trả về DynamicArray lịch sử để tầng CLI hiển thị."""
        return self.history

    def add_to_favorites(self, word):
        """Thêm một mục từ đang tồn tại trong BST vào danh sách yêu thích."""
        entry = self.tree.search(word.strip())
        if entry is None:
            return False

        # Không thêm trùng; kiểm tra được thực hiện bằng duyệt tuyến tính thủ công.
        if self._favorites_contains(entry.word):
            return True

        self.favorites.append(entry)
        save_to_file(self.favorites_file, self.favorites)
        return True

    def remove_from_favorites(self, word):
        """Xóa một từ khỏi danh sách yêu thích nếu tìm thấy."""
        target = word.strip().lower()
        index = 0

        # DynamicArray không có chỉ mục băm, vì vậy thao tác xóa dùng tìm kiếm tuyến tính.
        while index < len(self.favorites):
            if self.favorites.get(index).word.lower() == target:
                self.favorites.remove_at(index)
                save_to_file(self.favorites_file, self.favorites)
                return True
            index += 1

        return False

    def get_favorites(self):
        """Trả về DynamicArray các mục từ yêu thích."""
        return self.favorites

    def save_all(self):
        """Ghi toàn bộ trạng thái hiện tại của từ điển, lịch sử và yêu thích xuống file."""
        self._save_dictionary()
        save_word_list_to_file(self.history_file, self.history)
        save_to_file(self.favorites_file, self.favorites)

    def _favorites_contains(self, word):
        """Kiểm tra trùng lặp trong danh sách yêu thích bằng duyệt tuyến tính O(N)."""
        target = word.lower()
        index = 0

        while index < len(self.favorites):
            if self.favorites.get(index).word.lower() == target:
                return True
            index += 1

        return False

    def _save_dictionary(self):
        """Chuyển BST về DynamicArray theo thứ tự chữ cái rồi lưu xuống file."""
        entries = self.tree.to_array()
        save_to_file(self.dictionary_file, entries)

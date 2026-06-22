class DynamicArray:

    def __init__(self, initial_capacity=4):
        # Đảm bảo sức chứa ban đầu tối thiểu là 1 để tránh lỗi cấp phát
        if initial_capacity < 1:
            initial_capacity = 1
        self._capacity = initial_capacity  # Sức chứa tối đa hiện tại của mảng
        self._size = 0                     # Số lượng phần tử thực tế đang lưu trữ
        self._data = [None] * self._capacity # Khởi tạo mảng tĩnh với các giá trị rỗng

    def __len__(self):
        """Trả về số lượng phần tử thực tế đang có trong mảng."""
        return self._size

    def __iter__(self):
        """Cho phép duyệt qua mảng bằng vòng lặp (iterator) thông qua con trỏ index."""
        index = 0
        while index < self._size:
            yield self._data[index]
            index += 1

    def is_empty(self):
        """Kiểm tra xem mảng có rỗng hay không."""
        return self._size == 0

    def append(self, value):
        """
        Thêm một phần tử vào cuối mảng.
        Thuật toán: Nếu mảng đã đầy (size == capacity), tiến hành nhân đôi
        kích thước mảng (_resize) trước khi thêm để đảm bảo đủ bộ nhớ.
        """
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        self._data[self._size] = value
        self._size += 1

    def get(self, index):
        """Truy xuất phần tử tại vị trí index."""
        self._check_index(index)
        return self._data[index]

    def set(self, index, value):
        """Ghi đè giá trị của phần tử tại vị trí index."""
        self._check_index(index)
        self._data[index] = value

    def remove_at(self, index):
        """
        Xóa phần tử tại vị trí index.
        Thuật toán (Độ phức tạp O(N)): Phải dịch chuyển toàn bộ các phần tử 
        nằm bên phải của index sang trái 1 ô để lấp đầy khoảng trống.
        """
        self._check_index(index)
        removed_value = self._data[index]

        # Dịch chuyển từng phần tử sang trái
        current = index
        while current < self._size - 1:
            self._data[current] = self._data[current + 1]
            current += 1

        self._size -= 1
        self._data[self._size] = None # Xóa tham chiếu ở phần tử cuối cùng cũ

        # Tối ưu hóa bộ nhớ: Thu hẹp kích thước mảng đi một nửa nếu số 
        # phần tử thực tế giảm xuống chỉ còn <= 25% sức chứa.
        if self._capacity > 4 and self._size <= self._capacity // 4:
            self._resize(self._capacity // 2)

        return removed_value

    def clear(self):
        """Xóa trắng toàn bộ mảng và reset kích thước."""
        index = 0
        while index < self._size:
            self._data[index] = None
            index += 1
        self._size = 0

    def contains_string_ignore_case(self, value):
        """
        Duyệt tuyến tính O(N) để kiểm tra xem một chuỗi có tồn tại trong mảng không,
        không phân biệt chữ hoa/chữ thường.
        """
        target = value.lower()
        index = 0
        while index < self._size:
            current = self._data[index]
            if isinstance(current, str) and current.lower() == target:
                return True
            index += 1
        return False

    def _resize(self, new_capacity):
        """
        Cấp phát lại bộ nhớ cho mảng (Reallocation).
        Tạo một mảng tĩnh mới với kích thước new_capacity, sau đó sao chép
        tuần tự toàn bộ dữ liệu từ mảng cũ sang mảng mới.
        """
        if new_capacity < 4:
            new_capacity = 4

        new_data = [None] * new_capacity
        index = 0
        while index < self._size:
            new_data[index] = self._data[index]
            index += 1

        self._data = new_data
        self._capacity = new_capacity

    def _check_index(self, index):
        """Hàm phụ trợ kiểm tra ranh giới mảng, chống lỗi Out of Bounds."""
        if index < 0 or index >= self._size:
            raise IndexError("Lỗi: Chỉ số vượt quá giới hạn của mảng động.")


class BSTNode:
    """
    Nút (Node) cơ sở cho Cây nhị phân tìm kiếm.

    Mỗi nút lưu trữ một thực thể WordEntry. Cây sẽ được sắp xếp dựa trên
    dạng chữ thường (lowercase) của entry.word, giúp thuật toán tìm kiếm
    có thể loại bỏ một nửa số nhánh tại mỗi bước duyệt (trung bình).
    """

    def __init__(self, entry):
        self.entry = entry  # Đối tượng WordEntry chứa dữ liệu từ vựng
        self.left = None    # Con trỏ nhánh trái (chứa các từ đứng trước theo Alphabet)
        self.right = None   # Con trỏ nhánh phải (chứa các từ đứng sau theo Alphabet)


class BinarySearchTree:
    """
    Cấu trúc dữ liệu Cây nhị phân tìm kiếm (Binary Search Tree - BST).
    Được tự cài đặt để lưu trữ từ điển, thay thế cho việc dùng cấu trúc 
    dict/hash map có sẵn, đảm bảo tốc độ tra cứu tối ưu O(log N).
    """

    def __init__(self):
        self.root = None    # Nút gốc của cây
        self._size = 0      # Tổng số từ vựng đang lưu trữ

    def __len__(self):
        return self._size

    def insert(self, entry):
        """
        Chèn một từ vựng mới vào cây.
        
        Nếu từ khóa (word) đã tồn tại, thực thể entry cũ sẽ được ghi đè bằng
        thực thể mới. Thuật toán này giúp tính năng "Thêm từ" kiêm luôn
        vai trò "Cập nhật từ" mà không sinh ra các node trùng lặp rác.
        """
        if self.root is None:
            self.root = BSTNode(entry)
            self._size = 1
            return

        key = entry.word.lower()
        current = self.root

        # Duyệt cây để tìm vị trí chèn hợp lý
        while current is not None:
            current_key = current.entry.word.lower()

            if key == current_key:
                # Từ đã tồn tại -> Cập nhật nội dung
                current.entry = entry
                return
            
            if key < current_key:
                # Khóa nhỏ hơn -> Rẽ nhánh trái
                if current.left is None:
                    current.left = BSTNode(entry)
                    self._size += 1
                    return
                current = current.left
            else:
                # Khóa lớn hơn -> Rẽ nhánh phải
                if current.right is None:
                    current.right = BSTNode(entry)
                    self._size += 1
                    return
                current = current.right

    def search(self, word):
        """
        Tìm kiếm chính xác một từ vựng dựa trên thuật toán chia đôi nhánh.
        Độ phức tạp thời gian: Trung bình O(log N), Tệ nhất O(N).
        """
        target = word.lower()
        current = self.root

        while current is not None:
            current_key = current.entry.word.lower()

            if target == current_key:
                return current.entry  # Tìm thấy
            if target < current_key:
                current = current.left  # Tiếp tục tìm ở nhánh trái
            else:
                current = current.right # Tiếp tục tìm ở nhánh phải

        return None # Không tìm thấy

    def in_order_traversal(self, visit_function):
        """
        Duyệt cây theo thứ tự Trái - Gốc - Phải (In-order Traversal).
        Hàm này giúp xuất ra toàn bộ từ vựng đã được sắp xếp chuẩn xác theo 
        bảng chữ cái Alphabet mà tuyệt đối không cần gọi hàm .sort() có sẵn.
        """
        self._in_order_recursive(self.root, visit_function)

    def to_array(self):
        """
        Chuyển đổi toàn bộ cấu trúc cây thành cấu trúc Mảng động (DynamicArray).
        Rất hữu ích khi cần lưu dữ liệu xuống file text tuần tự.
        """
        entries = DynamicArray()

        def add_entry(entry):
            entries.append(entry)

        # Gọi hàm duyệt cây và đẩy từng node vào mảng
        self.in_order_traversal(add_entry)
        return entries

    def _in_order_recursive(self, node, visit_function):
        """Hàm đệ quy lõi thực hiện logic duyệt In-order."""
        if node is None:
            return

        self._in_order_recursive(node.left, visit_function) # Duyệt hết nhánh trái
        visit_function(node.entry)                          # Xử lý tại nút gốc
        self._in_order_recursive(node.right, visit_function)# Duyệt tiếp nhánh phải


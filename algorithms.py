from data_structures import DynamicArray


def levenshtein_distance(source, target):
    """
    Tính khoảng cách Levenshtein bằng quy hoạch động.

    Ô matrix[i][j] lưu số phép biến đổi ít nhất để chuyển source[0:i] thành
    target[0:j]. Ba phép biến đổi được xét là thêm ký tự, xóa ký tự và thay thế
    ký tự. Đây là cách tiếp cận chuẩn của tư duy quy hoạch động: lời giải lớn
    được xây dựng từ các lời giải con nhỏ hơn.

    Ma trận hai chiều được tạo thủ công bằng các vòng lặp lồng nhau, không dùng
    numpy hoặc thư viện toán học ngoài. Việc này phù hợp với yêu cầu tự cài đặt
    thuật toán và làm rõ chi phí bộ nhớ O(M*N).
    """
    # Chuẩn hóa chữ thường để khoảng cách không bị ảnh hưởng bởi hoa/thường.
    source = source.lower()
    target = target.lower()

    # Cộng thêm 1 để có hàng/cột cơ sở biểu diễn chuỗi rỗng.
    rows = len(source) + 1
    cols = len(target) + 1

    # Khởi tạo ma trận DP thủ công; mỗi ô ban đầu mang giá trị 0.
    matrix = []
    row_index = 0
    while row_index < rows:
        row = []
        col_index = 0
        while col_index < cols:
            row.append(0)
            col_index += 1
        matrix.append(row)
        row_index += 1

    # Trường hợp cơ sở: biến một tiền tố thành chuỗi rỗng cần toàn phép xóa.
    row_index = 0
    while row_index < rows:
        matrix[row_index][0] = row_index
        row_index += 1

    # Trường hợp cơ sở: biến chuỗi rỗng thành một tiền tố cần toàn phép thêm.
    col_index = 0
    while col_index < cols:
        matrix[0][col_index] = col_index
        col_index += 1

    # Điền bảng từ trên xuống dưới, trái sang phải để các ô phụ thuộc đã có giá trị.
    row_index = 1
    while row_index < rows:
        col_index = 1
        while col_index < cols:
            # Nếu hai ký tự cuối giống nhau thì không cần chi phí thay thế.
            if source[row_index - 1] == target[col_index - 1]:
                substitution_cost = 0
            else:
                substitution_cost = 1

            # Ba khả năng quy hoạch động tương ứng với xóa, thêm và thay thế.
            delete_cost = matrix[row_index - 1][col_index] + 1
            insert_cost = matrix[row_index][col_index - 1] + 1
            replace_cost = matrix[row_index - 1][col_index - 1] + substitution_cost

            # Tự tìm giá trị nhỏ nhất thay vì dùng min() để thể hiện rõ bước chọn tối ưu.
            best_cost = delete_cost
            if insert_cost < best_cost:
                best_cost = insert_cost
            if replace_cost < best_cost:
                best_cost = replace_cost

            matrix[row_index][col_index] = best_cost
            col_index += 1

        row_index += 1

    # Ô cuối cùng là lời giải cho toàn bộ hai chuỗi.
    return matrix[rows - 1][cols - 1]


def find_approximate_words(target_word, bst_root, max_distance):
    """
    Duyệt BST tự cài đặt và trả về các WordEntry có khoảng cách Levenshtein
    không vượt quá max_distance so với target_word.

    Tìm gần đúng không thể chỉ đi một nhánh như tìm chính xác, vì khoảng cách
    chỉnh sửa không tuân theo thứ tự chữ cái của BST. Do đó thuật toán phải
    duyệt toàn bộ cây và lưu kết quả trong DynamicArray tự cài đặt.
    """
    matches = DynamicArray()
    _collect_approximate_words(bst_root, target_word, max_distance, matches)
    return matches


def _collect_approximate_words(node, target_word, max_distance, matches):
    """Hàm hỗ trợ đệ quy để duyệt cây và gom các mục từ gần đúng."""
    # Gặp nút rỗng nghĩa là đã đi hết một nhánh của cây.
    if node is None:
        return

    # Duyệt trái trước để kết quả có xu hướng theo thứ tự chữ cái.
    _collect_approximate_words(node.left, target_word, max_distance, matches)

    # Tính khoảng cách giữa từ cần tìm và từ tại nút hiện tại.
    distance = levenshtein_distance(target_word, node.entry.word)
    if distance <= max_distance:
        matches.append(node.entry)

    # Tiếp tục xét nhánh phải sau khi xử lý nút hiện tại.
    _collect_approximate_words(node.right, target_word, max_distance, matches)

from algorithms import levenshtein_distance
from data_structures import DynamicArray
from dictionary_service import DictionaryService


def parse_synonyms(text):
    synonyms = DynamicArray()
    current = ""
    index = 0

    while index < len(text):
        char = text[index]
        if char == ",":
            synonym = current.strip()
            if synonym != "":
                synonyms.append(synonym)
            current = ""
        else:
            current += char
        index += 1

    # Xử lý từ đồng nghĩa cuối cùng (sau dấu phẩy cuối hoặc nếu không có dấu phẩy nào)
    synonym = current.strip()
    if synonym != "":
        synonyms.append(synonym)

    return synonyms


def read_positive_integer(prompt, default_value):
    """
    Hàm phụ trợ lấy dữ liệu số nguyên từ bàn phím kèm theo xử lý ngoại lệ (Exception Handling).
    Sử dụng khối try-except để bắt lỗi ValueError, đảm bảo chương trình không bị đột ngột
    đóng (crash) khi người dùng cố tình nhập chữ cái thay vì số.
    """
    raw_value = input(prompt).strip()
    if raw_value == "":
        return default_value

    try:
        value = int(raw_value)
        if value < 0:
            print("Vui lòng nhập một số nguyên dương.")
            return default_value
        return value
    except ValueError:
        print("Định dạng số không hợp lệ. Sử dụng giá trị mặc định:", default_value)
        return default_value


def print_entries(entries):
    """Duyệt tuyến tính và in danh sách các thực thể từ vựng từ Mảng động ra màn hình Console."""
    if len(entries) == 0:
        print("Không tìm thấy dữ liệu.")
        return

    index = 0
    while index < len(entries):
        print("-" * 40)
        print(entries.get(index).display())
        index += 1


def add_word_flow(service):
    """
    Luồng giao diện xử lý thêm từ vựng mới.
    Thực hiện làm sạch dữ liệu đầu vào (loại bỏ khoảng trắng thừa bằng .strip())
    và ủy quyền (delegate) quá trình xử lý logic sâu cho tầng Business Logic (DictionaryService).
    """
    print("\nThêm Từ Mới")
    word = input("Từ tiếng Anh: ").strip()
    meaning = input("Nghĩa tiếng Việt: ").strip()
    example = input("Câu ví dụ: ").strip()
    synonyms_text = input("Các từ đồng nghĩa, ngăn cách bởi dấu phẩy: ").strip()

    if word == "" or meaning == "":
        print("Lỗi: Không được để trống Từ và Nghĩa.")
        return

    synonyms = parse_synonyms(synonyms_text)
    service.add_word(word, meaning, example, synonyms)
    print("Đã lưu thành công:", word)


def search_word_flow(service):
    """
    Luồng giao diện xử lý tra cứu từ vựng.
    Kết hợp tìm kiếm chính xác (O(log N) trên Cây BST) và tìm kiếm gần đúng (Levenshtein O(N*M^2)).
    Cơ chế UX: Nếu tìm kiếm chính xác thất bại, hệ thống tự động kích hoạt tính năng 
    gợi ý từ gõ sai dựa trên khoảng cách khoảng cách chỉnh sửa.
    """
    print("\nTra Cứu Từ Vựng")
    word = input("Nhập từ tiếng Anh cần tìm: ").strip()

    if word == "":
        print("Lỗi: Từ khóa tìm kiếm không được để trống.")
        return

    # Ưu tiên thực hiện tìm kiếm chính xác trước
    entry = service.exact_search(word)
    if entry is not None:
        print("\nKết quả tìm kiếm chính xác:")
        print("-" * 40)
        print(entry.display())
        return

    # Kích hoạt tìm kiếm gần đúng nếu không tìm thấy từ chính xác
    print("Không tìm thấy kết quả chính xác.")
    max_distance = read_positive_integer(
        "Nhập khoảng cách Levenshtein tối đa cho tính năng tìm gần đúng [Mặc định: 2]: ", 2
    )
    matches = service.approximate_search(word, max_distance)

    if len(matches) == 0:
        print("Không tìm thấy từ vựng gợi ý nào gần giống.")
        return

    print("\nCác từ vựng gợi ý (Tìm kiếm gần đúng):")
    index = 0
    while index < len(matches):
        match = matches.get(index)
        distance = levenshtein_distance(word, match.word)
        print("-" * 40)
        print("Khoảng cách sai lệch:", distance)
        print(match.display())
        index += 1


def view_history_flow(service):
    """Luồng giao diện hiển thị lịch sử tra cứu."""
    print("\nLịch Sử Tra Cứu")
    history = service.get_history()

    if len(history) == 0:
        print("Lịch sử đang trống.")
        return

    index = 0
    while index < len(history):
        print(str(index + 1) + ". " + history.get(index))
        index += 1


def manage_favorites_flow(service):
    """
    Luồng giao diện quản lý danh sách từ vựng yêu thích.
    Sử dụng vòng lặp (Sub-menu loop) để giữ người dùng ở lại menu con 
    cho đến khi họ chủ động chọn phím Thoát (Back).
    """
    while True:
        print("\nDanh Mục Yêu Thích")
        print("1. Xem danh sách yêu thích")
        print("2. Thêm vào yêu thích")
        print("3. Xóa khỏi yêu thích")
        print("4. Quay lại menu chính")

        choice = input("Vui lòng chọn chức năng: ").strip()

        if choice == "1":
            print_entries(service.get_favorites())
        elif choice == "2":
            word = input("Nhập từ tiếng Anh muốn thêm: ").strip()
            if service.add_to_favorites(word):
                print("Đã thêm vào danh mục yêu thích.")
            else:
                print("Không tìm thấy từ này trong từ điển.")
        elif choice == "3":
            word = input("Nhập từ tiếng Anh muốn xóa: ").strip()
            if service.remove_from_favorites(word):
                print("Đã xóa khỏi danh mục yêu thích.")
            else:
                print("Không tìm thấy từ này trong danh mục yêu thích.")
        elif choice == "4":
            return
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1-4.")


def main():
    
    service = DictionaryService()

    # Vòng lặp vô hạn (Infinite loop) duy trì sự sống của chương trình CLI
    while True:
        print("\n --- TỪ ĐIỂN ANH - VIỆT MODULAR ---")
        print("1. Thêm từ mới")
        print("2. Tra cứu từ vựng (Chính xác & Gần đúng)")
        print("3. Xem lịch sử tra cứu")
        print("4. Quản lý danh mục yêu thích")
        print("5. Lưu dữ liệu & Thoát")

        choice = input("Vui lòng chọn chức năng (1-5): ").strip()

        if choice == "1":
            add_word_flow(service)
        elif choice == "2":
            search_word_flow(service)
        elif choice == "3":
            view_history_flow(service)
        elif choice == "4":
            manage_favorites_flow(service)
        elif choice == "5":
            service.save_all() # Kích hoạt lưu toàn bộ dữ liệu trước khi đóng
            print("Dữ liệu đã được lưu an toàn. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1-5.")


# Đảm bảo mã nguồn chỉ chạy khi script này được gọi trực tiếp
if __name__ == "__main__":
    main() 

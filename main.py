"""Chương trình menu dòng lệnh hàng đợi thanh toán MoMo. Chạy: python main.py"""
from thanh_toan import make_queue, money, submit, process, bench_drain, memory_report

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MOMO - HÀNG ĐỢI THANH TOÁN =====")
    print("1. Xem hàng đợi")
    print("2. Gửi yêu cầu")
    print("3. Xử lý yêu cầu")
    print("4. Đo ba cách cài hàng đợi")
    print("5. Thoát")


def show_queue(queue):
    """In hàng đợi theo thứ tự gửi mà không làm thay đổi dữ liệu."""
    for code, phone, amount in queue.requests:
        print(f"{code} | {phone} | {money(amount)}")
    print(f"Đang chờ: {len(queue.requests)} yêu cầu")


def show_benchmark():
    """In kết quả đo thời gian và bộ nhớ của ba cách cài."""
    rows = bench_drain(SIZES)
    print("n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms)")
    for n, list_ms, linked_ms, deque_ms in rows:
        print(f"{n} | {list_ms:.1f} | {linked_ms:.1f} | {deque_ms:.1f}")
    list_bytes, deque_bytes = memory_report(80000)
    print(f"80000 phần tử: list {list_bytes} byte, deque {deque_bytes} byte")


def main():
    """Vòng lặp menu; lỗi dữ liệu được thông báo và chương trình tiếp tục."""
    queue = make_queue()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            show_queue(queue)
        elif choice == "2":
            phone = input("Số điện thoại: ")
            amount = input("Số tiền: ")
            try:
                request = submit(queue, phone, amount)
                print(f"Đã nhận {request[0]}: {money(request[2])}.")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            k_text = input("Số yêu cầu cần xử lý: ")
            try:
                done = process(queue, k_text)
                for code, phone, amount in done:
                    print(f"Đã xử lý {code}: {money(amount)}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            show_benchmark()
        elif choice == "5":
            print("MoMo cảm ơn bạn!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

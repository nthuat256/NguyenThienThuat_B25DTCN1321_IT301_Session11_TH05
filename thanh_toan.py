"""Nghiệp vụ hàng đợi yêu cầu thanh toán của ví MoMo, kèm đo ba cách cài hàng đợi.

Yêu cầu là tuple (mã, số điện thoại, số tiền); gửi trước xử lý trước. Hàng đợi của hệ thống là collections.deque.
"""
import sys
import time
from collections import deque


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    """Có sẵn. Hàng đợi liên kết của Session 09."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def enqueue(self, value):
        """Có sẵn."""
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._size += 1

    def dequeue(self):
        """Có sẵn. Rỗng báo IndexError("hàng đợi rỗng")."""
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value


class PaymentQueue:
    """Có sẵn. Hàng đợi yêu cầu (requests là deque) và số yêu cầu đã cấp mã."""

    def __init__(self):
        self.requests = deque()
        self.issued = 0


def money(value):
    """Có sẵn. 150000 -> "150.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(queue, phone_text, amount_text):
    """Kiểm tra thông tin và thêm yêu cầu mới vào cuối hàng đợi."""
    phone = str(phone_text).strip()
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    amount_text = str(amount_text).strip()
    if not amount_text.isdigit():
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")
    amount = int(amount_text)
    if amount < 1000 or amount > 50000000:
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")

    queue.issued += 1
    request = (f"YC{queue.issued:05d}", phone, amount)
    queue.requests.append(request)
    return request


def make_queue():
    """Có sẵn. Hàng đợi mẫu 4 yêu cầu."""
    queue = PaymentQueue()
    for phone, amount in [("0901112223", "150000"), ("0934556677", "2500000"), ("0987001122", "45000"), ("0909090909", "800000")]:
        submit(queue, phone, amount)
    return queue


def process(queue, k_text):
    """Xử lý tối đa k yêu cầu đầu hàng bằng popleft, giữ đúng thứ tự FIFO."""
    k_text = str(k_text).strip()
    if not k_text.isdigit() or int(k_text) <= 0:
        raise ValueError("Số yêu cầu phải là số nguyên dương")
    k = int(k_text)

    if not queue.requests:
        raise ValueError("Không có yêu cầu đang chờ")

    done = []
    for _ in range(min(k, len(queue.requests))):
        done.append(queue.requests.popleft())
    return done


def bench_drain(sizes):
    """Dựng sẵn ba hàng đợi rồi đo riêng thời gian lấy hết n phần tử."""
    rows = []
    for n in sizes:
        list_queue = list(range(n))
        linked_queue = LinkedQueue()
        for value in range(n):
            linked_queue.enqueue(value)
        deque_queue = deque(range(n))

        start = time.perf_counter()
        while list_queue:
            list_queue.pop(0)
        list_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        while linked_queue._size:
            linked_queue.dequeue()
        linked_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        while deque_queue:
            deque_queue.popleft()
        deque_ms = (time.perf_counter() - start) * 1000

        rows.append((n, list_ms, linked_ms, deque_ms))
    return rows


def memory_report(n):
    """Trả về số byte của list và deque, không tính riêng các số nguyên."""
    list_data = list(range(n))
    deque_data = deque(range(n))
    return sys.getsizeof(list_data), sys.getsizeof(deque_data)

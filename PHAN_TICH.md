# Phân tích và thiết kế: MoMo Payment Queue CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp lỗi |
|---|---|---|---|
| 1. Xem hàng đợi | Không có | In từng yêu cầu theo FIFO: mã, số điện thoại, số tiền; cuối cùng in `Đang chờ: n yêu cầu` | Hàng rỗng vẫn in `Đang chờ: 0 yêu cầu` |
| 2. Gửi yêu cầu | Số điện thoại, số tiền | Kiểm tra dữ liệu, cấp mã tăng dần `YCxxxxx`, thêm cuối deque và in mã cùng số tiền | Điện thoại sai: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; tiền không phải số nguyên hoặc ngoài 1.000–50.000.000: `Số tiền phải là số nguyên từ 1.000 đến 50.000.000`. Không thêm yêu cầu và không tăng mã khi lỗi |
| 3. Xử lý yêu cầu | k | Lấy tối đa k yêu cầu đầu hàng bằng `popleft()`, in theo thứ tự gửi | k không phải số nguyên dương: `Số yêu cầu phải là số nguyên dương`; hàng rỗng: `Không có yêu cầu đang chờ`. Nếu k lớn hơn số phần tử thì xử lý hết |
| 4. Đo ba cách | Không có (n lần lượt 20.000, 40.000, 80.000) | In thời gian lấy hết list, LinkedQueue, deque và số byte của list/deque 80.000 phần tử | Không có dữ liệu nhập từ người dùng |
| 5. Thoát | Chọn 5 | In `MoMo cảm ơn bạn!` và kết thúc | Lựa chọn ngoài 1–5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi tiếp tục menu |

## 2. Luồng chương trình

1. Tạo `PaymentQueue`, trong đó `requests` là `deque`; thêm bốn yêu cầu mẫu qua `submit()` để mã bắt đầu từ `YC00001`.
2. Hiển thị menu và nhận lựa chọn trong vòng lặp.
3. Chọn 1: duyệt deque từ đầu đến cuối để xem, không xóa phần tử.
4. Chọn 2: nhận điện thoại và số tiền; `submit()` kiểm tra trước, sau đó mới tăng số thứ tự, tạo tuple `(mã, điện thoại, số tiền)` và `append()` vào cuối deque.
5. Chọn 3: `process()` kiểm tra k và hàng đợi; lặp tối đa `min(k, số phần tử)` lần, mỗi lần gọi `popleft()` để lấy phần tử đầu.
6. Chọn 4: tạo sẵn ba cấu trúc với cùng n phần tử; chỉ bắt đầu đồng hồ sau khi dựng xong, đo riêng vòng lặp lấy hết phần tử. Đo bộ nhớ bằng `sys.getsizeof()` trên list và deque 80.000 phần tử.
7. Chọn 5: in lời cảm ơn và dừng. Mọi lỗi nhập liệu được bắt ở menu, in thông báo và quay lại menu.

## 3. Độ phức tạp và đo thời gian

| Cách | Lấy một phần tử | Lấy hết n phần tử | Giải thích |
|---|---:|---:|---|
| `list.pop(0)` | O(n) | O(n²) | Sau khi bỏ đầu, các phần tử còn lại phải dịch vị trí |
| `LinkedQueue.dequeue()` | O(1) | O(n) | Chuyển `head` sang node kế tiếp, không dịch dữ liệu |
| `deque.popleft()` | O(1) | O(n) | Lấy phần tử đầu deque mà không dịch toàn bộ phần còn lại |

Phiên bản Python đo: **Python 3.13.5** trong môi trường thực thi. Thời gian tính bằng mili giây; ba hàng đợi được tạo trước khi bắt đầu đo.

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
|---:|---:|---:|---:|
| 20.000 | 19.8 | 2.1 | 0.5 |
| 40.000 | 78.5 | 4.5 | 1.0 |
| 80.000 | 329.9 | 10.1 | 2.1 |

Khi n tăng gấp đôi, thời gian list tăng khoảng **4,0–4,2 lần**, phù hợp xu hướng O(n²). LinkedQueue tăng khoảng **2,1–2,2 lần** và deque khoảng **2,1–2,2 lần**, gần tuyến tính O(n). Thời gian thực tế có thể thay đổi theo CPU, tải máy và phiên bản Python; bảng là số đo của môi trường nêu trên, không phải số cố định cho mọi máy.

## 4. Bộ nhớ

Dùng `sys.getsizeof()` với cấu trúc chứa 80.000 số nguyên; không cộng kích thước riêng của các đối tượng số nguyên:

| Cấu trúc | Kích thước |
|---|---:|
| list 80.000 phần tử | 640.056 byte |
| deque 80.000 phần tử | 660.760 byte |

Trong lần đo này, deque lớn hơn list **20.704 byte**. Kết quả có thể khác giữa phiên bản Python và nền tảng vì cách cấp phát bộ nhớ của hai cấu trúc khác nhau.

## 5. So sánh và kết luận

- **LinkedQueue tự cài:** enqueue/dequeue O(1), dễ hiểu cách hoạt động của node và con trỏ `head`/`tail`. Tuy nhiên mỗi phần tử cần một node riêng, có thêm chi phí lưu `next`; phải tự bảo trì các trường hợp hàng rỗng, một node và cập nhật đầu/cuối. Code dài và dễ phát sinh lỗi hơn.
- **collections.deque:** có sẵn trong Python, thao tác `append()` và `popleft()` O(1), code ngắn, đã được tối ưu và ít công sức bảo trì. Bộ nhớ trong phép đo lớn hơn list một chút, nhưng tốc độ lấy đầu tốt hơn nhiều so với `list.pop(0)`.
- **list:** truy cập theo chỉ số thuận tiện, nhưng `pop(0)` phải dịch các phần tử còn lại nên không phù hợp với hàng đợi lớn.

**Kết luận:** MoMo nên dùng `collections.deque` cho hàng đợi thanh toán: FIFO được giữ đúng, lấy phần tử đầu O(1), triển khai ngắn và dễ bảo trì. Chênh lệch bộ nhớ nhỏ trong phép đo này là hợp lý so với lợi ích hiệu năng và độ đơn giản. `LinkedQueue` hữu ích cho mục đích học cấu trúc dữ liệu, nhưng không cần tự duy trì khi thư viện chuẩn đã có `deque`.

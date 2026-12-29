# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ cập bến | không nhập gì | Mỗi tàu một dòng `GMD03 \| 610 container`, giữ nguyên thứ tự hàng chờ | Hàng chờ rỗng thì không in dòng nào, chương trình vẫn chạy tiếp |
| 2. Thêm tàu | hai dòng `str`: mã tàu (`" gmd06 "`) và số container (`"200"`) | `Đã thêm GMD06`; tàu mới nối vào **cuối** hàng chờ, mã đã viết hoa, số đã chuyển `int` | `Lỗi: Mã tàu phải có dạng GMD và 2 chữ số` (với `GM07`, `GMD6`, mã dài); `Lỗi: Mã tàu đã có: GMD02`; `Lỗi: Số container phải là số nguyên từ 1 đến 5000` (với `0`, `5001`, `-3`, `x`, Enter rỗng) |
| 3. Chọn giải pháp | menu phụ, một dòng `str` | In `1. Thử lần lượt`, `2. Tìm nhị phân trên tốc độ`, rồi `Đang dùng giải pháp 1`; giá trị được cất đã `strip` nên `" 1 "` chấp nhận được | `Lỗi: Giải pháp phải là 1 hoặc 2` (với `7`, `0`, Enter rỗng) — giải pháp đang dùng **không đổi** sau lỗi. Chương trình bắt đầu với giải pháp 2 |
| 4. Tìm tốc độ nhỏ nhất | một dòng `str` số giờ (`check_hours`) | Mỗi tàu một dòng `GMD01 \| 340 container \| 4 giờ` (giờ lẻ làm tròn lên, tính **tại tốc độ vừa tìm**), rồi `Tốc độ nhỏ nhất: 90 container/giờ, tổng 20/20 giờ` và `Giải pháp 2: 10 lần kiểm tra` | Bẫy 2: số giờ bằng số tàu → `Tốc độ nhỏ nhất: 610 container/giờ, tổng 5/5 giờ`; `Lỗi: Không thể xong 5 tàu trong 4 giờ` (bẫy 3); `Lỗi: Số giờ phải là số nguyên từ 1 đến 10000` (`0`, `abc`, `10001`); `Lỗi: Chưa có tàu nào` |
| 5. Đo so sánh hai giải pháp | không nhập gì | Tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| kiểm tra 1 \| kiểm tra 2` và ba dòng n = 100, 200, 400 với số giờ `3n` | Không có nhánh lỗi; dữ liệu tạo ngoài đồng hồ đo |
| 6. Thoát | không nhập gì | `Tạm biệt!` và kết thúc | Phím khác → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
hang_doi = make_ships()
giai_phap = "2"
lặp:
    show_menu()
    lua_chon = input("Chọn chức năng (1-6): ")
    thử:
        1 -> in từng (mã, số container) của hang_doi
        2 -> add_ship(hang_doi, input("Mã tàu: "), input("Số container: ")); in "Đã thêm <mã>"
        3 -> in hai dòng menu phụ; lua = input("Chọn giải pháp (1-2): "); choose(lua)  # báo lỗi nếu sai
             giai_phap = lua.strip(); in "Đang dùng giải pháp <giai_phap>"
        4 -> so_gio = check_hours(input("Số giờ cho phép: "))
             (toc_do, lan) = choose(giai_phap)(hang_doi, so_gio)
             in từng tàu với ceil(container / toc_do); in "Tốc độ nhỏ nhất: …, tổng h/T giờ"; in "Giải pháp <g>: <lan> lần kiểm tra"
        5 -> in tiêu đề và từng dòng của benchmark()
        6 -> in "Tạm biệt!"; dừng
        khác -> in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
    bắt ValueError as loi: in "Lỗi: " + str(loi)
```

Điểm thiết kế: `choose(giai_phap)` trả **hàm**, nên đổi giải pháp chỉ là đổi một biến chứa hàm — chức năng 4 không có nhánh `if giai_phap == "1"` nào, vì vậy hai giải pháp luôn được chạy qua cùng một đường và luôn cùng kết quả (bẫy 4).

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

Tốc độ `s` càng lớn thì mỗi tàu cần `ceil(container / s)` giờ càng ít, nên tổng giờ `hours_needed(ships, s)` **không tăng** theo `s`. Điều kiện "kịp trong `T` giờ" vì thế có dạng *sai, sai, …, sai, đúng, đúng, …* trên trục tốc độ, và tốc độ cần tìm là vị trí đầu tiên điều kiện đúng — đúng khuôn tìm kiếm nhị phân của Session 19. Bảng chạy thật trên hàng chờ mẫu (`340, 125, 610, 90, 455` container) cho thấy rõ:

| Tốc độ s | 1 | 50 | 89 | 90 | 91 | 100 | 200 | 305 | 610 | 1000 |
|---|---|---|---|---|---|---|---|---|---|---|
| hours_needed | 1620 | 35 | 21 | **20** | 19 | 19 | 11 | 8 | 5 | 5 |

Dãy 1620 → 35 → 21 → 20 → 19 → 19 → 11 → 8 → 5 → 5 không tăng. Với `T = 20`, ranh giới nằm giữa 89 (21 giờ, không kịp) và 90 (20 giờ, kịp): 90 là tốc độ nhỏ nhất — bẫy 1 được kiểm bằng chính hai con số này.

Đoạn tìm là `[1, max(container)]`: dưới 1 thì không có tốc độ nào (0 container/giờ không bốc được), còn tại `max(container)` mỗi tàu bốc xong trong đúng 1 giờ nên tổng bằng số tàu — luôn kịp nếu `T >= len(ships)`; đó cũng là nội dung bẫy 2. Vì vậy `check_feasible` chặn trước hai trường hợp không có đáp án: `Chưa có tàu nào` và `Không thể xong <n> tàu trong <T> giờ` (khi `T < n`), để vòng nhị phân không lặp vô hạn.

**Mã giả giải pháp 1** (vet cạn, đúng như bản đầu tiên của nhóm):

```text
check_feasible(ships, hours)
speed = 1 ; lan = 0
lặp vô hạn:
    lan += 1
    nếu hours_needed(ships, speed) <= hours: trả (speed, lan)
    speed += 1
```

**Mã giả giải pháp 2** (nhị phân trên đoạn tốc độ):

```text
check_feasible(ships, hours)
lo = 1 ; hi = max(container) ; best = hi ; lan = 0
khi lo <= hi:
    mid = (lo + hi) // 2 ; lan += 1
    nếu hours_needed(ships, mid) <= hours:   # mid kịp -> thử nhỏ hơn
        best = mid ; hi = mid - 1
    ngược lại:                               # mid không kịp -> phải lớn hơn
        lo = mid + 1
trả (best, lan)
```

Giải pháp 2 không gọi giải pháp 1 (đây là ràng buộc `kiem_tra.py` soi mã nguồn) và không dùng module `bisect` — vòng nhị phân tự viết.

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

**Câu bất biến**: sau mỗi vòng, mọi tốc độ `< lo` đều **không kịp**, mọi tốc độ `> hi` đều **kịp**, và `best` là tốc độ nhỏ nhất trong các tốc độ đã kiểm và kịp. Khi `lo > hi` thì mọi tốc độ đã được phủ kín nên `best` chính là tốc độ nhỏ nhất còn kịp.

Chạy tay với `T = 20` trên hàng chờ mẫu, `lo = 1`, `hi = 610` (cột giờ lấy từ `hours_needed` chạy thật):

| Vòng | lo | hi | mid | hours_needed(mid) | So với 20 | Quyết định |
|---|---|---|---|---|---|---|
| 1 | 1 | 610 | 305 | 8 | kịp | `best = 305`, `hi = 304` |
| 2 | 1 | 304 | 152 | 13 | kịp | `best = 152`, `hi = 151` |
| 3 | 1 | 151 | 76 | 24 | không kịp | `lo = 77` |
| 4 | 77 | 151 | 114 | 16 | kịp | `best = 114`, `hi = 113` |
| 5 | 77 | 113 | 95 | 19 | kịp | `best = 95`, `hi = 94` |
| 6 | 77 | 94 | 85 | 22 | không kịp | `lo = 86` |
| 7 | 86 | 94 | 90 | 20 | kịp | `best = 90`, `hi = 89` |
| 8 | 86 | 89 | 87 | 22 | không kịp | `lo = 88` |
| 9 | 88 | 89 | 88 | 21 | không kịp | `lo = 89` |
| 10 | 89 | 89 | 89 | 21 | không kịp | `lo = 90` |

`lo = 90 > hi = 89` → dừng, trả `(90, 10)`: khớp từng chữ màn hình mẫu `Giải pháp 2: 10 lần kiểm tra`. Vòng 7 đã ghi 90 nhưng vòng 8–10 vẫn tiếp tục chứng minh 87, 88, 89 đều không kịp — đó là khác biệt giữa "dừng ở lần đúng đầu tiên" và "đúng nhỏ nhất".

Số lần kiểm tra chỉ phụ thuộc độ dài đoạn, không phụ thuộc số tàu: đo với tàu một chiếc có `max` container khác nhau → `max = 5` mất 3 lần, `610` mất 10, `5000` mất 13, `500.000` mất 19; mỗi lần đoạn gấp đôi thì thêm đúng một lần kiểm tra (`bit_length` của `max`).

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (thử lần lượt) | Giải pháp 2 (nhị phân) |
|---|---|---|
| Tốc độ | O(n·s) — với 100.000 tàu và đáp án 1.250 phải gọi `hours_needed` **1.250 lần**, ước **≈ 11 giây** (một lần gọi đo được 9,0 ms) | O(n log C) — **13 lần** gọi, đo thật **0,120 s** cho 100.000 tàu |
| Bộ nhớ | O(1) thêm | O(1) thêm (chỉ `lo`, `hi`, `best`, bộ đếm) — như nhau |
| Độ dễ đọc | Rất dễ: đọc là hiểu ngay, không cần nghĩ về bất biến | Khó hơn: phải hiểu tính đơn điệu và reason cho `best = mid` rồi `hi = mid - 1` |
| Dễ bảo trì | Dễ nhưng mong manh về hiệu năng: thêm điều kiện chặn trên là hết chậm | Đòi hỏi điều kiện luôn đơn điệu; nếu sau này hàm giờ không đơn điệu thì kết quả sai im lặng |
| Phù hợp bối cảnh | Không dùng được cho cao điểm 100.000 tàu trong 3 giây | Đúng yêu cầu: điều độ viên cần kết quả ngay trước giờ tàu vào bến |

Phiên bản Python, máy đo: Python 3.14.10, 13th Gen Intel Core i5-13420H, Linux x86_64, 23 GB RAM. Output thật của chức năng 5 (`random.Random(20)`, số giờ `3n`, kết quả nhỏ nhất trong 5 lượt):

```text
n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2
100 | 8.1 | 0.1 | 894 | 13
200 | 16.7 | 0.2 | 934 | 12
400 | 33.9 | 0.4 | 962 | 12
```

Cột "kiểm tra" nói lên bản chất: giải pháp 1 cần đúng bằng giá trị tốc độ tìm được (894, 934, 962 lần), nên thời gian tăng theo cả `n` lẫn độ lớn đáp án; giải pháp 2 luôn ~12–13 lần vì đoạn tốc độ bị chặn bởi 5.000 container. Đo trực tiếp trên 2.000 tàu, số giờ 6.000: giải pháp 1 mất 0,165 s cho 962 lần kiểm tra, giải pháp 2 mất 0,0022 s cho 12 lần — **75 lần nhanh hơn** ở cùng đáp án 962. Trên 300 hàng chờ ngẫu nhiên, hai giải pháp cho cùng một tốc độ ở cả 300 bộ (bẫy 4).

Big-O với `n` tàu, `C` là số container lớn nhất của một tàu và `s` là tốc độ đáp án: giải pháp 1 là **O(n·s)**; giải pháp 2 là **O(n·log C)**. Vì `s` có thể tới hàng nghìn còn `log C ≈ 12`, chênh lệch là hằng số hàng trăm lần chứ không phải vài phần trăm.

## 6. Lựa chọn

Chọn **giải pháp 2 làm mặc định** — đúng như chương trình khởi tạo `giai_phap = "2"`: cao điểm cảng có hàng trăm nghìn container, điều độ viên cần bấm ra số trong tích tắc, và 0,120 s cho 100.000 tàu nằm trong ngưỡng 3 giây của bẫy 5. Giữ **giải pháp 1** trong menu vì ba lý do: nó là bản đối chứng để kiểm tra giải pháp 2 trên 300 bộ ngẫu nhiên, nó dễ đọc hơn khi cần giải thích kết quả cho tổ bốc xếp, và với hàng chờ nhỏ (vài tàu, tốc độ đáp án nhỏ) hai cách chênh lệch không đáng kể. Điều kiện để cách chọn này còn đúng: hàm số giờ phải đơn điệu theo tốc độ; nếu sau này thêm ràng buộc khiến `hours_needed` không còn đơn điệu (ví dụ cần cẩu chỉ hoạt động ở một số tốc độ nhất định) thì nhị phân mất căn cứ và phải quay về vet cạn hoặc đổi mô hình.

"""Tốc độ bốc dỡ nhỏ nhất ở cảng Gemadept: hai giải pháp cùng kết quả (thử lần lượt, tìm nhị phân trên đáp án), đo so sánh."""
import random
import timeit


def make_ships():
    """Có sẵn. Dữ liệu mẫu: các tàu chờ cập bến theo thứ tự, mỗi tàu là (mã tàu, số container)."""
    return [("GMD01", 340), ("GMD02", 125), ("GMD03", 610), ("GMD04", 90), ("GMD05", 455)]


def hours_needed(ships, speed):
    """Có sẵn. Tổng số giờ khi bốc dỡ speed container mỗi giờ: mỗi tàu cần ceil(container / speed) giờ, các tàu làm lần lượt."""
    return sum((count + speed - 1) // speed for _, count in ships)


def check_hours(text):
    """Có sẵn. Số giờ là số nguyên từ 1 đến 10000; trả int."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 10000:
        raise ValueError("Số giờ phải là số nguyên từ 1 đến 10000")
    return int(t)


def check_feasible(ships, hours):
    """Báo lỗi khi không có tàu, hoặc khi số giờ ít hơn số tàu (mỗi tàu cần ít nhất 1 giờ)."""
    if not ships:
        raise ValueError("Chưa có tàu nào")
    if hours < len(ships):
        raise ValueError("Không thể xong %d tàu trong %d giờ" % (len(ships), hours))


def min_speed_v1(ships, hours):
    """Giải pháp 1: thử speed = 1, 2, 3, ... đến khi kịp; trả (speed nhỏ nhất, số lần gọi hours_needed)."""
    check_feasible(ships, hours)
    speed = 1
    so_lan_kiem_tra = 0
    while True:
        so_lan_kiem_tra += 1
        if hours_needed(ships, speed) <= hours:
            return speed, so_lan_kiem_tra
        speed += 1


def min_speed_v2(ships, hours):
    """Giải pháp 2: cùng kết quả; tìm nhị phân trên đoạn tốc độ [1, số container lớn nhất của một tàu].

    Tốc độ càng lớn thì số giờ càng ít (đơn điệu), nên tìm vị trí đầu tiên "kịp". Trả (speed, số lần gọi hours_needed).
    """
    check_feasible(ships, hours)
    lo, hi = 1, max(count for _, count in ships)
    toc_do = hi
    so_lan_kiem_tra = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        so_lan_kiem_tra += 1
        if hours_needed(ships, mid) <= hours:
            toc_do = mid
            hi = mid - 1
        else:
            lo = mid + 1
    return toc_do, so_lan_kiem_tra


def choose(which):
    """Trả hàm của giải pháp which ("1" hoặc "2")."""
    lua_chon = which.strip()
    if lua_chon == "1":
        return min_speed_v1
    if lua_chon == "2":
        return min_speed_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_ship(ships, code, count_text):
    """Thêm tàu vào cuối hàng chờ: mã GMD + 2 chữ số không trùng, số container nguyên 1 đến 5000; trả mã."""
    ma = code.strip().upper()
    if len(ma) != 5 or not ma.startswith("GMD") or not ma[3:].isdecimal():
        raise ValueError("Mã tàu phải có dạng GMD và 2 chữ số")
    for tau in ships:
        if tau[0] == ma:
            raise ValueError("Mã tàu đã có: " + ma)
    so_container = count_text.strip()
    if not so_container.isdecimal() or not 1 <= int(so_container) <= 5000:
        raise ValueError("Số container phải là số nguyên từ 1 đến 5000")
    ships.append((ma, int(so_container)))
    return ma


def fake_ships(rng, count):
    """Có sẵn. count tàu giả, mỗi tàu 1 đến 5000 container."""
    return [("T%05d" % k, rng.randint(1, 5000)) for k in range(count)]


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, lần kiểm tra 1, lần kiểm tra 2); số giờ = 3n; hạt giống 20."""
    dong = []
    rng = random.Random(20)
    for n in sizes:
        hang_doi = fake_ships(rng, n)
        so_gio = 3 * n
        ms1 = timeit.timeit(lambda: min_speed_v1(hang_doi, so_gio), number=1) * 1000
        ms2 = timeit.timeit(lambda: min_speed_v2(hang_doi, so_gio), number=1) * 1000
        lan1 = min_speed_v1(hang_doi, so_gio)[1]
        lan2 = min_speed_v2(hang_doi, so_gio)[1]
        dong.append((n, round(ms1, 1), round(ms2, 1), lan1, lan2))
    return dong

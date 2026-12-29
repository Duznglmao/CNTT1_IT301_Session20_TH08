"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    hang_doi = make_ships()
    giai_phap = "2"
    while True:
        show_menu()
        try:
            lua_chon = input("Chọn chức năng (1-6): ")
        except EOFError:
            lua_chon = "6"
        try:
            if lua_chon == "1":
                for ma, so in hang_doi:
                    print("%s | %d container" % (ma, so))
            elif lua_chon == "2":
                ma = add_ship(hang_doi, input("Mã tàu: "), input("Số container: "))
                print("Đã thêm " + ma)
            elif lua_chon == "3":
                print("1. Thử lần lượt")
                print("2. Tìm nhị phân trên tốc độ")
                lua = input("Chọn giải pháp (1-2): ")
                choose(lua)
                giai_phap = lua.strip()
                print("Đang dùng giải pháp " + giai_phap)
            elif lua_chon == "4":
                so_gio = check_hours(input("Số giờ cho phép: "))
                toc_do, lan = choose(giai_phap)(hang_doi, so_gio)
                for ma, so in hang_doi:
                    print("%s | %d container | %d giờ" % (ma, so, (so + toc_do - 1) // toc_do))
                print("Tốc độ nhỏ nhất: %d container/giờ, tổng %d/%d giờ" % (toc_do, hours_needed(hang_doi, toc_do), so_gio))
                print("Giải pháp %s: %d lần kiểm tra" % (giai_phap, lan))
            elif lua_chon == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
                for dong in benchmark():
                    print("%d | %.1f | %.1f | %d | %d" % dong)
            elif lua_chon == "6":
                print("Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as loi:
            print("Lỗi: " + str(loi))


if __name__ == "__main__":
    main()

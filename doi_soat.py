"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    trip_order = []
    trip_set = set()

    for code in trips:
        normalized_code = normalize(code)
        if normalized_code not in trip_set:
            trip_set.add(normalized_code)
            trip_order.append(normalized_code)

    payment_order = []
    payment_counts = {}

    for code, amount in payments:
        normalized_code = normalize(code)
        if normalized_code not in payment_counts:
            payment_counts[normalized_code] = 1
            payment_order.append(normalized_code)
        else:
            payment_counts[normalized_code] += 1

    unpaid = [code for code in trip_order if code not in payment_counts]
    without_trip = [code for code in payment_order if code not in trip_set]
    duplicated = [code for code in payment_order if payment_counts[code] >= 2]

    return {
        "chua_thanh_toan": unpaid,
        "khong_co_chuyen": without_trip,
        "thanh_toan_trung": duplicated,
    }


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    unpaid = result["chua_thanh_toan"]
    without_trip = result["khong_co_chuyen"]
    duplicated = result["thanh_toan_trung"]

    return [
        f"Chưa thanh toán ({len(unpaid)}): {', '.join(unpaid) if unpaid else 'không có'}",
        f"Thanh toán không có chuyến ({len(without_trip)}): {', '.join(without_trip) if without_trip else 'không có'}",
        f"Thanh toán trùng ({len(duplicated)}): {', '.join(duplicated) if duplicated else 'không có'}",
    ]


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"]))
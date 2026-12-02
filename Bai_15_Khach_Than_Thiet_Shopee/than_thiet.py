"""Bao cao khach hang than thiet tren Shopee.

Hai cach giai khong sua danh sach dau vao va khong dung set/dict/collections.
"""


def loyal_customers(buyers, min_orders):
    """Cach 1: giu cach dem bang list.count, sau khi chuan hoa ma."""
    # Sap xep ban sao de moi ma chi can goi count() mot lan.
    normalized = sorted(buyer.strip().upper() for buyer in buyers)
    result = []
    previous = None
    for code in normalized:
        if code != previous:
            if normalized.count(code) >= min_orders:
                result.append(code)
            previous = code
    return result


def loyal_customers_fast(buyers, min_orders):
    """Cach 2: sap xep ma da chuan hoa, dem tung nhom lien tiep."""
    ordered = sorted(buyer.strip().upper() for buyer in buyers)
    result = []
    n = len(ordered)
    i = 0
    while i < n:
        code = ordered[i]
        j = i + 1
        while j < n and ordered[j] == code:
            j += 1
        if j - i >= min_orders:
            result.append(code)
        i = j
    return result


if __name__ == "__main__":
    cases = [
        (["KH01", "KH02", "KH01", "KH03", "KH01"], 2),
        (["KH01", "KH01"], 2),
        (["kh03 ", "KH03"], 2),
        (["KH09", "KH09", "KH02", "KH02"], 2),
        (["KH03", "KH01", "kh03 ", "KH02", " kh01", "KH03"], 2),
        (["KH01", "KH02"], 2),
        ([], 2),
        ([" kh02 ", "KH02", "Kh02", "KH01", "KH01"], 3),
        (["KH09", "KH02", "KH09", "KH02", "KH09", "KH02"], 2),
    ]
    print("Kiem chung cac bo du lieu sau khi sua:")
    for index, (buyers, threshold) in enumerate(cases, 1):
        slow = loyal_customers(buyers, threshold)
        fast = loyal_customers_fast(buyers, threshold)
        print(f"Bo {index}: {slow} | nhanh: {fast} | khop: {slow == fast}")

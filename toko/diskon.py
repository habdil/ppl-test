# toko/diskon.py
# Sistem kalkulasi diskon toko online
# Digunakan sebagai subject under test (SUT) di praktikum ini


class MemberLevel:
    REGULAR  = "REGULAR"
    SILVER   = "SILVER"
    GOLD     = "GOLD"
    PLATINUM = "PLATINUM"


def hitung_diskon(harga: float, member_level: str, kuantitas: int) -> float:
    """
    Hitung persentase diskon berdasarkan level member dan kuantitas.

    Rules:
    - Harga harus > 0, kuantitas harus >= 1
    - REGULAR : tidak ada diskon
    - SILVER  : diskon 5%, +5% jika beli >= 5 item
    - GOLD    : diskon 10%, +5% jika beli >= 5 item
    - PLATINUM: diskon 20%, +5% jika beli >= 10 item, max diskon 25%

    Returns: persentase diskon (0.0 – 25.0)
    Raises: ValueError jika input tidak valid
    """
    # Validasi input
    if harga <= 0:
        raise ValueError(f"Harga harus lebih dari 0, bukan {harga}")
    if kuantitas < 1:
        raise ValueError(f"Kuantitas minimal 1, bukan {kuantitas}")

    valid_levels = {MemberLevel.REGULAR, MemberLevel.SILVER,
                    MemberLevel.GOLD, MemberLevel.PLATINUM}
    if member_level not in valid_levels:
        raise ValueError(f"Member level tidak valid: {member_level}")

    # Kalkulasi diskon base
    if member_level == MemberLevel.REGULAR:
        diskon = 0.0

    elif member_level == MemberLevel.SILVER:
        diskon = 5.0
        if kuantitas >= 5:
            diskon += 5.0

    elif member_level == MemberLevel.GOLD:
        diskon = 10.0
        if kuantitas >= 5:
            diskon += 5.0

    else:  # PLATINUM
        diskon = 20.0
        if kuantitas >= 10:
            diskon += 5.0
        if diskon > 25.0:
            diskon = 25.0

    return diskon


def validasi_voucher(kode_voucher: str, total_belanja: float) -> dict:
    """
    Validasi kode voucher dan kembalikan detail voucher.

    Voucher yang valid:
    - HEMAT10  : diskon Rp 10.000, min belanja Rp 50.000
    - HEMAT25  : diskon Rp 25.000, min belanja Rp 100.000
    - GRATIS50 : diskon Rp 50.000, min belanja Rp 200.000

    Returns: dict {valid, pesan, nilai_diskon}
    """
    voucher_db = {
        "HEMAT10":  {"diskon": 10000,  "min_belanja": 50000},
        "HEMAT25":  {"diskon": 25000,  "min_belanja": 100000},
        "GRATIS50": {"diskon": 50000,  "min_belanja": 200000},
    }

    kode_upper = kode_voucher.upper().strip()

    if kode_upper not in voucher_db:
        return {"valid": False, "pesan": "Kode voucher tidak ditemukan", "nilai_diskon": 0}

    voucher = voucher_db[kode_upper]
    if total_belanja < voucher["min_belanja"]:
        return {
            "valid": False,
            "pesan": f"Minimum belanja Rp {voucher['min_belanja']:,}",
            "nilai_diskon": 0
        }

    return {"valid": True, "pesan": "Voucher berhasil diterapkan", "nilai_diskon": voucher["diskon"]}

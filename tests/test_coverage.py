import pytest
from toko.diskon import hitung_diskon, validasi_voucher, MemberLevel


# ── hitung_diskon: semua member level ──────────────────────────────────
@pytest.mark.parametrize("harga,level,qty,expected", [
    # REGULAR — diskon 0%
    (100000, MemberLevel.REGULAR,  1, 0.0),

    # SILVER — diskon 5%, tanpa bonus qty
    (100000, MemberLevel.SILVER,   1, 5.0),

    # SILVER — diskon 10%, dengan bonus qty >= 5
    (100000, MemberLevel.SILVER,   5, 10.0),

    # GOLD — diskon 10%, tanpa bonus qty
    (100000, MemberLevel.GOLD,     1, 10.0),

    # GOLD — diskon 15%, dengan bonus qty >= 5
    (100000, MemberLevel.GOLD,     5, 15.0),

    # PLATINUM — diskon 20%, tanpa bonus qty
    (100000, MemberLevel.PLATINUM, 1, 20.0),

    # PLATINUM — diskon 25%, dengan bonus qty >= 10
    (100000, MemberLevel.PLATINUM, 10, 25.0),
])
def test_hitung_diskon_statement(harga, level, qty, expected):
    """Memastikan semua statement di hitung_diskon tereksekusi."""
    assert hitung_diskon(harga, level, qty) == expected


# ── hitung_diskon: validasi input error ────────────────────────────────
def test_hitung_diskon_harga_nol():
    with pytest.raises(ValueError, match="Harga harus"):
        hitung_diskon(0, MemberLevel.REGULAR, 1)

def test_hitung_diskon_harga_negatif():
    with pytest.raises(ValueError):
        hitung_diskon(-100, MemberLevel.REGULAR, 1)

def test_hitung_diskon_qty_nol():
    with pytest.raises(ValueError, match="Kuantitas minimal"):
        hitung_diskon(100000, MemberLevel.REGULAR, 0)

def test_hitung_diskon_level_invalid():
    with pytest.raises(ValueError, match="tidak valid"):
        hitung_diskon(100000, "DIAMOND", 1)


# ── validasi_voucher: semua path ───────────────────────────────────────
def test_voucher_tidak_ditemukan():
    result = validasi_voucher("TIDAKADA", 100000)
    assert result["valid"] == False

def test_voucher_belanja_kurang():
    result = validasi_voucher("HEMAT10", 30000)  # min 50.000
    assert result["valid"] == False
    assert "50,000" in result["pesan"]

def test_voucher_valid():
    result = validasi_voucher("HEMAT10", 50000)
    assert result["valid"] == True
    assert result["nilai_diskon"] == 10000
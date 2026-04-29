# Laporan Praktikum — Test Coverage & Black Box Testing

> **Mata Kuliah:** Pengembangan Perangkat Lunak  
> **Topik:** Lab 01–03 · Setup, Studi Kasus, Statement Coverage  
> **Tools:** Python 3.12 · pytest · coverage.py · VSCode

---

## Lab 01 — Setup Environment

### Tujuan
Menyiapkan semua tools dan struktur proyek yang dibutuhkan untuk praktikum testing.

### Struktur Proyek

```
praktikum_testing/
├── .venv/                  # virtual environment (isolasi package Python)
├── toko/
│   ├── __init__.py         # tandai ini adalah Python package
│   └── diskon.py           # kode yang akan diuji (Subject Under Test)
├── tests/
│   ├── __init__.py
│   ├── test_coverage.py    # file test Lab A (Coverage)
│   └── test_blackbox.py    # file test Lab B (Black Box)
├── docs/
│   └── laporan-lab-01-03.md
├── pytest.ini              # konfigurasi pytest
└── requirements.txt        # daftar package yang diinstall
```

### Package yang Diinstall

| Package | Versi | Fungsi |
|---------|-------|--------|
| `pytest` | 9.0.3 | Framework untuk menulis dan menjalankan test |
| `pytest-cov` | 7.1.0 | Plugin pytest untuk mengukur coverage |
| `coverage` | 7.13.5 | Engine yang menghitung baris kode mana yang tersentuh test |

```bash
pip install pytest pytest-cov coverage
```

### Konfigurasi `pytest.ini`

```ini
[pytest]
testpaths = tests
addopts = --tb=short -v --cov=toko --cov-report=term-missing --cov-report=lcov
```

| Opsi | Penjelasan |
|------|-----------|
| `testpaths = tests` | pytest hanya mencari test di folder `tests/` |
| `--tb=short` | tampilkan traceback singkat saat test gagal |
| `-v` | mode verbose — tampilkan nama setiap test |
| `--cov=toko` | ukur coverage untuk modul `toko/` |
| `--cov-report=term-missing` | tampilkan baris yang belum ter-cover di terminal |
| `--cov-report=lcov` | buat file `coverage.lcov` untuk extension Coverage Gutters VSCode |

### Konfigurasi `.vscode/settings.json`

```json
{
  "python.testing.pytestEnabled": true,
  "python.testing.unittestEnabled": false,
  "python.testing.pytestArgs": ["tests"],
  "python.defaultInterpreterPath": "./.venv/Scripts/python",
  "coverage-gutters.coverageFileNames": ["lcov.info", "coverage.lcov"],
  "coverage-gutters.showLineCoverage": true,
  "coverage-gutters.showRulerCoverage": true
}
```

Konfigurasi ini mengaktifkan:
- Testing Panel VSCode (ikon flask di sidebar)
- Coverage Gutters — garis hijau/merah di gutter kiri editor menandai baris yang ter-cover atau tidak

### Checklist Tugas Lab 01

- [x] Python 3.12 terinstall dan terdeteksi di terminal
- [x] VSCode terbuka dengan folder `praktikum_testing`
- [x] 4 extension VSCode terinstall (Python, Test Explorer, Coverage Gutters, Error Lens)
- [x] Virtual environment `.venv` aktif
- [x] `pytest --collect-only` berjalan tanpa error (`collected 0 items` — normal, test masih kosong)
- [x] Testing panel (ikon flask) muncul di sidebar VSCode

---

## Lab 02 — Studi Kasus: Sistem Diskon Toko Online

### Tujuan
Memahami kode yang akan diuji (*Subject Under Test*) sebelum menulis test apapun.

### Fungsi 1: `hitung_diskon(harga, member_level, kuantitas)`

Menghitung persentase diskon berdasarkan level member dan jumlah item yang dibeli.

**Business Rules:**

| Level | Diskon Base | Bonus | Syarat Bonus | Maks Diskon |
|-------|-------------|-------|--------------|-------------|
| REGULAR | 0% | — | — | 0% |
| SILVER | 5% | +5% | qty ≥ 5 | 10% |
| GOLD | 10% | +5% | qty ≥ 5 | 15% |
| PLATINUM | 20% | +5% | qty ≥ 10 | 25% |

**Validasi input:**
- `harga` harus > 0 → lempar `ValueError`
- `kuantitas` minimal 1 → lempar `ValueError`
- `member_level` harus salah satu dari REGULAR/SILVER/GOLD/PLATINUM → lempar `ValueError`

**Return:** `float` — persentase diskon (0.0 – 25.0)

### Fungsi 2: `validasi_voucher(kode_voucher, total_belanja)`

Memvalidasi kode voucher dan mengembalikan detail voucher.

**Daftar Voucher:**

| Kode | Nilai Diskon | Minimum Belanja |
|------|-------------|-----------------|
| HEMAT10 | Rp 10.000 | Rp 50.000 |
| HEMAT25 | Rp 25.000 | Rp 100.000 |
| GRATIS50 | Rp 50.000 | Rp 200.000 |

**Return:** `dict` dengan struktur:
```python
{
    "valid": True/False,
    "pesan": "...",
    "nilai_diskon": 0 / 10000 / 25000 / 50000
}
```

### Bug Tersembunyi

> Di fungsi `hitung_diskon()`, terdapat baris:
> ```python
> if diskon > 25.0:
>     diskon = 25.0
> ```
> Baris cap ini **tidak pernah bisa True** karena nilai maksimum PLATINUM adalah 20 + 5 = 25, bukan lebih dari 25. Kondisi `diskon > 25.0` mustahil terpenuhi. Ini adalah *dead code* yang akan ditemukan di Lab Black Box.

---

## Lab 03 — Statement Coverage

### Tujuan
Memastikan setiap baris kode (*statement*) dieksekusi minimal satu kali oleh test suite.

### Konsep

```
Statement Coverage = (jumlah statement dieksekusi / total statement) × 100%
```

Target: **100% statement coverage** — setiap baris pernah dijalankan setidaknya satu kali.

**Mengapa penting?** Baris kode yang tidak pernah diuji bisa menyembunyikan bug. Jika sebuah baris tidak pernah dieksekusi saat testing, kita tidak tahu apakah baris itu benar atau salah.

### Test yang Ditulis

File: `tests/test_coverage.py`

#### Kelompok 1: Semua Member Level (7 test case)

Menggunakan `@pytest.mark.parametrize` — satu fungsi test dijalankan dengan banyak kombinasi data input.

```python
@pytest.mark.parametrize("harga,level,qty,expected", [
    (100000, MemberLevel.REGULAR,  1,  0.0),  # cover branch REGULAR
    (100000, MemberLevel.SILVER,   1,  5.0),  # cover SILVER tanpa bonus
    (100000, MemberLevel.SILVER,   5, 10.0),  # cover baris bonus SILVER
    (100000, MemberLevel.GOLD,     1, 10.0),  # cover GOLD tanpa bonus
    (100000, MemberLevel.GOLD,     5, 15.0),  # cover baris bonus GOLD
    (100000, MemberLevel.PLATINUM, 1, 20.0),  # cover PLATINUM tanpa bonus
    (100000, MemberLevel.PLATINUM,10, 25.0),  # cover baris bonus PLATINUM
])
def test_hitung_diskon_statement(harga, level, qty, expected):
    assert hitung_diskon(harga, level, qty) == expected
```

#### Kelompok 2: Validasi Error (4 test)

Menggunakan `pytest.raises()` untuk memastikan `ValueError` dilempar saat input tidak valid.

```python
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
```

#### Kelompok 3: Semua Path `validasi_voucher` (3 test)

```python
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
```

### Hasil Eksekusi

```
============================= test session starts =============================
collected 14 items

tests/test_coverage.py::test_hitung_diskon_statement[REGULAR-1]   PASSED
tests/test_coverage.py::test_hitung_diskon_statement[SILVER-1]    PASSED
tests/test_coverage.py::test_hitung_diskon_statement[SILVER-5]    PASSED
tests/test_coverage.py::test_hitung_diskon_statement[GOLD-1]      PASSED
tests/test_coverage.py::test_hitung_diskon_statement[GOLD-5]      PASSED
tests/test_coverage.py::test_hitung_diskon_statement[PLATINUM-1]  PASSED
tests/test_coverage.py::test_hitung_diskon_statement[PLATINUM-10] PASSED
tests/test_coverage.py::test_hitung_diskon_harga_nol              PASSED
tests/test_coverage.py::test_hitung_diskon_harga_negatif          PASSED
tests/test_coverage.py::test_hitung_diskon_qty_nol                PASSED
tests/test_coverage.py::test_hitung_diskon_level_invalid          PASSED
tests/test_coverage.py::test_voucher_tidak_ditemukan              PASSED
tests/test_coverage.py::test_voucher_belanja_kurang               PASSED
tests/test_coverage.py::test_voucher_valid                        PASSED

============================== 14 passed in 0.10s =============================

Name               Stmts   Miss  Cover   Missing
------------------------------------------------
toko\__init__.py       0      0   100%
toko\diskon.py        38      1    97%   57
------------------------------------------------
TOTAL                 38      1    97%
```

### Analisis Hasil

| Metrik | Nilai |
|--------|-------|
| Total test | 14 |
| Passed | 14 ✅ |
| Failed | 0 |
| Statement Coverage | 97% |
| Baris tidak ter-cover | Line 57 (`diskon = 25.0`) |

**Mengapa 97% bukan 100%?**

Line 57 adalah dead code — kondisi `if diskon > 25.0` tidak pernah True karena nilai maksimum PLATINUM hanya bisa mencapai tepat 25 (bukan lebih). Ini adalah **bug tersembunyi** yang ada di kode, bukan kekurangan test. Test kita sudah benar.

### Checklist Tugas Lab 03

- [x] Kode test disalin ke `tests/test_coverage.py`
- [x] `pytest` dijalankan dan 14 test passed
- [x] Coverage mencapai 97% (baris yang miss adalah dead code/bug)
- [x] Diidentifikasi: butuh **11 test case** untuk menyentuh semua statement yang reachable

---

## Ringkasan Lab 01–03

| Lab | Fokus | Output Utama |
|-----|-------|--------------|
| Lab 01 | Setup tools & struktur proyek | Environment siap, pytest berjalan |
| Lab 02 | Baca & pahami kode SUT | Memahami business rules & bug tersembunyi |
| Lab 03 | Statement Coverage | 14 test, 97% coverage |

**Pelajaran utama Lab 03:**
> Statement coverage 97% bukan berarti kode bebas bug. Line 57 yang tidak ter-cover justru menunjukkan ada logika yang salah di kode produksi, bukan di test-nya.

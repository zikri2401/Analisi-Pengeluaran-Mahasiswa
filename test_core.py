from collections.abc import Iterator
import pytest

from core import (
    Transaksi,
    analisis_pengeluaran,
    buat_dataframe_ringkasan,
    filter_kategori,
    filter_makanan,
    filter_transaksi,
    hapus_transaksi,
    hitung_per_kategori,
    hitung_persentase,
    hitung_total,
    normalisasi_transaksi,
    parse_nominal,
    stream_nominal,
)


# Skenario 1: Perhitungan total pengeluaran sesuai perhitungan manual
def test_1_perhitungan_total_pengeluaran():
    data = (
        Transaksi("2026-12-01", "Makanan", 20000, "Makan siang"),
        Transaksi("2026-12-01", "Transportasi", 15000, "Bensin"),
        Transaksi("2026-12-02", "Pendidikan", 10000, "Print"),
    )
    assert hitung_total(data) == 45000


# Skenario 2: Pengeluaran berdasarkan kategori dikelompokkan & dijumlahkan benar
def test_2_pengeluaran_berdasarkan_kategori():
    data = (
        Transaksi("2026-12-01", "makanan", 20000, "Sarapan"),
        Transaksi("2026-12-01", "makanan", 15000, "Makan malam"),
        Transaksi("2026-12-02", "transportasi", 10000, "Ojol"),
    )
    hasil = hitung_per_kategori(data)
    assert hasil == {"makanan": 35000, "transportasi": 10000}


# Skenario 3: Perhitungan persentase sesuai rumus matematis (Tabel 2 proposal)
def test_3_perhitungan_persentase():
    data = (
        Transaksi("2026-12-01", "Makanan", 20000),
        Transaksi("2026-12-01", "Transportasi", 15000),
        Transaksi("2026-12-02", "Pendidikan", 10000),
    )
    hasil = analisis_pengeluaran(data)
    assert hasil["total"] == 45000
    assert hasil["persentase"] == {
        "makanan": 44.44,
        "transportasi": 33.33,
        "pendidikan": 22.22,
    }


# Skenario 4: Nominal negatif, nol, atau kategori kosong berhasil disaring
def test_4_nominal_negatif_atau_nol():
    data = (
        Transaksi("2026-12-01", "Makanan", 20000),
        Transaksi("2026-12-01", "Makanan", 0),
        Transaksi("2026-12-01", "Transportasi", -10000),
        Transaksi("2026-12-01", "   ", 15000),
    )
    hasil = analisis_pengeluaran(data)
    assert hasil["jumlah_transaksi"] == 1
    assert hasil["total"] == 20000


# Skenario 5: Data transaksi kosong menghasilkan Rp0 dan 0% tanpa ZeroDivisionError
def test_5_data_transaksi_kosong():
    hasil = analisis_pengeluaran(())
    assert hasil["jumlah_transaksi"] == 0
    assert hasil["total"] == 0
    assert hasil["total_kategori"] == {}
    assert hasil["persentase"] == {}
    assert hitung_persentase({"makanan": 0}, 0) == {"makanan": 0.0}


# Skenario 6: Pengujian konsistensi (input sama -> output selalu sama)
def test_6_konsistensi_referential_transparency():
    data = (
        Transaksi("2026-12-01", "Makanan", 20000),
        Transaksi("2026-12-02", "Pendidikan", 10000),
    )
    assert analisis_pengeluaran(data) == analisis_pengeluaran(data)


# Skenario 7: Pengujian immutability (data transaksi asli tidak berubah)
def test_7_immutability():
    data_asli = (
        Transaksi(" 2026-12-01 ", " MAKAN ", 20000, " Siang "),
        Transaksi("2026-12-02", "Transportasi", -5000, "Invalid"),
    )
    salinan_awal = tuple(data_asli)
    _ = analisis_pengeluaran(data_asli)

    assert data_asli == salinan_awal
    assert data_asli[0].kategori == " MAKAN "
    assert len(data_asli) == 2


# Skenario 8: Pengujian currying, partial application, dan rekursi
def test_8_currying_partial_dan_rekursi():
    data_bersih = tuple(
        map(
            normalisasi_transaksi,
            (
                Transaksi("2026-12-01", "Makan", 20000),
                Transaksi("2026-12-02", "Transportasi", 15000),
                Transaksi("2026-12-03", "Makanan", 10000),
            ),
        )
    )
    # Currying
    saring_makan = filter_kategori("makanan")
    assert len(saring_makan(data_bersih)) == 2

    # Partial application
    assert filter_makanan(data_bersih) == saring_makan(data_bersih)

    # Rekursi
    assert hitung_per_kategori(data_bersih) == {"makanan": 30000, "transportasi": 15000}


# Skenario 9: Pengujian lazy evaluation (iterator & generator dievaluasi saat dibutuhkan)
def test_9_lazy_evaluation():
    data = (
        Transaksi("2026-12-01", "Makanan", 20000),
        Transaksi("2026-12-02", "Transportasi", -5000),
        Transaksi("2026-12-03", "Pendidikan", 10000),
    )
    hasil_filter = filter_transaksi(data)
    assert isinstance(hasil_filter, Iterator)
    assert next(hasil_filter).nominal == 20000
    assert next(hasil_filter).nominal == 10000

    gen_nominal = stream_nominal(data)
    assert isinstance(gen_nominal, Iterator)
    assert next(gen_nominal) == 20000


# Skenario 10: Pengujian DataFrame (list comprehension) & exception handling
def test_10_dataframe_dan_exception_handling():
    data = (
        Transaksi("2026-12-01", "Makanan", 20000),
        Transaksi("2026-12-02", "Transportasi", 15000),
    )
    df = buat_dataframe_ringkasan(analisis_pengeluaran(data))
    assert list(df.columns) == ["Kategori", "Nominal", "Persentase (%)"]
    assert len(df) == 2

    assert parse_nominal("25000") == 25000
    with pytest.raises(ValueError):
        parse_nominal("dua puluh ribu")
    with pytest.raises(ValueError):
        parse_nominal("-5000")


# Skenario 11: Pengujian hapus transaksi (immutability & exception handling)
def test_11_hapus_transaksi():
    data_asli = (
        Transaksi("2026-12-01", "Makanan", 20000, "Sarapan"),
        Transaksi("2026-12-02", "Transportasi", 15000, "Bensin"),
        Transaksi("2026-12-03", "Pendidikan", 10000, "Print"),
    )
    hasil = hapus_transaksi(data_asli, 2)

    assert len(hasil) == 2
    assert hasil[0].kategori == "Makanan"
    assert hasil[1].kategori == "Pendidikan"
    assert len(data_asli) == 3  # Data asli tetap utuh

    with pytest.raises(ValueError):
        hapus_transaksi(data_asli, "abc")
    with pytest.raises(IndexError):
        hapus_transaksi(data_asli, 99)
    with pytest.raises(IndexError):
        hapus_transaksi((), 1)
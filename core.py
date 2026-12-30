from functools import partial, reduce, wraps
from typing import NamedTuple
import pandas as pd

KATEGORI_VALID = (
    "makanan",
    "transportasi",
    "pendidikan",
    "tempat tinggal",
    "hiburan",
    "lainnya",
)

ALIAS_KATEGORI = {
    "makan": "makanan",
    "makanan dan minuman": "makanan",
    "makan & minum": "makanan",
    "tempat_tinggal": "tempat tinggal",
    "kos": "tempat tinggal",
}


# Struktur data immutable berbasis tuple (4 atribut sesuai Bab 1.3)
class Transaksi(NamedTuple):
    tanggal: str
    kategori: str
    nominal: int
    keterangan: str = ""


# Decorator (Pure): memastikan input koleksi selalu berupa tuple immutable
def pastikan_tuple(func):
    @wraps(func)
    def wrapper(data_transaksi, *args, **kwargs):
        return func(tuple(data_transaksi), *args, **kwargs)

    return wrapper


def normalisasi_nama_kategori(kategori):
    teks = str(kategori).strip().lower()
    dipetakan = ALIAS_KATEGORI.get(teks, teks)
    return dipetakan if dipetakan in KATEGORI_VALID else "lainnya"


# 1. Pure Function: memeriksa validitas transaksi
def transaksi_valid(transaksi):
    if not isinstance(transaksi, Transaksi):
        return False
    kategori_ok = isinstance(transaksi.kategori, str) and transaksi.kategori.strip() != ""
    nominal_ok = (
        isinstance(transaksi.nominal, int)
        and not isinstance(transaksi.nominal, bool)
        and transaksi.nominal > 0
    )
    tanggal_ok = isinstance(transaksi.tanggal, str)
    return kategori_ok and nominal_ok and tanggal_ok


# 2. Higher-Order Function & Lazy Evaluation: menyaring transaksi valid (iterator)
def filter_transaksi(data_transaksi):
    return filter(transaksi_valid, data_transaksi)


# 3. Map & Immutability: menyeragamkan format satu transaksi tanpa mengubah data asli
def normalisasi_transaksi(transaksi):
    return Transaksi(
        tanggal=transaksi.tanggal.strip(),
        kategori=normalisasi_nama_kategori(transaksi.kategori),
        nominal=transaksi.nominal,
        keterangan=transaksi.keterangan.strip(),
    )


# Generator Function (yield): mengalirkan nominal satu per satu (hemat memori)
def stream_nominal(data_transaksi):
    for transaksi in data_transaksi:
        yield transaksi.nominal


# 4. Reduce, Lambda, Generator Expression & Pure Function: menghitung total pengeluaran
def hitung_total(data_transaksi):
    nominal_gen = (n for n in stream_nominal(data_transaksi))
    return reduce(lambda acc, x: acc + x, nominal_gen, 0)


# 5a. Currying & Higher-Order Function: menyaring berdasarkan kategori tertentu
def filter_kategori(kategori_target):
    target = normalisasi_nama_kategori(kategori_target)

    def saring(data_transaksi):
        return tuple(filter(lambda t: t.kategori == target, data_transaksi))

    return saring


# 5b. Partial Application (functools.partial): mengunci parameter kategori
def _saring_berdasarkan_kategori(kategori_target, data_transaksi):
    target = normalisasi_nama_kategori(kategori_target)
    return tuple(filter(lambda t: t.kategori == target, data_transaksi))


filter_makanan = partial(_saring_berdasarkan_kategori, "makanan")
filter_transportasi = partial(_saring_berdasarkan_kategori, "transportasi")


# 6. Decorator, Rekursi & Immutability: menghitung total pengeluaran setiap kategori
@pastikan_tuple
def hitung_per_kategori(data_transaksi):
    if not data_transaksi:
        return {}
    kepala = data_transaksi[0]
    sisa = hitung_per_kategori(data_transaksi[1:])
    kat = kepala.kategori
    return {**sisa, kat: sisa.get(kat, 0) + kepala.nominal}


# 7. Pure Function: menghitung persentase per kategori (aman dari pembagian nol)
def hitung_persentase(total_kategori, total_pengeluaran):
    if total_pengeluaran <= 0:
        return {kat: 0.0 for kat in total_kategori}
    return {
        kat: round((nominal / total_pengeluaran) * 100, 2)
        for kat, nominal in total_kategori.items()
    }


# 8. Function Composition: pipeline lengkap sesuai pseudocode Bab 3.3
def analisis_pengeluaran(data_transaksi):
    data_valid = filter_transaksi(data_transaksi)
    data_baru = tuple(map(normalisasi_transaksi, data_valid))
    total = hitung_total(data_baru)
    total_kategori = hitung_per_kategori(data_baru)
    persentase = hitung_persentase(total_kategori, total)

    return {
        "data_valid": data_baru,
        "jumlah_transaksi": len(data_baru),
        "total": total,
        "total_kategori": total_kategori,
        "persentase": persentase,
    }


# List Comprehension + Pandas DataFrame: menyiapkan tabel ringkasan untuk laporan & visualisasi
def buat_dataframe_ringkasan(hasil_analisis):
    baris = [
        {
            "Kategori": kat.title(),
            "Nominal": hasil_analisis["total_kategori"][kat],
            "Persentase (%)": hasil_analisis["persentase"][kat],
        }
        for kat in hasil_analisis["total_kategori"]
    ]
    return pd.DataFrame(baris, columns=["Kategori", "Nominal", "Persentase (%)"])


# Exception Handling: konversi aman input teks nominal menjadi bilangan bulat
def parse_nominal(teks_nominal):
    try:
        nilai = int(str(teks_nominal).strip())
        if nilai <= 0:
            raise ValueError("Nominal harus bilangan bulat positif.")
        return nilai
    except ValueError as err:
        raise ValueError(f"Input nominal tidak valid: {err}") from err


# Menghapus transaksi berdasarkan nomor urut (mulai dari 1) secara immutable
@pastikan_tuple
def hapus_transaksi(data_transaksi, nomor):
    if not data_transaksi:
        raise IndexError("Tidak ada transaksi untuk dihapus.")
    try:
        nomor_int = int(str(nomor).strip())
    except ValueError as err:
        raise ValueError("Nomor transaksi harus berupa angka bulat.") from err

    if nomor_int < 1 or nomor_int > len(data_transaksi):
        raise IndexError(
            f"Nomor transaksi tidak ditemukan (pilih 1 sampai {len(data_transaksi)})."
        )

    indeks_hapus = nomor_int - 1
    return tuple(
        transaksi
        for idx, transaksi in enumerate(data_transaksi)
        if idx != indeks_hapus
    )
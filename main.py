import matplotlib.pyplot as plt
import seaborn as sns

from core import (
    KATEGORI_VALID,
    Transaksi,
    analisis_pengeluaran,
    buat_dataframe_ringkasan,
    filter_kategori,
    hapus_transaksi,
    parse_nominal,
)

DATA_AWAL = (
    Transaksi("2026-12-01", "Makanan", 20000, "Nasi lalapan"),
    Transaksi("2026-12-01", "Transportasi", 15000, "Bensin motor"),
    Transaksi("2026-12-02", "Pendidikan", 10000, "Fotokopi modul"),
    Transaksi("2026-12-03", "Tempat Tinggal", 500000, "Bayar kos"),
    Transaksi("2026-12-04", "Hiburan", 35000, "Kopi & nongkrong"),
    Transaksi("2026-12-05", "Lainnya", 20000, "Pulsa/kuota"),
)


def tampilkan_transaksi(data):
    if not data:
        print("Belum ada transaksi.")
        return
    baris = [
        f"{idx}. [{t.tanggal}] {t.kategori.title():<15} Rp{t.nominal:>9,} - {t.keterangan}"
        for idx, t in enumerate(data, start=1)
    ]
    print("\n".join(baris))


def tampilkan_visualisasi(df):
    if df.empty:
        print("Tidak ada data valid untuk divisualisasikan.")
        return
    try:
        sns.set_theme(style="whitegrid")
        plt.figure(figsize=(8, 5))
        ax = sns.barplot(data=df, x="Kategori", y="Nominal", hue="Kategori", legend=False)
        ax.set_title("Distribusi Pengeluaran Mahasiswa per Kategori")
        ax.set_xlabel("Kategori Pengeluaran")
        ax.set_ylabel("Nominal (Rp)")
        plt.xticks(rotation=20)
        plt.tight_layout()
        plt.show()
    except Exception as err:
        print(f"Gagal menampilkan grafik: {err}")


def jalankan_cli():
    data = DATA_AWAL

    while True:
        print("\n=== SISTEM ANALISIS PENGELUARAN MAHASISWA ===")
        print("1. Lihat Semua Transaksi")
        print("2. Tambah Transaksi")
        print("3. Hapus Transaksi")
        print("4. Filter Transaksi per Kategori (Currying)")
        print("5. Ringkasan Analisis & Tabel DataFrame")
        print("6. Visualisasi Grafik Pengeluaran")
        print("0. Keluar")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tampilkan_transaksi(data)

        elif pilihan == "2":
            tanggal = input("Tanggal (YYYY-MM-DD): ").strip()
            print("Pilihan kategori:", ", ".join(KATEGORI_VALID))
            kategori = input("Kategori: ").strip()
            try:
                nominal = parse_nominal(input("Nominal (Rp): "))
            except ValueError as err:
                print(err)
                continue
            keterangan = input("Keterangan: ").strip()
            transaksi_baru = Transaksi(tanggal, kategori, nominal, keterangan)
            data = data + (transaksi_baru,)  # Membuat tuple baru (immutable)
            print("Transaksi berhasil ditambahkan.")

        elif pilihan == "3":
            if not data:
                print("Belum ada transaksi untuk dihapus.")
                continue
            tampilkan_transaksi(data)
            nomor = input("Nomor transaksi yang dihapus (0 untuk batal): ").strip()
            if nomor == "0":
                print("Penghapusan dibatalkan.")
                continue
            try:
                data = hapus_transaksi(data, nomor)  # Tuple baru (immutable)
                print(f"Transaksi nomor {nomor} berhasil dihapus.")
            except (ValueError, IndexError) as err:
                print(err)

        elif pilihan == "4":
            print("Pilihan kategori:", ", ".join(KATEGORI_VALID))
            target = input("Masukkan kategori: ").strip()
            hasil_analisis = analisis_pengeluaran(data)
            saring_kat = filter_kategori(target)
            tampilkan_transaksi(saring_kat(hasil_analisis["data_valid"]))

        elif pilihan == "5":
            hasil = analisis_pengeluaran(data)
            df = buat_dataframe_ringkasan(hasil)
            print(f"\nJumlah Transaksi Valid : {hasil['jumlah_transaksi']}")
            print(f"Total Pengeluaran      : Rp{hasil['total']:,}\n")
            print(df.to_string(index=False))

        elif pilihan == "6":
            hasil = analisis_pengeluaran(data)
            df = buat_dataframe_ringkasan(hasil)
            tampilkan_visualisasi(df)

        elif pilihan == "0":
            print("Program selesai.")
            break
        else:
            print("Pilihan tidak dikenali.")


if __name__ == "__main__":
    jalankan_cli()
"""
main.py — Program Utama CLI Menghitung Hilal
=============================================
Antarmuka command-line untuk menghitung visibilitas hilal (bulan sabit baru)
dalam penentuan awal bulan Hijriah.

Penggunaan:
    python main.py

Fitur:
    - Pilih lokasi dari daftar kota atau input manual
    - Input tanggal perhitungan
    - Tampilkan hasil perhitungan astronomi
    - Evaluasi berdasarkan 6 kriteria visibilitas
"""

import sys
from datetime import datetime

from hilal_core import HilalCalculator, format_derajat
from kriteria import evaluasi_semua
from lokasi import KOTA_INDONESIA, get_kota, daftar_kota


# =============================================================================
# Fungsi Tampilan
# =============================================================================

def cetak_header():
    """Cetak header program."""
    print()
    print("=" * 65)
    print("  🌙  MENGHITUNG HILAL — Program Astronomi Islam  🌙")
    print("=" * 65)
    print("  Perhitungan visibilitas hilal untuk penentuan awal")
    print("  bulan Hijriah menggunakan data ephemeris NASA JPL DE421")
    print("=" * 65)
    print()


def cetak_garis(karakter="─", panjang=65):
    """Cetak garis pemisah."""
    print(karakter * panjang)


def cetak_judul(teks):
    """Cetak judul section."""
    print()
    cetak_garis("═")
    print(f"  {teks}")
    cetak_garis("═")


def cetak_baris(label, nilai, lebar_label=30):
    """Cetak baris data dengan format rapi."""
    print(f"  {label:<{lebar_label}} : {nilai}")


# =============================================================================
# Menu Pilih Lokasi
# =============================================================================

def pilih_lokasi():
    """
    Menu interaktif untuk memilih lokasi pengamatan.

    Returns
    -------
    dict
        Data lokasi yang dipilih.
    """
    cetak_judul("📍 PILIH LOKASI PENGAMATAN")
    print()
    print("  [1] Pilih dari daftar kota")
    print("  [2] Input koordinat manual")
    print()

    pilihan = input("  Pilihan (1/2): ").strip()

    if pilihan == "2":
        # Input manual
        print()
        try:
            lat = float(input("  Latitude  (contoh: -6.2088) : "))
            lon = float(input("  Longitude (contoh: 106.8456): "))
            elevasi = float(input("  Elevasi meter (contoh: 8)  : ") or "0")
            zona = int(input("  Zona waktu UTC+ (7/8/9)    : ") or "7")
            nama = input("  Nama lokasi (opsional)     : ") or "Lokasi Manual"
        except ValueError:
            print("\n  ⚠ Input tidak valid! Menggunakan Jakarta sebagai default.")
            return get_kota("Jakarta")

        return {
            "nama": nama,
            "lat": lat,
            "lon": lon,
            "elevasi": elevasi,
            "zona_waktu": zona,
            "provinsi": "-",
        }

    else:
        # Daftar kota
        print()
        kota_list = list(KOTA_INDONESIA.keys())

        # Kelompokkan berdasarkan zona waktu
        wib = [(i, k) for i, k in enumerate(kota_list) if KOTA_INDONESIA[k]["zona_waktu"] == 7]
        wita = [(i, k) for i, k in enumerate(kota_list) if KOTA_INDONESIA[k]["zona_waktu"] == 8]
        wit = [(i, k) for i, k in enumerate(kota_list) if KOTA_INDONESIA[k]["zona_waktu"] == 9]
        lainnya = [(i, k) for i, k in enumerate(kota_list) if KOTA_INDONESIA[k]["zona_waktu"] not in (7, 8, 9)]

        print("  ── WIB (UTC+7) ──────────────────────────────")
        for i, k in wib:
            data = KOTA_INDONESIA[k]
            print(f"  [{i+1:2d}] {k:<18s} ({data['lat']:+8.4f}, {data['lon']:+9.4f})")

        print("  ── WITA (UTC+8) ─────────────────────────────")
        for i, k in wita:
            data = KOTA_INDONESIA[k]
            print(f"  [{i+1:2d}] {k:<18s} ({data['lat']:+8.4f}, {data['lon']:+9.4f})")

        print("  ── WIT (UTC+9) ──────────────────────────────")
        for i, k in wit:
            data = KOTA_INDONESIA[k]
            print(f"  [{i+1:2d}] {k:<18s} ({data['lat']:+8.4f}, {data['lon']:+9.4f})")

        if lainnya:
            print("  ── Lainnya ──────────────────────────────────")
            for i, k in lainnya:
                data = KOTA_INDONESIA[k]
                print(f"  [{i+1:2d}] {k:<18s} ({data['lat']:+8.4f}, {data['lon']:+9.4f})")

        print()
        try:
            idx = int(input(f"  Pilih nomor kota (1-{len(kota_list)}): ")) - 1
            if 0 <= idx < len(kota_list):
                kota_terpilih = kota_list[idx]
                data = KOTA_INDONESIA[kota_terpilih]
                return {**data, "nama": kota_terpilih}
            else:
                print("  ⚠ Nomor tidak valid! Menggunakan Jakarta.")
                return get_kota("Jakarta")
        except ValueError:
            print("  ⚠ Input tidak valid! Menggunakan Jakarta.")
            return get_kota("Jakarta")


# =============================================================================
# Input Tanggal
# =============================================================================

def input_tanggal():
    """
    Input tanggal perhitungan.

    Returns
    -------
    str
        Tanggal dalam format YYYY-MM-DD.
    """
    cetak_judul("📅 INPUT TANGGAL PERHITUNGAN")
    print()
    print("  Masukkan tanggal Masehi untuk menghitung visibilitas hilal.")
    print("  Format: YYYY-MM-DD (contoh: 2026-03-29)")
    print()

    tanggal_str = input("  Tanggal: ").strip()

    try:
        # Validasi format
        datetime.strptime(tanggal_str, "%Y-%m-%d")
        return tanggal_str
    except ValueError:
        print("  ⚠ Format tidak valid! Menggunakan tanggal hari ini.")
        return datetime.now().strftime("%Y-%m-%d")


# =============================================================================
# Tampilkan Hasil
# =============================================================================

def tampilkan_hasil(data, lokasi_info):
    """
    Tampilkan seluruh hasil perhitungan dalam format tabel.

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()
    lokasi_info : dict
        Informasi lokasi pengamatan.
    """
    if "error" in data:
        print(f"\n  ⚠ Error: {data['error']}")
        return

    # === Header Hasil ===
    cetak_judul("🌙 HASIL PERHITUNGAN HILAL")

    # === Informasi Lokasi ===
    print("\n  📍 LOKASI PENGAMATAN")
    cetak_garis("─")
    cetak_baris("Lokasi", f"{lokasi_info['nama']} ({lokasi_info.get('provinsi', '-')})")
    cetak_baris("Koordinat", f"{lokasi_info['lat']:+.4f}°, {lokasi_info['lon']:+.4f}°")
    cetak_baris("Elevasi", f"{lokasi_info.get('elevasi', 0)} m dpl")
    cetak_baris("Tanggal", data["tanggal"])
    cetak_baris("Zona Waktu", data["zona_waktu"])

    # === Waktu Penting ===
    print("\n  ⏰ WAKTU PENTING")
    cetak_garis("─")
    cetak_baris("Ijtima' (Konjungsi)", f"{data['ijtima']} {data['zona_waktu']}")
    cetak_baris("Matahari Terbenam", f"{data['sunset']} {data['zona_waktu']}")
    cetak_baris("Bulan Terbenam", f"{data['moonset']} {data['zona_waktu']}")
    cetak_baris("Umur Bulan (saat sunset)", data["umur_bulan_str"])
    cetak_baris("Moonset Lag", data["moonset_lag_str"])

    # === Posisi Matahari ===
    print("\n  ☀️  POSISI MATAHARI (saat sunset)")
    cetak_garis("─")
    cetak_baris("Altitude", format_derajat(data["sun_alt"]))
    cetak_baris("Azimuth", format_derajat(data["sun_az"]))
    cetak_baris("Jarak", f"{data['sun_dist_au']:.6f} AU")

    # === Posisi Bulan ===
    print("\n  🌙 POSISI BULAN (saat sunset)")
    cetak_garis("─")
    cetak_baris("Altitude", format_derajat(data["moon_alt"]))
    cetak_baris("Azimuth", format_derajat(data["moon_az"]))
    cetak_baris("Jarak", f"{data['moon_dist_km']:.2f} km")

    # === Parameter Visibilitas ===
    print("\n  🔭 PARAMETER VISIBILITAS")
    cetak_garis("─")
    cetak_baris("Elongasi (Bulan-Matahari)", format_derajat(data["elongasi"]))
    cetak_baris("Selisih Azimuth (DAZ)", format_derajat(data["daz"]))
    cetak_baris("Iluminasi Bulan", f"{data['iluminasi']:.4f}%")
    cetak_baris("Lebar Sabit (W')", f"{data['lebar_sabit']:.4f} arcmin")


def tampilkan_kriteria(data):
    """
    Tampilkan evaluasi visibilitas berdasarkan semua kriteria.

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()
    """
    cetak_judul("📋 EVALUASI KRITERIA VISIBILITAS")

    hasil_kriteria = evaluasi_semua(data)

    for i, kriteria in enumerate(hasil_kriteria, 1):
        print()
        simbol = "✅" if kriteria["lolos"] else "❌"
        print(f"  {simbol} [{i}] {kriteria['nama']}")
        cetak_garis("─")
        print(f"  Hasil: {kriteria['kategori']}")
        for d in kriteria["detail"]:
            print(f"    • {d}")
        print(f"  📝 {kriteria['penjelasan']}")

    # === Ringkasan ===
    print()
    cetak_garis("═")
    print("  📊 RINGKASAN")
    cetak_garis("═")

    lolos_count = sum(1 for k in hasil_kriteria if k["lolos"])
    total = len(hasil_kriteria)
    print(f"  Kriteria terpenuhi: {lolos_count}/{total}")

    # Cek Neo-MABIMS (standar resmi Indonesia)
    neo_mabims = hasil_kriteria[0]
    print()
    if neo_mabims["lolos"]:
        print("  🌙 KESIMPULAN (Standar Neo-MABIMS Indonesia):")
        print("  ✅ Hilal MEMENUHI kriteria. Awal bulan baru dapat ditetapkan.")
    else:
        print("  🌙 KESIMPULAN (Standar Neo-MABIMS Indonesia):")
        print("  ❌ Hilal TIDAK MEMENUHI kriteria. Istikmal (genapkan 30 hari).")
    print()


# =============================================================================
# Main Program
# =============================================================================

def main():
    """Entry point program."""
    cetak_header()

    # Pilih lokasi
    lokasi = pilih_lokasi()

    # Input tanggal
    tanggal = input_tanggal()

    # Hitung
    cetak_judul("⏳ MENGHITUNG...")
    print()
    print(f"  Lokasi  : {lokasi['nama']}")
    print(f"  Tanggal : {tanggal}")
    print(f"  Koordinat: ({lokasi['lat']}, {lokasi['lon']})")
    print()
    print("  Mengunduh/memuat ephemeris NASA JPL DE421...")
    print("  Menghitung posisi Matahari dan Bulan...")
    print()

    try:
        calc = HilalCalculator(
            lat=lokasi["lat"],
            lon=lokasi["lon"],
            elevasi=lokasi.get("elevasi", 0),
            zona_waktu=lokasi.get("zona_waktu", 7),
            tanggal=tanggal,
        )

        data = calc.hitung_semua()

        # Tampilkan hasil
        tampilkan_hasil(data, lokasi)
        tampilkan_kriteria(data)

    except Exception as e:
        print(f"\n  ⚠ Terjadi kesalahan: {e}")
        import traceback
        traceback.print_exc()

    cetak_garis("═")
    print("  Program selesai. Wallahu a'lam.")
    cetak_garis("═")
    print()


if __name__ == "__main__":
    main()

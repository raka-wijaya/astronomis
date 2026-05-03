"""
lokasi.py — Data lokasi kota-kota di Indonesia
Berisi koordinat (latitude, longitude), elevasi, dan zona waktu.
Digunakan untuk perhitungan posisi Matahari dan Bulan secara toposentris.
"""

# Format: nama_kota: (latitude, longitude, elevasi_meter, zona_waktu_utc_offset)
KOTA_INDONESIA = {
    # ============ WIB (UTC+7) ============
    "Jakarta": {
        "lat": -6.2088,
        "lon": 106.8456,
        "elevasi": 8,
        "zona_waktu": 7,
        "provinsi": "DKI Jakarta",
    },
    "Bandung": {
        "lat": -6.9175,
        "lon": 107.6191,
        "elevasi": 768,
        "zona_waktu": 7,
        "provinsi": "Jawa Barat",
    },
    "Semarang": {
        "lat": -6.9666,
        "lon": 110.4196,
        "elevasi": 3,
        "zona_waktu": 7,
        "provinsi": "Jawa Tengah",
    },
    "Yogyakarta": {
        "lat": -7.7956,
        "lon": 110.3695,
        "elevasi": 113,
        "zona_waktu": 7,
        "provinsi": "DI Yogyakarta",
    },
    "Surabaya": {
        "lat": -7.2575,
        "lon": 112.7521,
        "elevasi": 5,
        "zona_waktu": 7,
        "provinsi": "Jawa Timur",
    },
    "Medan": {
        "lat": 3.5952,
        "lon": 98.6722,
        "elevasi": 26,
        "zona_waktu": 7,
        "provinsi": "Sumatera Utara",
    },
    "Palembang": {
        "lat": -2.9761,
        "lon": 104.7754,
        "elevasi": 8,
        "zona_waktu": 7,
        "provinsi": "Sumatera Selatan",
    },
    "Padang": {
        "lat": -0.9471,
        "lon": 100.4172,
        "elevasi": 5,
        "zona_waktu": 7,
        "provinsi": "Sumatera Barat",
    },
    "Bandar Lampung": {
        "lat": -5.3971,
        "lon": 105.2668,
        "elevasi": 96,
        "zona_waktu": 7,
        "provinsi": "Lampung",
    },
    "Serang": {
        "lat": -6.1103,
        "lon": 106.1640,
        "elevasi": 30,
        "zona_waktu": 7,
        "provinsi": "Banten",
    },

    # ============ WITA (UTC+8) ============
    "Makassar": {
        "lat": -5.1477,
        "lon": 119.4327,
        "elevasi": 5,
        "zona_waktu": 8,
        "provinsi": "Sulawesi Selatan",
    },
    "Denpasar": {
        "lat": -8.6705,
        "lon": 115.2126,
        "elevasi": 28,
        "zona_waktu": 8,
        "provinsi": "Bali",
    },
    "Mataram": {
        "lat": -8.5833,
        "lon": 116.1167,
        "elevasi": 16,
        "zona_waktu": 8,
        "provinsi": "Nusa Tenggara Barat",
    },
    "Pontianak": {
        "lat": -0.0226,
        "lon": 109.3425,
        "elevasi": 1,
        "zona_waktu": 7,  # Pontianak ikut WIB
        "provinsi": "Kalimantan Barat",
    },
    "Banjarmasin": {
        "lat": -3.3186,
        "lon": 114.5944,
        "elevasi": 0,
        "zona_waktu": 8,
        "provinsi": "Kalimantan Selatan",
    },
    "Balikpapan": {
        "lat": -1.2379,
        "lon": 116.8529,
        "elevasi": 3,
        "zona_waktu": 8,
        "provinsi": "Kalimantan Timur",
    },
    "Manado": {
        "lat": 1.4748,
        "lon": 124.8421,
        "elevasi": 5,
        "zona_waktu": 8,
        "provinsi": "Sulawesi Utara",
    },
    "Kupang": {
        "lat": -10.1772,
        "lon": 123.6070,
        "elevasi": 100,
        "zona_waktu": 8,
        "provinsi": "Nusa Tenggara Timur",
    },

    # ============ WIT (UTC+9) ============
    "Jayapura": {
        "lat": -2.5333,
        "lon": 140.7167,
        "elevasi": 2,
        "zona_waktu": 9,
        "provinsi": "Papua",
    },
    "Ambon": {
        "lat": -3.6554,
        "lon": 128.1908,
        "elevasi": 10,
        "zona_waktu": 9,
        "provinsi": "Maluku",
    },
    "Ternate": {
        "lat": 0.7833,
        "lon": 127.3667,
        "elevasi": 5,
        "zona_waktu": 9,
        "provinsi": "Maluku Utara",
    },

    # ============ Kota Penting Lainnya ============
    "Mekah": {
        "lat": 21.4225,
        "lon": 39.8262,
        "elevasi": 277,
        "zona_waktu": 3,
        "provinsi": "Arab Saudi",
    },
    "Madinah": {
        "lat": 24.4672,
        "lon": 39.6024,
        "elevasi": 603,
        "zona_waktu": 3,
        "provinsi": "Arab Saudi",
    },
}


def get_kota(nama_kota):
    """Ambil data kota berdasarkan nama. Case-insensitive."""
    for nama, data in KOTA_INDONESIA.items():
        if nama.lower() == nama_kota.lower():
            return {**data, "nama": nama}
    return None


def daftar_kota():
    """Tampilkan daftar semua kota yang tersedia."""
    kota_list = []
    for nama, data in KOTA_INDONESIA.items():
        kota_list.append({
            "nama": nama,
            "lat": data["lat"],
            "lon": data["lon"],
            "provinsi": data["provinsi"],
            "zona_waktu": f"UTC+{data['zona_waktu']}",
        })
    return kota_list


def cari_kota(keyword):
    """Cari kota berdasarkan keyword (nama atau provinsi)."""
    hasil = []
    keyword_lower = keyword.lower()
    for nama, data in KOTA_INDONESIA.items():
        if keyword_lower in nama.lower() or keyword_lower in data["provinsi"].lower():
            hasil.append({**data, "nama": nama})
    return hasil

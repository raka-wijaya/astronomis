"""
kriteria.py — Kriteria Visibilitas Hilal
==========================================
Modul ini mengimplementasikan berbagai kriteria yang digunakan untuk
menentukan apakah hilal (bulan sabit baru) dapat dilihat atau tidak.

Kriteria yang didukung:
1. Neo-MABIMS (2021) — Standar resmi Indonesia, Malaysia, Brunei, Singapura
2. MABIMS Lama (1992) — Kriteria "2-3-8"
3. Yallop (1997) — Berdasarkan q-value
4. Odeh (2006) — Perbaikan dari Yallop
5. Danjon Limit — Batas elongasi minimum
6. LAPAN/RHI — Kriteria Lembaga Antariksa Nasional
"""


# =============================================================================
# 1. KRITERIA NEO-MABIMS (2021)
# =============================================================================

def cek_neo_mabims(data):
    """
    Kriteria Neo-MABIMS (MABIMS Baru 2021).
    Syarat: Tinggi hilal ≥ 3° DAN elongasi ≥ 6.4°

    Digunakan secara resmi oleh:
    - Kementerian Agama RI
    - JAKIM Malaysia
    - MUIS Singapura
    - Brunei Darussalam

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    dict
        Hasil evaluasi dengan keys: lolos, kategori, penjelasan, detail
    """
    moon_alt = data.get("moon_alt", 0)
    elongasi = data.get("elongasi", 0)

    syarat_alt = moon_alt >= 3.0
    syarat_elong = elongasi >= 6.4

    lolos = syarat_alt and syarat_elong

    detail = []
    detail.append(f"Tinggi hilal: {moon_alt:.4f}° {'✓' if syarat_alt else '✗'} (syarat: ≥ 3°)")
    detail.append(f"Elongasi: {elongasi:.4f}° {'✓' if syarat_elong else '✗'} (syarat: ≥ 6.4°)")

    if lolos:
        kategori = "IMKAN AR-RUKYAT"
        penjelasan = "Hilal memenuhi kriteria Neo-MABIMS. Awal bulan baru dapat ditetapkan."
    else:
        kategori = "TIDAK MEMENUHI"
        penjelasan = "Hilal TIDAK memenuhi kriteria Neo-MABIMS."
        if not syarat_alt:
            penjelasan += f" Tinggi hilal ({moon_alt:.2f}°) kurang dari 3°."
        if not syarat_elong:
            penjelasan += f" Elongasi ({elongasi:.2f}°) kurang dari 6.4°."

    return {
        "nama": "Neo-MABIMS (2021)",
        "lolos": lolos,
        "kategori": kategori,
        "penjelasan": penjelasan,
        "detail": detail,
    }


# =============================================================================
# 2. KRITERIA MABIMS LAMA (1992)
# =============================================================================

def cek_mabims_lama(data):
    """
    Kriteria MABIMS Lama (1992-2021).
    Syarat: Tinggi hilal ≥ 2° DAN elongasi ≥ 3° DAN umur bulan ≥ 8 jam

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    dict
        Hasil evaluasi.
    """
    moon_alt = data.get("moon_alt", 0)
    elongasi = data.get("elongasi", 0)
    umur_bulan = data.get("umur_bulan_jam", 0) or 0

    syarat_alt = moon_alt >= 2.0
    syarat_elong = elongasi >= 3.0
    syarat_umur = umur_bulan >= 8.0

    lolos = syarat_alt and syarat_elong and syarat_umur

    detail = []
    detail.append(f"Tinggi hilal: {moon_alt:.4f}° {'✓' if syarat_alt else '✗'} (syarat: ≥ 2°)")
    detail.append(f"Elongasi: {elongasi:.4f}° {'✓' if syarat_elong else '✗'} (syarat: ≥ 3°)")
    detail.append(f"Umur bulan: {umur_bulan:.2f} jam {'✓' if syarat_umur else '✗'} (syarat: ≥ 8 jam)")

    if lolos:
        kategori = "IMKAN AR-RUKYAT"
        penjelasan = "Hilal memenuhi kriteria MABIMS Lama (2-3-8)."
    else:
        kategori = "TIDAK MEMENUHI"
        penjelasan = "Hilal TIDAK memenuhi kriteria MABIMS Lama."

    return {
        "nama": "MABIMS Lama (1992) — Kriteria 2-3-8",
        "lolos": lolos,
        "kategori": kategori,
        "penjelasan": penjelasan,
        "detail": detail,
    }


# =============================================================================
# 3. KRITERIA YALLOP (1997)
# =============================================================================

def cek_yallop(data):
    """
    Kriteria Yallop (1997).
    Berdasarkan q-value yang dihitung dari:
        q = (ARCV - (11.8371 - 6.3226*W' + 0.7319*W'^2 - 0.1018*W'^3)) / 10

    Dimana:
    - ARCV = altitude bulan saat sunset (arc of vision)
    - W' = lebar sabit toposentris (arcminutes)

    Kategori:
    - A (q ≥ +0.216): Mudah dilihat dengan mata telanjang
    - B (-0.014 ≤ q < +0.216): Bisa dilihat dalam kondisi sempurna
    - C (-0.160 ≤ q < -0.014): Perlu alat optik untuk menemukan hilal
    - D (-0.232 ≤ q < -0.160): Hanya bisa dilihat dengan alat optik
    - E (-0.293 ≤ q < -0.232): Di bawah limit Danjon, tidak mungkin terlihat
    - F (q < -0.293): Tidak mungkin terlihat

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    dict
        Hasil evaluasi dengan q-value dan kategori.
    """
    moon_alt = data.get("moon_alt", 0)
    lebar_sabit = data.get("lebar_sabit", 0)  # W' dalam arcminutes

    # Hitung q-value
    if lebar_sabit > 0:
        W = lebar_sabit
        ARCV = moon_alt
        q_ref = 11.8371 - 6.3226 * W + 0.7319 * W**2 - 0.1018 * W**3
        q = (ARCV - q_ref) / 10.0
    else:
        q = -999  # Tidak valid

    # Tentukan kategori
    if q >= 0.216:
        kategori = "A — Mudah dilihat mata telanjang"
        lolos = True
    elif q >= -0.014:
        kategori = "B — Bisa dilihat kondisi sempurna"
        lolos = True
    elif q >= -0.160:
        kategori = "C — Perlu alat optik untuk menemukan"
        lolos = False
    elif q >= -0.232:
        kategori = "D — Hanya bisa dilihat dengan teleskop"
        lolos = False
    elif q >= -0.293:
        kategori = "E — Di bawah limit Danjon"
        lolos = False
    else:
        kategori = "F — Tidak mungkin terlihat"
        lolos = False

    detail = [
        f"ARCV (altitude bulan): {moon_alt:.4f}°",
        f"W' (lebar sabit): {lebar_sabit:.4f} arcmin",
        f"q-value: {q:.4f}",
        f"Kategori: {kategori}",
    ]

    penjelasan = f"Kriteria Yallop: q = {q:.4f} → {kategori}"

    return {
        "nama": "Yallop (1997)",
        "lolos": lolos,
        "kategori": kategori,
        "penjelasan": penjelasan,
        "detail": detail,
        "q_value": q,
    }


# =============================================================================
# 4. KRITERIA ODEH (2006)
# =============================================================================

def cek_odeh(data):
    """
    Kriteria Odeh (2006) — Mohammad Odeh.
    Perbaikan dari Yallop menggunakan topocentric crescent width (W).
    
    V = ARCV - ( -0.1018*W^3 + 0.7319*W^2 - 6.3226*W + 7.1651 )

    Kategori:
    - Zone A (V ≥ +5.65): Hilal mudah terlihat mata telanjang
    - Zone B (2 ≤ V < 5.65): Terlihat dalam kondisi bersih
    - Zone C (-0.96 ≤ V < 2): Perlu alat optik
    - Zone D (V < -0.96): Tidak mungkin terlihat

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    dict
        Hasil evaluasi.
    """
    moon_alt = data.get("moon_alt", 0)
    lebar_sabit = data.get("lebar_sabit", 0)

    W = lebar_sabit
    ARCV = moon_alt

    if W > 0:
        V = ARCV - (-0.1018 * W**3 + 0.7319 * W**2 - 6.3226 * W + 7.1651)
    else:
        V = -999

    if V >= 5.65:
        kategori = "Zone A — Mudah terlihat mata telanjang"
        lolos = True
    elif V >= 2.0:
        kategori = "Zone B — Terlihat kondisi bersih"
        lolos = True
    elif V >= -0.96:
        kategori = "Zone C — Perlu alat optik"
        lolos = False
    else:
        kategori = "Zone D — Tidak mungkin terlihat"
        lolos = False

    detail = [
        f"ARCV (altitude bulan): {moon_alt:.4f}°",
        f"W (lebar sabit): {lebar_sabit:.4f} arcmin",
        f"V-value: {V:.4f}",
        f"Kategori: {kategori}",
    ]

    penjelasan = f"Kriteria Odeh: V = {V:.4f} → {kategori}"

    return {
        "nama": "Odeh (2006)",
        "lolos": lolos,
        "kategori": kategori,
        "penjelasan": penjelasan,
        "detail": detail,
        "v_value": V,
    }


# =============================================================================
# 5. LIMIT DANJON
# =============================================================================

def cek_danjon(data):
    """
    Limit Danjon — André Danjon (1936).
    Hilal tidak akan pernah terlihat jika elongasi < 7°.
    Ini adalah batas fisik berdasarkan hamburan cahaya di permukaan bulan.

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    dict
        Hasil evaluasi.
    """
    elongasi = data.get("elongasi", 0)

    lolos = elongasi >= 7.0

    detail = [
        f"Elongasi: {elongasi:.4f}° {'✓' if lolos else '✗'} (batas Danjon: ≥ 7°)",
    ]

    if lolos:
        kategori = "DI ATAS LIMIT"
        penjelasan = f"Elongasi ({elongasi:.2f}°) di atas limit Danjon (7°). Hilal secara fisik mungkin terlihat."
    else:
        kategori = "DI BAWAH LIMIT"
        penjelasan = f"Elongasi ({elongasi:.2f}°) di bawah limit Danjon (7°). Hilal secara fisik tidak mungkin terlihat."

    return {
        "nama": "Limit Danjon",
        "lolos": lolos,
        "kategori": kategori,
        "penjelasan": penjelasan,
        "detail": detail,
    }


# =============================================================================
# 6. KRITERIA WUJUDUL HILAL (Muhammadiyah)
# =============================================================================

def cek_wujudul_hilal(data):
    """
    Kriteria Wujudul Hilal — digunakan oleh Muhammadiyah.
    Syarat:
    1. Ijtima' telah terjadi sebelum sunset
    2. Bulan terbenam setelah Matahari (moonset > sunset)

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    dict
        Hasil evaluasi.
    """
    umur_bulan = data.get("umur_bulan_jam", None)
    moonset_lag = data.get("moonset_lag_menit", None)
    moon_alt = data.get("moon_alt", 0)

    # Syarat 1: Ijtima sudah terjadi (umur bulan > 0)
    syarat_ijtima = umur_bulan is not None and umur_bulan > 0
    # Syarat 2: Bulan masih di atas ufuk saat sunset (altitude > 0)
    syarat_ufuk = moon_alt > 0

    lolos = syarat_ijtima and syarat_ufuk

    detail = []
    detail.append(f"Ijtima' sebelum sunset: {'✓' if syarat_ijtima else '✗'}")
    if umur_bulan is not None:
        detail.append(f"Umur bulan: {umur_bulan:.2f} jam")
    detail.append(f"Bulan di atas ufuk: {'✓' if syarat_ufuk else '✗'} (altitude: {moon_alt:.4f}°)")

    if lolos:
        kategori = "WUJUDUL HILAL TERPENUHI"
        penjelasan = "Hilal sudah wujud (ada di atas ufuk setelah ijtima')."
    else:
        kategori = "TIDAK TERPENUHI"
        penjelasan = "Kriteria wujudul hilal tidak terpenuhi."
        if not syarat_ijtima:
            penjelasan += " Ijtima' belum terjadi sebelum sunset."
        if not syarat_ufuk:
            penjelasan += " Bulan sudah di bawah ufuk saat sunset."

    return {
        "nama": "Wujudul Hilal (Muhammadiyah)",
        "lolos": lolos,
        "kategori": kategori,
        "penjelasan": penjelasan,
        "detail": detail,
    }


# =============================================================================
# EVALUASI SEMUA KRITERIA
# =============================================================================

def evaluasi_semua(data):
    """
    Mengevaluasi data hilal terhadap semua kriteria yang tersedia.

    Parameters
    ----------
    data : dict
        Hasil dari HilalCalculator.hitung_semua()

    Returns
    -------
    list[dict]
        Daftar hasil evaluasi dari setiap kriteria.
    """
    return [
        cek_neo_mabims(data),
        cek_mabims_lama(data),
        cek_wujudul_hilal(data),
        cek_yallop(data),
        cek_odeh(data),
        cek_danjon(data),
    ]

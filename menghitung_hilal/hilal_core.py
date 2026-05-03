"""
hilal_core.py — Modul Inti Perhitungan Astronomi Hilal
======================================================
Menggunakan library Skyfield untuk perhitungan ephemeris presisi tinggi.
Menghitung posisi Matahari, Bulan, waktu sunset/moonset, konjungsi (ijtima'),
elongasi, iluminasi, dan parameter lainnya yang diperlukan untuk
menentukan visibilitas hilal (bulan sabit baru).

Referensi ephemeris: NASA JPL DE421
"""

import math
import os
from datetime import datetime, timedelta, timezone

import numpy as np
from skyfield.api import load, wgs84
from skyfield.almanac import find_discrete, risings_and_settings
from skyfield import almanac


# =============================================================================
# Kelas Utama: HilalCalculator
# =============================================================================

class HilalCalculator:
    """
    Kalkulator Hilal — menghitung semua parameter astronomi yang diperlukan
    untuk menentukan visibilitas hilal di lokasi dan tanggal tertentu.

    Parameters
    ----------
    lat : float
        Latitude pengamat (derajat, positif = utara)
    lon : float
        Longitude pengamat (derajat, positif = timur)
    elevasi : float
        Elevasi pengamat di atas permukaan laut (meter)
    zona_waktu : int
        Offset zona waktu dari UTC (misal: 7 untuk WIB)
    tanggal : str atau datetime
        Tanggal perhitungan (format: 'YYYY-MM-DD')
    """

    def __init__(self, lat, lon, elevasi=0, zona_waktu=7, tanggal=None):
        self.lat = lat
        self.lon = lon
        self.elevasi = elevasi
        self.zona_waktu = zona_waktu
        self.tz = timezone(timedelta(hours=zona_waktu))

        # Parse tanggal
        if tanggal is None:
            self.tanggal = datetime.now(self.tz).date()
        elif isinstance(tanggal, str):
            self.tanggal = datetime.strptime(tanggal, "%Y-%m-%d").date()
        elif isinstance(tanggal, datetime):
            self.tanggal = tanggal.date()
        else:
            self.tanggal = tanggal

        # Load ephemeris dan timescale
        # Simpan file ephemeris di direktori yang sama dengan script
        self._dir = os.path.dirname(os.path.abspath(__file__))
        self.eph = load(os.path.join(self._dir, 'de421.bsp'))
        self.ts = load.timescale()

        # Objek astronomi
        self.earth = self.eph['earth']
        self.sun = self.eph['sun']
        self.moon = self.eph['moon']

        # Observer toposentris
        self.lokasi = self.earth + wgs84.latlon(
            latitude_degrees=self.lat,
            longitude_degrees=self.lon,
            elevation_m=self.elevasi
        )

    # =========================================================================
    # Waktu Sunset (Matahari Terbenam)
    # =========================================================================

    def hitung_sunset(self):
        """
        Menghitung waktu Matahari terbenam pada tanggal yang ditentukan.

        Returns
        -------
        datetime atau None
            Waktu sunset dalam zona waktu lokal, atau None jika tidak ditemukan.
        """
        t0 = self.ts.utc(self.tanggal.year, self.tanggal.month, self.tanggal.day)
        t1 = self.ts.utc(self.tanggal.year, self.tanggal.month, self.tanggal.day + 1)

        f = risings_and_settings(self.eph, self.sun, wgs84.latlon(
            self.lat, self.lon, self.elevasi
        ))
        times, events = find_discrete(t0, t1, f)

        for t, event in zip(times, events):
            if event == 0:  # 0 = setting (terbenam)
                return t.utc_datetime().replace(tzinfo=timezone.utc).astimezone(self.tz)

        return None

    # =========================================================================
    # Waktu Moonset (Bulan Terbenam)
    # =========================================================================

    def hitung_moonset(self):
        """
        Menghitung waktu Bulan terbenam pada/setelah tanggal yang ditentukan.

        Returns
        -------
        datetime atau None
            Waktu moonset dalam zona waktu lokal.
        """
        # Cari moonset dari tengah hari hingga tengah hari berikutnya
        t0 = self.ts.utc(self.tanggal.year, self.tanggal.month, self.tanggal.day, 6)
        t1 = self.ts.utc(self.tanggal.year, self.tanggal.month, self.tanggal.day + 1, 6)

        f = risings_and_settings(self.eph, self.moon, wgs84.latlon(
            self.lat, self.lon, self.elevasi
        ))
        times, events = find_discrete(t0, t1, f)

        for t, event in zip(times, events):
            if event == 0:  # 0 = setting
                return t.utc_datetime().replace(tzinfo=timezone.utc).astimezone(self.tz)

        return None

    # =========================================================================
    # Waktu Ijtima' (Konjungsi Bulan-Matahari)
    # =========================================================================

    def hitung_ijtima(self):
        """
        Menghitung waktu ijtima' (konjungsi) terdekat sebelum tanggal yang ditentukan.
        Ijtima' adalah saat bujur ekliptika geosentris Bulan = Matahari.

        Returns
        -------
        datetime
            Waktu ijtima' dalam zona waktu lokal.
        """
        # Cari konjungsi dalam rentang 35 hari sebelum tanggal
        t0 = self.ts.utc(self.tanggal.year, self.tanggal.month, self.tanggal.day - 35)
        t1 = self.ts.utc(self.tanggal.year, self.tanggal.month, self.tanggal.day + 2)

        # Gunakan fase bulan dari almanac
        # Fase bulan: 0=New Moon, 1=First Quarter, 2=Full, 3=Last Quarter
        t_phases, y_phases = almanac.find_discrete(t0, t1, almanac.moon_phases(self.eph))

        # Cari New Moon (fase = 0) terdekat sebelum tanggal target
        ijtima_time = None
        target_utc = datetime(
            self.tanggal.year, self.tanggal.month, self.tanggal.day,
            23, 59, 59, tzinfo=timezone.utc
        )

        for t, phase in zip(t_phases, y_phases):
            if phase == 0:  # New Moon
                t_dt = t.utc_datetime().replace(tzinfo=timezone.utc)
                if t_dt <= target_utc + timedelta(hours=24):
                    ijtima_time = t

        if ijtima_time is not None:
            return ijtima_time.utc_datetime().replace(
                tzinfo=timezone.utc
            ).astimezone(self.tz)

        return None

    # =========================================================================
    # Posisi Bulan & Matahari saat Sunset
    # =========================================================================

    def hitung_posisi_saat_sunset(self, waktu_sunset=None):
        """
        Menghitung posisi (altitude, azimuth) Bulan dan Matahari saat sunset.

        Parameters
        ----------
        waktu_sunset : datetime, optional
            Waktu sunset. Jika None, akan dihitung otomatis.

        Returns
        -------
        dict
            Dictionary berisi altitude, azimuth, elongasi, dll.
        """
        if waktu_sunset is None:
            waktu_sunset = self.hitung_sunset()

        if waktu_sunset is None:
            return None

        # Konversi ke UTC untuk Skyfield
        utc_time = waktu_sunset.astimezone(timezone.utc)
        t = self.ts.utc(
            utc_time.year, utc_time.month, utc_time.day,
            utc_time.hour, utc_time.minute, utc_time.second
        )

        # Observasi dari lokasi pengamat
        observer = self.lokasi.at(t)

        # Posisi apparent (termasuk refraksi atmosfer)
        sun_apparent = observer.observe(self.sun).apparent()
        moon_apparent = observer.observe(self.moon).apparent()

        # Altitude & Azimuth
        sun_alt, sun_az, sun_dist = sun_apparent.altaz()
        moon_alt, moon_az, moon_dist = moon_apparent.altaz()

        # Elongasi (sudut pisah Bulan-Matahari)
        elongasi = moon_apparent.separation_from(sun_apparent)

        # Iluminasi Bulan
        iluminasi = self._hitung_iluminasi(elongasi.degrees)

        # Lebar sabit (crescent width) dalam arcminutes
        # Rumus: W = 15 * (1 - cos(elongasi)) (dalam arcminutes, approx)
        lebar_sabit = 15.0 * (1.0 - math.cos(math.radians(elongasi.degrees)))

        return {
            "sun_alt": sun_alt.degrees,
            "sun_az": sun_az.degrees,
            "moon_alt": moon_alt.degrees,
            "moon_az": moon_az.degrees,
            "elongasi": elongasi.degrees,
            "iluminasi": iluminasi,
            "lebar_sabit": lebar_sabit,  # arcminutes
            "sun_dist_au": sun_dist.au,
            "moon_dist_km": moon_dist.km,
            "daz": moon_az.degrees - sun_az.degrees,  # Selisih azimuth
        }

    # =========================================================================
    # Iluminasi Bulan
    # =========================================================================

    def _hitung_iluminasi(self, elongasi_deg):
        """
        Menghitung persentase iluminasi (bagian tersinari) Bulan
        berdasarkan elongasi.

        Parameters
        ----------
        elongasi_deg : float
            Elongasi dalam derajat.

        Returns
        -------
        float
            Persentase iluminasi (0-100).
        """
        # Rumus: iluminasi = (1 - cos(elongasi)) / 2 * 100
        return (1.0 - math.cos(math.radians(elongasi_deg))) / 2.0 * 100.0

    # =========================================================================
    # Hitung Semua Parameter
    # =========================================================================

    def hitung_semua(self):
        """
        Menghitung seluruh parameter astronomi yang diperlukan untuk
        mengevaluasi visibilitas hilal.

        Returns
        -------
        dict
            Dictionary lengkap berisi semua data perhitungan.
        """
        # Waktu-waktu penting
        sunset = self.hitung_sunset()
        moonset = self.hitung_moonset()
        ijtima = self.hitung_ijtima()

        if sunset is None:
            return {"error": "Tidak dapat menghitung waktu sunset untuk tanggal ini."}

        # Posisi saat sunset
        posisi = self.hitung_posisi_saat_sunset(sunset)
        if posisi is None:
            return {"error": "Tidak dapat menghitung posisi benda langit."}

        # Umur bulan (dari ijtima hingga sunset)
        umur_bulan_jam = None
        umur_bulan_str = "-"
        if ijtima is not None:
            delta = sunset - ijtima
            umur_bulan_jam = delta.total_seconds() / 3600.0
            jam = int(umur_bulan_jam)
            menit = int((umur_bulan_jam - jam) * 60)
            umur_bulan_str = f"{jam} jam {menit} menit"

        # Moonset lag (selisih moonset - sunset)
        moonset_lag_menit = None
        moonset_lag_str = "-"
        if moonset is not None and sunset is not None:
            delta = moonset - sunset
            moonset_lag_menit = delta.total_seconds() / 60.0
            if moonset_lag_menit > 0:
                menit = int(moonset_lag_menit)
                detik = int((moonset_lag_menit - menit) * 60)
                moonset_lag_str = f"{menit} menit {detik} detik"
            else:
                moonset_lag_str = f"Bulan sudah terbenam ({abs(int(moonset_lag_menit))} menit sebelum sunset)"

        # Format zona waktu
        zona_nama = {7: "WIB", 8: "WITA", 9: "WIT", 3: "AST"}.get(
            self.zona_waktu, f"UTC+{self.zona_waktu}"
        )

        # Susun hasil
        hasil = {
            # Informasi lokasi & waktu
            "tanggal": self.tanggal.strftime("%Y-%m-%d"),
            "latitude": self.lat,
            "longitude": self.lon,
            "elevasi": self.elevasi,
            "zona_waktu": zona_nama,

            # Waktu penting
            "sunset": sunset.strftime("%H:%M:%S") if sunset else "-",
            "sunset_dt": sunset,
            "moonset": moonset.strftime("%H:%M:%S") if moonset else "-",
            "moonset_dt": moonset,
            "ijtima": ijtima.strftime("%Y-%m-%d %H:%M:%S") if ijtima else "-",
            "ijtima_dt": ijtima,

            # Umur bulan
            "umur_bulan_jam": umur_bulan_jam,
            "umur_bulan_str": umur_bulan_str,

            # Moonset lag
            "moonset_lag_menit": moonset_lag_menit,
            "moonset_lag_str": moonset_lag_str,

            # Posisi Matahari
            "sun_alt": posisi["sun_alt"],
            "sun_az": posisi["sun_az"],

            # Posisi Bulan
            "moon_alt": posisi["moon_alt"],
            "moon_az": posisi["moon_az"],

            # Parameter visibilitas
            "elongasi": posisi["elongasi"],
            "iluminasi": posisi["iluminasi"],
            "lebar_sabit": posisi["lebar_sabit"],
            "daz": posisi["daz"],

            # Jarak
            "sun_dist_au": posisi["sun_dist_au"],
            "moon_dist_km": posisi["moon_dist_km"],
        }

        return hasil


# =============================================================================
# Fungsi Utilitas
# =============================================================================

def format_derajat(nilai, presisi=4):
    """Format angka derajat menjadi string dengan simbol °."""
    if nilai is None:
        return "-"
    return f"{nilai:.{presisi}f}°"


def format_jam(nilai_jam):
    """Format jam desimal menjadi string jam:menit."""
    if nilai_jam is None:
        return "-"
    jam = int(nilai_jam)
    menit = int((nilai_jam - jam) * 60)
    return f"{jam}j {menit}m"

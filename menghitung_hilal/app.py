"""
app.py — Flask Web Server untuk Dashboard Hilal
================================================
Menjalankan web server untuk antarmuka visual perhitungan hilal.

Penggunaan:
    python app.py

Server akan berjalan di http://localhost:5000
"""

from flask import Flask, render_template, jsonify, request
from hilal_core import HilalCalculator
from kriteria import evaluasi_semua
from lokasi import KOTA_INDONESIA, daftar_kota

app = Flask(__name__)


@app.route("/")
def index():
    """Halaman utama dashboard."""
    return render_template("index.html")


@app.route("/api/lokasi")
def api_lokasi():
    """API: Daftar kota yang tersedia."""
    return jsonify(daftar_kota())


@app.route("/api/hitung", methods=["POST"])
def api_hitung():
    """
    API: Hitung visibilitas hilal.

    Request Body (JSON):
        - kota: str (nama kota dari daftar) ATAU
        - lat: float, lon: float, elevasi: float, zona_waktu: int
        - tanggal: str (YYYY-MM-DD)

    Response (JSON):
        - data: dict (hasil perhitungan)
        - kriteria: list[dict] (evaluasi kriteria)
    """
    try:
        body = request.get_json()

        # Ambil tanggal
        tanggal = body.get("tanggal")
        if not tanggal:
            return jsonify({"error": "Tanggal harus diisi."}), 400

        # Ambil lokasi
        kota = body.get("kota")
        if kota and kota in KOTA_INDONESIA:
            lokasi = KOTA_INDONESIA[kota]
            lat = lokasi["lat"]
            lon = lokasi["lon"]
            elevasi = lokasi["elevasi"]
            zona_waktu = lokasi["zona_waktu"]
            nama_lokasi = kota
        else:
            lat = float(body.get("lat", -6.2088))
            lon = float(body.get("lon", 106.8456))
            elevasi = float(body.get("elevasi", 0))
            zona_waktu = int(body.get("zona_waktu", 7))
            nama_lokasi = body.get("nama_lokasi", "Lokasi Manual")

        # Hitung
        calc = HilalCalculator(
            lat=lat,
            lon=lon,
            elevasi=elevasi,
            zona_waktu=zona_waktu,
            tanggal=tanggal,
        )
        data = calc.hitung_semua()

        if "error" in data:
            return jsonify({"error": data["error"]}), 400

        # Evaluasi kriteria
        hasil_kriteria = evaluasi_semua(data)

        # Bersihkan datetime objects untuk JSON serialization
        data_clean = {}
        for key, val in data.items():
            if key.endswith("_dt"):
                continue  # Skip datetime objects
            data_clean[key] = val

        data_clean["nama_lokasi"] = nama_lokasi

        return jsonify({
            "data": data_clean,
            "kriteria": hasil_kriteria,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print()
    print("🌙 Menghitung Hilal — Web Dashboard")
    print("=" * 45)
    print("Server berjalan di: http://localhost:5000")
    print("Tekan Ctrl+C untuk berhenti.")
    print("=" * 45)
    print()
    app.run(debug=True, port=5000)

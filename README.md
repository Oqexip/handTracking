# handTrack

handTrack adalah aplikasi kamera desktop yang menggunakan hand tracking untuk membuat "portal" filter secara real-time. Aplikasi ini mendeteksi posisi jari tangan melalui webcam menggunakan MediaPipe, lalu menampilkan efek filter di dalam area yang dibentuk oleh keempat ujung jari (jempol dan telunjuk dari kedua tangan).

## Daftar Filter

Aplikasi ini menyediakan 11 filter yang dapat diganti secara bergantian:

| No | Nama Filter | Keterangan |
|----|-------------|------------|
| 1  | Mono        | Mengubah gambar menjadi hitam putih (grayscale) |
| 2  | Dual-Tone   | Memisahkan gambar menjadi dua warna (oranye dan pink) berdasarkan tingkat kecerahan |
| 3  | Pixelate    | Membuat efek pixelasi / kotak-kotak pada gambar |
| 4  | Invert      | Membalik semua warna pada gambar (efek negatif) |
| 5  | Sepia       | Memberikan efek warna kecokelatan seperti foto tua |
| 6  | Blur        | Mengaburkan gambar menggunakan Gaussian Blur |
| 7  | Thermal     | Menampilkan gambar dengan peta warna termal (biru ke merah) |
| 8  | Sketch      | Mengubah gambar menjadi seperti sketsa pensil |
| 9  | Glitch      | Menggeser channel warna merah dan biru ke arah berlawanan untuk efek glitch |
| 10 | Neon        | Mendeteksi garis tepi objek dan menampilkannya dengan warna neon |
| 11 | Galaxy      | Mengganti background (latar belakang) di belakang orang dengan gambar luar angkasa bertabur bintang |

## Persyaratan Sistem

- Python 3.7 atau versi yang lebih baru
- Webcam yang terhubung ke komputer
- Sistem operasi Windows, macOS, atau Linux

## Cara Install

### 1. Clone Repository

```bash
git clone https://github.com/Oqexip/handTracking.git
cd handTracking
```

### 2. Buat Virtual Environment

Virtual environment digunakan agar library yang diinstall tidak tercampur dengan project Python lain di komputer Anda. Langkah ini opsional tetapi sangat disarankan.

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

Jika muncul error terkait execution policy di PowerShell, jalankan perintah berikut terlebih dahulu:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

Setelah virtual environment aktif, jalankan perintah berikut untuk menginstall semua library yang dibutuhkan:

```bash
pip install -r requirements.txt
```

Library yang akan diinstall:

- `opencv-python` untuk pengolahan gambar dan akses webcam
- `mediapipe` untuk deteksi tangan (hand landmark)
- `numpy` untuk operasi array dan matriks

### 4. Pastikan File Model Tersedia

Aplikasi ini membutuhkan dua file model dari MediaPipe. Kedua file ini sudah disertakan di dalam repository:

- `hand_landmarker.task` digunakan untuk mendeteksi 21 titik landmark pada tangan
- `selfie_segmenter.tflite` digunakan untuk memisahkan orang dari background (diperlukan oleh filter Galaxy)

Kedua file harus berada di folder yang sama dengan `main.py`. Jika karena suatu alasan file tersebut tidak ada, Anda perlu mengunduhnya dari dokumentasi resmi MediaPipe.

## Cara Menjalankan

Pastikan virtual environment sudah aktif, lalu jalankan:

```bash
python main.py
```

atau aktifkan virtual environment dan langsung jalankan:
```bash
.\venv\Scripts\python.exe main.py
```

Pada macOS atau Linux tanpa virtual environment, gunakan `python3` sebagai pengganti `python`.

Setelah dijalankan, jendela kamera akan terbuka dengan judul "handTrack Pake Python". Informasi filter yang sedang aktif ditampilkan di pojok kiri atas jendela.

## Cara Penggunaan

### Membuka Portal

Tunjukkan kedua tangan Anda di depan kamera. Aplikasi akan mendeteksi ujung jempol dan ujung telunjuk dari masing-masing tangan (total 4 titik). Keempat titik tersebut membentuk area berbentuk segi empat yang disebut "portal". Di dalam area portal ini, efek filter yang sedang aktif akan diterapkan secara real-time.

Portal memiliki garis tepi berwarna putih dan partikel glow berwarna kuning di sepanjang tepinya.

### Mengganti Filter

Ada dua cara untuk mengganti filter ke filter berikutnya dalam daftar:

1. Dekatkan ujung jempol dan ujung kelingking pada satu tangan (jarak kurang dari 40 piksel).
2. Dekatkan ujung telunjuk tangan kiri dan ujung telunjuk tangan kanan (jarak kurang dari 40 piksel). Cara ini membutuhkan kedua tangan terdeteksi.

Setiap kali gesture terdeteksi, filter akan berpindah satu langkah ke filter berikutnya. Setelah filter terakhir (Galaxy), filter akan kembali ke filter pertama (Mono).

### Menutup Aplikasi

Klik pada jendela kamera agar jendela tersebut menjadi aktif, lalu tekan tombol `q` pada keyboard.

## Struktur File

```
handTracking/
  main.py                    # File utama aplikasi
  requirements.txt           # Daftar library Python yang dibutuhkan
  hand_landmarker.task       # Model MediaPipe untuk deteksi tangan
  selfie_segmenter.tflite    # Model MediaPipe untuk segmentasi orang
  diagnose_camera.py         # Script untuk mendiagnosa masalah kamera
  .gitignore                 # Daftar file yang diabaikan oleh Git
  README.md                  # File dokumentasi ini
```

## Troubleshooting

**Kamera tidak terbuka atau tidak terdeteksi:**
Jalankan script `diagnose_camera.py` untuk memeriksa apakah webcam dapat diakses oleh OpenCV.

```bash
python diagnose_camera.py
```

**Error "No module named cv2" atau module lainnya:**
Pastikan Anda sudah mengaktifkan virtual environment dan sudah menjalankan `pip install -r requirements.txt`.

**Deteksi tangan tidak akurat atau tidak terdeteksi:**
Pastikan ruangan memiliki pencahayaan yang cukup. Hindari background yang terlalu ramai atau tangan yang terlalu jauh dari kamera. Resolusi kamera diatur pada 640x480 piksel.

## Catatan Teknis

- Aplikasi menggunakan DirectShow (`cv2.CAP_DSHOW`) sebagai backend kamera di Windows. Jika gagal, aplikasi akan otomatis mencoba backend default.
- Resolusi kamera diatur ke 640x480 piksel.
- Confidence threshold untuk deteksi tangan, kehadiran tangan, dan tracking diatur pada 0.7 (70%).
- Aplikasi mendeteksi maksimal 2 tangan secara bersamaan.
- Filter Galaxy menggunakan background yang di-generate secara prosedural (bukan file gambar), sehingga hasilnya sedikit berbeda setiap kali aplikasi dijalankan.

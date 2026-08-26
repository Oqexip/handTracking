"""
Skrip diagnostik kamera - Menganalisa semua kemungkinan masalah webcam
"""
import cv2
import numpy as np
import time
import sys

print("=" * 60)
print("DIAGNOSTIK KAMERA WEBCAM")
print("=" * 60)

# 1. Cek versi OpenCV
print(f"\n[1] OpenCV Version: {cv2.__version__}")
print(f"    Available backends: {cv2.videoio_registry.getBackendName(cv2.CAP_DSHOW)}, "
      f"{cv2.videoio_registry.getBackendName(cv2.CAP_MSMF)}")

# 2. Cek semua kamera yang terdeteksi
print("\n[2] Scanning kamera pada semua index dan backend...")
for idx in range(5):
    for bname, bcode in [("DSHOW", cv2.CAP_DSHOW), ("MSMF", cv2.CAP_MSMF)]:
        cap = cv2.VideoCapture(idx, bcode)
        if cap.isOpened():
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC))
            fourcc_str = "".join([chr((fourcc_int >> 8 * i) & 0xFF) for i in range(4)])
            print(f"    Cam {idx} ({bname}): {w}x{h} @ {fps:.1f}fps, FOURCC='{fourcc_str}'")
            cap.release()

# 3. Test kamera index 0 DSHOW secara mendalam
print("\n[3] Test mendalam kamera Index 0 (DSHOW)...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    print("    GAGAL: Kamera tidak bisa dibuka!")
    sys.exit(1)

# Cek properties
w_default = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h_default = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC))
fourcc_str = "".join([chr((fourcc_int >> 8 * i) & 0xFF) for i in range(4)])
exposure = cap.get(cv2.CAP_PROP_EXPOSURE)
brightness = cap.get(cv2.CAP_PROP_BRIGHTNESS)
gain = cap.get(cv2.CAP_PROP_GAIN)
auto_exposure = cap.get(cv2.CAP_PROP_AUTO_EXPOSURE)

print(f"    Resolusi default: {w_default}x{h_default}")
print(f"    FOURCC default: '{fourcc_str}' ({fourcc_int})")
print(f"    Exposure: {exposure}")
print(f"    Brightness: {brightness}")
print(f"    Gain: {gain}")
print(f"    Auto Exposure: {auto_exposure}")

# 4. Capture beberapa frame dan analisa
print("\n[4] Capturing 30 frame tanpa ubah setting...")
frame_stats = []
for i in range(30):
    ret, frame = cap.read()
    if ret and frame is not None:
        frame_stats.append({
            'frame': i,
            'mean': frame.mean(),
            'std': frame.std(),
            'min': frame.min(),
            'max': frame.max(),
            'nonzero': np.count_nonzero(frame),
            'total': frame.size
        })

cap.release()

if frame_stats:
    for s in [frame_stats[0], frame_stats[9], frame_stats[19], frame_stats[-1]]:
        pct = (s['nonzero'] / s['total']) * 100
        print(f"    Frame {s['frame']:2d}: mean={s['mean']:7.2f}, std={s['std']:6.2f}, "
              f"min={s['min']:3d}, max={s['max']:3d}, nonzero={pct:.1f}%")
    
    last = frame_stats[-1]
    if last['mean'] < 5.0:
        print("\n    ⚠️  MASALAH TERDETEKSI: Frame sangat gelap (mean < 5)")
        print("    Kemungkinan penyebab:")
        print("    - Penutup lensa fisik webcam tertutup")
        print("    - Kamera IR (infrared) terpilih bukan kamera RGB")
        print("    - Driver kamera bermasalah")
    else:
        print("\n    ✅ Kamera mengeluarkan frame yang valid!")

# 5. Coba set exposure/brightness manual
print("\n[5] Coba fix: Set exposure & brightness manual...")
cap2 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if cap2.isOpened():
    # Coba atur auto exposure dan brightness
    cap2.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)  # 1 = manual mode di beberapa driver
    cap2.set(cv2.CAP_PROP_EXPOSURE, -4)       # typical webcam exposure
    cap2.set(cv2.CAP_PROP_BRIGHTNESS, 128)
    cap2.set(cv2.CAP_PROP_GAIN, 128)
    
    for i in range(30):
        ret, frame = cap2.read()
    
    if ret and frame is not None:
        print(f"    Setelah set manual: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: Setting exposure manual memperbaiki gambar!")
        else:
            print("    ❌ Setting exposure manual tidak membantu")
    cap2.release()

# 6. Coba set FOURCC ke MJPG
print("\n[6] Coba fix: Set FOURCC ke MJPG...")
cap3 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if cap3.isOpened():
    cap3.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
    cap3.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap3.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    for i in range(30):
        ret, frame = cap3.read()
    
    if ret and frame is not None:
        print(f"    Setelah MJPG: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: MJPG memperbaiki gambar!")
        else:
            print("    ❌ MJPG tidak membantu")
    cap3.release()

# 7. Coba set FOURCC ke YUY2
print("\n[7] Coba fix: Set FOURCC ke YUY2...")
cap4 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if cap4.isOpened():
    cap4.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'YUY2'))
    cap4.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap4.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    for i in range(30):
        ret, frame = cap4.read()
    
    if ret and frame is not None:
        print(f"    Setelah YUY2: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: YUY2 memperbaiki gambar!")
        else:
            print("    ❌ YUY2 tidak membantu")
    cap4.release()

# 8. Coba buka dialog konfigurasi kamera (DSHOW settings)
print("\n[8] Coba fix: Buka kamera dengan CAP_PROP_SETTINGS dialog...")
cap5 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if cap5.isOpened():
    # Coba set auto exposure ke mode "aperture priority" (3)
    cap5.set(cv2.CAP_PROP_AUTO_EXPOSURE, 3)
    time.sleep(0.5)
    
    for i in range(30):
        ret, frame = cap5.read()
    
    if ret and frame is not None:
        print(f"    Setelah auto_exposure=3: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: Auto exposure mode 3 memperbaiki gambar!")
        else:
            print("    ❌ Auto exposure mode 3 tidak membantu")
    cap5.release()

# 9. Coba NV12 format
print("\n[9] Coba fix: Set FOURCC ke NV12...")
cap6 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if cap6.isOpened():
    cap6.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'NV12'))
    cap6.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap6.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    for i in range(30):
        ret, frame = cap6.read()
    
    if ret and frame is not None:
        print(f"    Setelah NV12: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: NV12 memperbaiki gambar!")
        else:
            print("    ❌ NV12 tidak membantu")
    cap6.release()

# 10. Coba buka kamera tanpa backend spesifik
print("\n[10] Coba fix: Buka kamera tanpa backend spesifik (CAP_ANY)...")
cap7 = cv2.VideoCapture(0)
if cap7.isOpened():
    cap7.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap7.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    for i in range(30):
        ret, frame = cap7.read()
    
    if ret and frame is not None:
        print(f"    Setelah CAP_ANY: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: CAP_ANY memperbaiki gambar!")
        else:
            print("    ❌ CAP_ANY tidak membantu")
    else:
        print("    ❌ cap.read() returned False atau frame None")
    cap7.release()

# 11. Coba resolusi yang lebih rendah
print("\n[11] Coba fix: Resolusi rendah 320x240...")
cap8 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if cap8.isOpened():
    cap8.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap8.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    
    for i in range(30):
        ret, frame = cap8.read()
    
    if ret and frame is not None:
        print(f"    Setelah 320x240: mean={frame.mean():.2f}, std={frame.std():.2f}, max={frame.max()}, shape={frame.shape}")
        if frame.mean() > 5.0:
            print("    ✅ FIX BERHASIL: Resolusi rendah memperbaiki gambar!")
        else:
            print("    ❌ Resolusi rendah tidak membantu")
    cap8.release()

print("\n" + "=" * 60)
print("DIAGNOSTIK SELESAI")
print("=" * 60)

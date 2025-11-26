# Segmentasi Warna HSV + Klasifikasi KonturBottle Label Segmentation & OCR (prototype)



Proyek ini adalah aplikasi desktop PyQt untuk:Overview

1. **Transformasi HSV** - Mengubah gambar RGB ke HSV (tahan terhadap bayangan)--------

2. **Segmentasi Warna** - Filter warna berdasarkan "Kamus Warna" (color_dict.py)This small prototype demonstrates a desktop PyQt application that:

3. **Morfologi** - Opening/Closing untuk membersihkan mask kotor- Lets user upload a photo (e.g., a fridge shelf with multiple drinks)

4. **Klasifikasi Kontur** - Analisis bentuk (aspect ratio) untuk membedakan produk- Runs segmentation (threshold + morphology) to find candidate label regions

- Runs OCR (pytesseract) on each candidate and attempts to match against a small brand list

## Struktur File- Presents detected regions and allows manual labeling if OCR fails

- Highlights selected brand(s) while darkening others

```

Tubes/Kode/Requirements

├── color_dict.py          # Kamus warna HSV (bisa dituning manual)------------

├── hsv_transform.py       # Transformasi RGB→HSV & segmentasi warna- Python 3.8+

├── morphology.py          # Operasi opening/closing- System-level Tesseract installed (Ubuntu: sudo apt install tesseract-ocr)

├── contour_classifier.py  # Klasifikasi kontur berdasarkan bentuk- Install Python deps:

├── main.py                # UI Desktop PyQt (menghubungkan semua modul)

├── tests/```bash

│   └── test_hsv_pipeline.pypip install -r requirements.txt

└── requirements.txt```

```

How to run

## Instalasi----------

From the `Tubes/Kode` directory:

### 1. Install dependencies Python

```bash

```bashpython main.py

cd "/home/manix/Documents/Semester 7/PCD/Tubes/Kode"```

pip install opencv-python numpy PyQt5

```Notes & next steps

------------------

### 2. (Opsional) Install Tesseract untuk OCR- The segmentation pipeline is simple; for more robust detection use a trained object detector (YOLOv5/YOLOv8)

- OCR performance depends on image quality; consider deskewing, super-resolution, or interactive crop corrections

```bash- Add persistence for user-labeled crops to build a small training set

sudo apt update
sudo apt install tesseract-ocr
```

## Cara Menjalankan

### Testing Modul Individual (Standalone)

Setiap modul bisa dijalankan sendiri untuk melihat hasil dan debug:

```bash
# Test transformasi HSV & segmentasi warna
python3 hsv_transform.py

# Test operasi morfologi
python3 morphology.py

# Test klasifikasi kontur
python3 contour_classifier.py
```

Hasil akan disimpan di `/tmp/test_*.png` dan `/tmp/morph_*.png` dll.

### Menjalankan UI Desktop

```bash
python3 main.py
```

**Langkah dalam UI:**
1. Klik **"Load Image"** → pilih foto (misal foto kulkas dengan minuman)
2. Klik **"Segment & Classify"** → akan menjalankan:
   - Step 1: Transformasi RGB → HSV
   - Step 2: Segmentasi warna berdasarkan `color_dict.py`
   - Step 3: Morfologi (cleaning masks)
   - Step 4: Deteksi kontur
   - Step 5: Klasifikasi kontur (tall/wide/square)
3. Hasil ditampilkan di list dan bounding box digambar di gambar

## Tuning Color Dictionary

Edit file `color_dict.py` untuk menyesuaikan range warna HSV:

```python
COLOR_DICT = {
    'Group_Red': [
        ((0, 80, 50), (10, 255, 255)),      # Lower reds
        ((170, 80, 50), (180, 255, 255)),   # Upper reds
    ],
    'Group_Green': [((35, 60, 40), (85, 255, 255))],
    'Group_Blue': [((90, 60, 40), (140, 255, 255))],
    # Tambahkan warna lain sesuai kebutuhan
}
```

**Tips tuning:**
- Jalankan `hsv_transform.py` standalone untuk melihat mask hasil segmentasi
- Sesuaikan nilai H (Hue), S (Saturation), V (Value) sampai objek terdeteksi dengan baik
- Nilai H: 0-180, S: 0-255, V: 0-255

## Troubleshooting

### ModuleNotFoundError: No module named 'cv2'

Install opencv:
```bash
pip install opencv-python
```

### ModuleNotFoundError: No module named 'PyQt5'

Install PyQt5:
```bash
pip install PyQt5
```

### Tidak ada objek terdeteksi

1. Cek apakah `color_dict.py` sesuai dengan warna objek di gambar Anda
2. Jalankan `hsv_transform.py` standalone untuk debug segmentasi warna
3. Turunkan `min_area` di `contour_classifier.py` jika objek kecil

### Mask kotor/berbintik

1. Sesuaikan `kernel_size` di `morphology.py` (coba (5,5) atau (9,9))
2. Ubah `close_iter` dan `open_iter` untuk morfologi lebih agresif

## Workflow Pipeline

```
Input Image (RGB)
    ↓
1. rgb_to_hsv()                    [hsv_transform.py]
    ↓
2. segment_by_color_dict()         [hsv_transform.py]
    ↓
3. morphology_clean()              [morphology.py]
    ↓
4. find_contours()                 [contour_classifier.py]
    ↓
5. classify_all_contours()         [contour_classifier.py]
    ↓
Output: Bounding boxes + Labels
```

## Next Steps

- [ ] Tambahkan OCR untuk membaca teks di label
- [ ] Simpan hasil ke JSON/CSV
- [ ] Training classifier dengan deep learning untuk akurasi lebih tinggi
- [ ] GUI untuk tuning color dict interaktif

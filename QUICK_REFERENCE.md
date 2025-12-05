# 🎯 QUICK REFERENCE - Parameter Tuning Guide

## 🔍 Cara Mudah Debugging

### 1. Lihat Pixel Count per Warna
```bash
python color_dict.py "../../Img1.jpeg" | grep "TOTAL"
```
Output:
```
  TOTAL: 1,122 pixels      # Group_Red
  TOTAL: 15,303 pixels     # Group_Pink ← Ultra Milk ada di sini!
  TOTAL: 423 pixels        # Group_Green
  TOTAL: 2,596 pixels      # Group_Blue
```

### 2. Lihat Area & Aspect Ratio Produk
```bash
python color_dict.py "../../Img1.jpeg" | grep "#"
```
Output:
```
    #44: Area=3,181, W=141, H=154, AR=1.09   ← Kotak persegi
    #99: Area=5,548, W=128, H=74, AR=0.58    ← Kotak landscape
    #112: Area=1,724, W=99, H=29, AR=0.29    ← Kotak sangat landscape
```

### 3. Lihat Klasifikasi Produk
```bash
python contour_classifier.py "../../Img1.jpeg" 200 true | grep "RINGKASAN" -A 20
```

---

## 📐 Parameter Cheat Sheet

### HSV Ranges (COLOR_DICT)

| Warna | H Range | S Range | V Range | Catatan |
|-------|---------|---------|---------|---------|
| **Red** | 0-10, 170-180 | 150-255 | 50-220 | Saturasi TINGGI |
| **Pink** | 0-10, 170-180 | 20-149 | 150-255 | Saturasi RENDAH, Brightness TINGGI |
| **Green** | 35-85 | 60-255 | 40-255 | Hijau murni |
| **Blue** | 90-140 | 60-255 | 40-255 | Biru murni |
| **Purple** | 125-140 | 60-255 | 40-255 | Ungu murni |

### Product Size Ranges (PRODUCT_RULES)

| Produk | Area (px²) | Aspect Ratio (H/W) | Catatan |
|--------|------------|-------------------|---------|
| **Coca Cola** | 2000-8000 | 0.25-0.6 | Botol tinggi ramping |
| **Sprite** | 2000-8000 | 0.25-0.6 | Botol tinggi ramping |
| **Ultra Milk** | 1000-10000 | 0.3-1.3 | Kotak, berbagai ukuran |
| **Aqua Gelas** | 500-2500 | 0.6-1.3 | Gelas kecil |
| **Teh Kotak** | 1000-4000 | 0.6-1.5 | Kotak sedang |

---

## 🛠️ Quick Fixes

### Problem: Ultra Milk masuk Group_Red
**Solution:** Adjust saturation boundary
```python
# color_dict.py
'Group_Red': [
    ((0, 180, 50), (10, 255, 220)),  # S >= 180 (lebih ketat)
    ((170, 180, 50), (180, 255, 220)),
],
'Group_Pink': [
    ((0, 20, 150), (10, 179, 255)),  # S <= 179 (lebih lebar)
    ((170, 20, 150), (180, 179, 255)),
],
```

### Problem: Produk tidak terdeteksi (Area terlalu kecil)
**Solution:** Turunkan min_area
```bash
python contour_classifier.py "../../Img1.jpeg" 50 true  # Coba min_area=50
```

### Problem: Terlalu banyak noise
**Solution:** Naikkan min_area
```bash
python contour_classifier.py "../../Img1.jpeg" 500 true  # Coba min_area=500
```

### Problem: Produk multi-warna terdeteksi jadi 2 objek
**Solution:** Enable merge
```bash
python contour_classifier.py "../../Img1.jpeg" 200 true  # merge=true
```

### Problem: Klasifikasi tidak spesifik (hanya "Group_Pink")
**Solution:** Update PRODUCT_RULES dengan data yang tepat
```python
# contour_classifier.py
'Ultra Milk Strawberry': {
    'color_group': 'Group_Pink',
    'min_area': 1000,      # Dari testing: area terkecil ~1,500
    'max_area': 10000,     # Dari testing: area terbesar ~6,500
    'aspect_ratio_min': 0.3,   # Dari testing: AR terkecil ~0.38
    'aspect_ratio_max': 1.3,   # Dari testing: AR terbesar ~1.17
},
```

---

## 📊 How to Read Aspect Ratio

```
AR = Height / Width

AR < 0.5   →  Sangat landscape (wide)    ▬
AR 0.5-1.0 →  Sedikit landscape          ▭
AR 1.0     →  Persegi                    ▢
AR 1.0-2.0 →  Sedikit portrait           ▯
AR > 2.0   →  Sangat portrait (tall)     ▮
```

**Contoh:**
- Botol Coca Cola: H=400, W=100 → AR=4.0 (sangat tall) ▮
- Kotak Ultra Milk: H=150, W=140 → AR=1.07 (hampir persegi) ▢
- Logo horizontal: H=50, W=200 → AR=0.25 (sangat wide) ▬

---

## 🎨 Color Saturation Guide

**Saturation (S)** = Seberapa "jenuh" warna

```
S = 0-50    →  Hampir putih/abu-abu (washed out)
S = 50-100  →  Pastel / pucat
S = 100-150 →  Warna soft (PINK ada di sini)
S = 150-200 →  Warna jenuh
S = 200-255 →  Warna SANGAT jenuh (RED ada di sini)
```

**Value (V)** = Seberapa "terang" warna

```
V = 0-50    →  Hampir hitam
V = 50-100  →  Gelap
V = 100-150 →  Sedang
V = 150-200 →  Terang (PINK butuh V >= 150)
V = 200-255 →  Sangat terang
```

---

## 🚀 Testing Workflow

### Workflow Standard:
```bash
# 1. Activate env
source "../../PCD/bin/activate"

# 2. Test semua modul sekaligus
./test_all.sh "../../Img1.jpeg"

# 3. Atau test satu per satu
python color_dict.py "../../Img1.jpeg"
python hsv_transform.py "../../Img1.jpeg"
python contour_classifier.py "../../Img1.jpeg" 200 true
```

### Workflow Fine-Tuning:
```bash
# 1. Dapatkan data mentah
python color_dict.py "../../Img1.jpeg" > color_analysis.txt

# 2. Lihat kontur besar saja (area > 1000)
cat color_analysis.txt | grep "Area=" | grep -E "Area=[0-9]{4,}"

# 3. Adjust PRODUCT_RULES di contour_classifier.py

# 4. Test lagi
python contour_classifier.py "../../Img1.jpeg" 200 true

# 5. Repeat step 3-4 sampai hasil bagus
```

---

## 📁 Output Files

Setiap test menghasilkan visualisasi di:

```
output_color_dict/
├── Group_Red.jpg        # Visualisasi deteksi merah
├── Group_Pink.jpg       # Visualisasi deteksi pink ← CEK INI UNTUK ULTRA MILK
├── Group_Green.jpg
├── Group_Blue.jpg
└── Group_Purple.jpg

output_hsv_transform/
├── 1_hsv_channels.jpg   # Channel H, S, V
├── 2_segmentation.jpg   # Hasil segmentasi
└── 3_mask_*.jpg         # Per-color mask

output_contour_classifier/
├── contours_Group_Pink.jpg    # Kontur pink dengan detail ukuran
├── contours_Group_Red.jpg
├── contours_Group_Blue.jpg
├── final_classification.jpg   # Hasil akhir dengan label produk
└── comparison.jpg             # Original vs Classified
```

**Lihat file-file ini untuk analisis visual!**

---

**Pro Tip:** Buka `ANALYSIS_RESULT.md` untuk lihat hasil testing Img1.jpeg secara detail!

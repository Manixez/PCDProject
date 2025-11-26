# 🔍 DEBUG MODE - Testing Individual Modules

Setiap file processing sekarang dapat dijalankan secara standalone untuk debugging dan tuning parameter!

---

## 📁 File yang Bisa Ditest Standalone

### 1️⃣ **color_dict.py** - Test Color Groups
Visualisasi setiap color group secara terpisah untuk melihat apakah HSV range sudah tepat.

**Cara Jalankan:**
```bash
# Dengan gambar default (../Img1.jpeg)
python color_dict.py

# Dengan gambar custom
python color_dict.py /path/to/your/image.jpg
```

**Output:**
- Window interaktif untuk setiap color group (Group_Red, Group_Pink, Group_Green, dll)
- Setiap window menampilkan 4 panel:
  - **Original**: Gambar asli
  - **Mask**: Binary mask hasil deteksi warna
  - **Overlay**: Gambar dengan overlay hijau di area terdeteksi
  - **Contours**: Kontur dengan info Area dan Aspect Ratio
- File disimpan di `output_color_dict/`

**Berguna Untuk:**
- ✅ Melihat apakah Ultra Milk terdeteksi di Group_Pink atau Group_Red
- ✅ Melihat pixel count setiap color group
- ✅ Melihat Area dan Aspect Ratio setiap objek per warna
- ✅ Fine-tune HSV ranges di COLOR_DICT

**Contoh Output:**
```
Testing: Group_Pink
  Range 1: H[  0- 10] S[ 20-149] V[150-255] -> 12,345 pixels
  Range 2: H[170-180] S[ 20-149] V[150-255] -> 8,901 pixels
  TOTAL: 21,246 pixels
  Kontur terdeteksi: 3
    #1: Area=5,234, W=120, H=450, AR=3.75
    #2: Area=8,901, W=130, H=420, AR=3.23
```

---

### 2️⃣ **hsv_transform.py** - Test HSV Transformation
Visualisasi transformasi HSV dan segmentasi warna.

**Cara Jalankan:**
```bash
# Dengan gambar default
python hsv_transform.py

# Dengan gambar custom
python hsv_transform.py /path/to/your/image.jpg
```

**Output:**
- **Window 1**: HSV Channels (H | S | V side-by-side)
- **Window 2**: Segmentation Comparison (Original | Segmented)
- **Window 3-N**: Per-color visualization (Mask | Overlay | Extracted)
- File disimpan di `output_hsv_transform/`

**Berguna Untuk:**
- ✅ Melihat channel Hue, Saturation, Value secara terpisah
- ✅ Melihat hasil segmentasi warna secara keseluruhan
- ✅ Debugging transformasi RGB → HSV
- ✅ Memverifikasi COLOR_DICT bekerja dengan baik

**Contoh Output:**
```
[1/4] Konversi RGB -> HSV...
      Shape HSV: (1080, 1920, 3)
      H range: 0 - 180
      S range: 0 - 255
      V range: 23 - 255

[2/4] Visualisasi Channel H, S, V...
[3/4] Segmentasi berdasarkan Color Dictionary...
      Group_Red: 45,678 pixels
      Group_Pink: 21,234 pixels
      Group_Green: 78,901 pixels
```

---

### 3️⃣ **contour_classifier.py** - Test Contour Detection & Classification
Visualisasi deteksi kontur dan klasifikasi produk dengan detail ukuran.

**Cara Jalankan:**
```bash
# Dengan gambar default, min_area=100, merge=True
python contour_classifier.py

# Dengan gambar custom
python contour_classifier.py /path/to/your/image.jpg

# Dengan min_area custom
python contour_classifier.py /path/to/your/image.jpg 500

# Dengan merge disabled
python contour_classifier.py /path/to/your/image.jpg 100 false
```

**Output:**
- Window per color group dengan kontur dan detail ukuran
- Window final result dengan produk yang sudah diklasifikasi
- File disimpan di `output_contour_classifier/`

**Berguna Untuk:**
- ✅ Melihat Area dan Aspect Ratio setiap produk
- ✅ Fine-tune min_area dan max_area di PRODUCT_RULES
- ✅ Fine-tune aspect_ratio_min dan aspect_ratio_max
- ✅ Test merge algorithm untuk produk multi-warna
- ✅ Verifikasi klasifikasi produk

**Contoh Output:**
```
  Group_Pink: 3 contours
    #1: Ultra Milk Strawberry (Conf:85%)
         Area=4523, W=125, H=438, AR=3.50
    #2: Produk Pink (Conf:0%)
         Area=1234, W=98, H=321, AR=3.28

RINGKASAN PRODUK TERDETEKSI:
  Coca Cola: 2 buah
  Sprite: 1 buah
  Ultra Milk Strawberry: 3 buah
```

---

## 🎯 Workflow Debugging Pink vs Red Issue

### Step 1: Check COLOR_DICT ranges
```bash
python color_dict.py Img1.jpeg
```
- Tekan any key untuk melihat setiap color group
- Lihat apakah Ultra Milk muncul di **Group_Pink** atau **Group_Red**
- Catat nilai **Area** dan **Aspect Ratio**

### Step 2: Check HSV values
```bash
python hsv_transform.py Img1.jpeg
```
- Lihat channel **S (Saturation)** - apakah Ultra Milk terlihat bright (tinggi) atau dark (rendah)?
- Lihat channel **V (Value)** - apakah Ultra Milk terlihat bright atau dark?
- Jika S > 149, berarti masuk Group_Red
- Jika S <= 149 dan V >= 150, berarti masuk Group_Pink

### Step 3: Check Classification
```bash
python contour_classifier.py Img1.jpeg 100 true
```
- Lihat output untuk setiap Group
- Catat nilai **Area**, **Width**, **Height**, **Aspect Ratio** untuk Ultra Milk
- Bandingkan dengan **PRODUCT_RULES** di `contour_classifier.py`

### Step 4: Adjust Parameters

**Jika Ultra Milk masih di Group_Red:**
1. Edit `color_dict.py`
2. Adjust saturation boundary:
   ```python
   'Group_Red': [
       ((0, 180, 50), (10, 255, 220)),  # S >= 180 (lebih ketat)
       ((170, 180, 50), (180, 255, 220)),
   ],
   'Group_Pink': [
       ((0, 20, 150), (10, 179, 255)),  # S <= 179
       ((170, 20, 150), (180, 179, 255)),
   ],
   ```

**Jika Area/Aspect Ratio tidak cocok:**
1. Edit `contour_classifier.py` → `PRODUCT_RULES`
2. Adjust min_area, max_area, aspect_ratio_min, aspect_ratio_max
   ```python
   'Ultra Milk Strawberry': {
       'color_group': 'Group_Pink',
       'min_area': 1000,      # Sesuaikan dengan output
       'max_area': 8000,      # Sesuaikan dengan output
       'aspect_ratio_min': 0.2,  # Sesuaikan dengan output
       'aspect_ratio_max': 1.0,  # Sesuaikan dengan output
   },
   ```

---

## 💡 Tips

1. **Gunakan Check HSV di main.py** untuk mendapatkan nilai S dan V yang tepat
2. **Test dengan gambar berbeda** untuk memastikan robustness
3. **Save screenshot** dari debug output untuk dokumentasi
4. **Iterasi**: test → adjust → test lagi sampai hasil memuaskan

---

## 📊 Interpreting Output

### Area
- Coca Cola/Sprite botol besar: ~2000-8000 px
- Ultra Milk kotak: ~1500-6000 px
- Aqua gelas kecil: ~500-2500 px

### Aspect Ratio (H/W)
- Botol tinggi/ramping: 0.25-0.6 (tinggi >> lebar)
- Kotak susu: 0.3-0.8 (agak tinggi)
- Kotak/gelas: 0.6-1.5 (mendekati persegi)

### Saturation (S)
- Red (Coca Cola): 150-255 (sangat jenuh)
- Pink (Ultra Milk): 20-149 (kurang jenuh)

### Value (V)
- Red (Coca Cola): 50-220 (bisa gelap)
- Pink (Ultra Milk): 150-255 (harus terang)

---

**Happy Debugging! 🚀**

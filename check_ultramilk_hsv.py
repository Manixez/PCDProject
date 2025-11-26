"""
check_ultramilk_hsv.py
Tool untuk mengecek nilai HSV dari Ultra Milk untuk tuning color_dict.
"""
import cv2
import numpy as np
import sys

if len(sys.argv) < 2:
    print("Usage: python check_ultramilk_hsv.py <path_to_image>")
    print("Contoh: python check_ultramilk_hsv.py ../Img1.jpeg")
    sys.exit(1)

img_path = sys.argv[1]
img = cv2.imread(img_path)

if img is None:
    print(f"Error: Tidak bisa membaca gambar {img_path}")
    sys.exit(1)

# Resize jika terlalu besar
h, w = img.shape[:2]
if max(h, w) > 900:
    scale = 900 / max(h, w)
    img = cv2.resize(img, (int(w*scale), int(h*scale)))

# Convert ke HSV
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

print("="*60)
print("TOOL: Cek Nilai HSV Ultra Milk")
print("="*60)
print("\nInstruksi:")
print("1. Klik pada area Ultra Milk PINK")
print("2. Nilai HSV akan ditampilkan")
print("3. Tekan 'q' untuk quit")
print("="*60)

# Variabel global untuk menyimpan hasil
clicked_points = []

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        # Ambil nilai HSV di posisi klik
        hsv_value = hsv[y, x]
        bgr_value = img[y, x]
        
        print(f"\n📍 Klik di posisi ({x}, {y})")
        print(f"   BGR: {bgr_value}")
        print(f"   HSV: H={hsv_value[0]}, S={hsv_value[1]}, V={hsv_value[2]}")
        
        # Analisis
        h, s, v = hsv_value
        print(f"\n   Analisis:")
        if s < 20:
            print(f"      Saturation SANGAT RENDAH ({s}) - Hampir putih/abu-abu")
        elif s < 150:
            print(f"      Saturation RENDAH ({s}) - Warna pastel/pink")
        else:
            print(f"      Saturation TINGGI ({s}) - Warna jenuh/merah murni")
        
        if v > 150:
            print(f"      Value TINGGI ({v}) - Cerah/terang")
        else:
            print(f"      Value RENDAH ({v}) - Gelap")
        
        # Rekomendasi
        print(f"\n   Rekomendasi untuk color_dict:")
        if s < 150 and v > 150:
            print(f"      → Masuk GROUP_PINK")
            print(f"      → Range: H={h-5}-{h+5}, S=20-149, V=150-255")
        else:
            print(f"      → Masuk GROUP_RED")
            print(f"      → Range: H={h-5}-{h+5}, S=150-255, V=50-220")
        
        # Gambar titik di posisi klik
        cv2.circle(img, (x, y), 5, (0, 255, 0), -1)
        cv2.imshow('Image - Klik pada Ultra Milk', img)
        
        clicked_points.append({'pos': (x, y), 'hsv': hsv_value})

# Setup window
cv2.namedWindow('Image - Klik pada Ultra Milk')
cv2.setMouseCallback('Image - Klik pada Ultra Milk', mouse_callback)

# Tampilkan gambar
cv2.imshow('Image - Klik pada Ultra Milk', img)

print("\nKlik pada area Ultra Milk pink untuk melihat nilai HSV...")

while True:
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break

cv2.destroyAllWindows()

if clicked_points:
    print("\n" + "="*60)
    print("RINGKASAN NILAI HSV YANG DIKLIK:")
    print("="*60)
    
    h_values = [p['hsv'][0] for p in clicked_points]
    s_values = [p['hsv'][1] for p in clicked_points]
    v_values = [p['hsv'][2] for p in clicked_points]
    
    print(f"\nH (Hue):        min={min(h_values)}, max={max(h_values)}, avg={np.mean(h_values):.1f}")
    print(f"S (Saturation): min={min(s_values)}, max={max(s_values)}, avg={np.mean(s_values):.1f}")
    print(f"V (Value):      min={min(v_values)}, max={max(v_values)}, avg={np.mean(v_values):.1f}")
    
    print(f"\n✅ REKOMENDASI COLOR_DICT untuk Ultra Milk:")
    print(f"   'Group_Pink': [")
    print(f"       (({min(h_values)-5}, {min(s_values)-10}, {min(v_values)-10}), " + 
          f"({max(h_values)+5}, {max(s_values)+10}, 255)),")
    print(f"   ]")
    print("="*60)
else:
    print("\nTidak ada titik yang diklik.")

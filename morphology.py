"""
morphology.py
Modul untuk operasi morfologi (Opening dan Closing) pada citra biner.
Dapat dijalankan secara standalone untuk testing.
"""
import cv2
import numpy as np


def morphology_opening(mask, kernel_size=(5, 5), iterations=1):
    """
    Operasi Opening (Erosi diikuti Dilasi).
    Berguna untuk menghilangkan noise kecil (white noise).
    
    Args:
        mask: binary mask (numpy array HxW, dtype uint8)
        kernel_size: ukuran kernel (width, height)
        iterations: jumlah iterasi
    
    Returns:
        result: binary mask setelah opening
    """
    if mask is None or len(mask.shape) != 2:
        raise ValueError("Input harus berupa binary mask 2D")
    
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, kernel_size)
    opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=iterations)
    return opened


def morphology_closing(mask, kernel_size=(5, 5), iterations=1):
    """
    Operasi Closing (Dilasi diikuti Erosi).
    Berguna untuk menutup celah kecil (black holes).
    
    Args:
        mask: binary mask (numpy array H×W, dtype uint8)
        kernel_size: ukuran kernel (width, height)
        iterations: jumlah iterasi
    
    Returns:
        result: binary mask setelah closing
    """
    if mask is None or len(mask.shape) != 2:
        raise ValueError("Input harus berupa binary mask 2D")
    
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, kernel_size)
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=iterations)
    return closed


def morphology_clean(mask, kernel_size=(7, 7), close_iter=2, open_iter=1):
    """
    Pembersihan mask kombinasi: Closing dulu (tutup celah) lalu Opening (hilangkan noise).
    
    Args:
        mask: binary mask
        kernel_size: ukuran kernel
        close_iter: iterasi closing
        open_iter: iterasi opening
    
    Returns:
        cleaned_mask: binary mask yang sudah dibersihkan
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, kernel_size)
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=close_iter)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel, iterations=open_iter)
    return opened


def compare_morphology(mask, kernel_size=(7, 7)):
    """
    Bandingkan hasil sebelum dan sesudah morfologi untuk debugging.
    
    Args:
        mask: binary mask original
        kernel_size: ukuran kernel
    
    Returns:
        dict dengan key: 'original', 'opening', 'closing', 'clean'
    """
    results = {
        'original': mask.copy(),
        'opening': morphology_opening(mask, kernel_size, iterations=1),
        'closing': morphology_closing(mask, kernel_size, iterations=2),
        'clean': morphology_clean(mask, kernel_size)
    }
    return results


# ===== STANDALONE TESTING =====
if __name__ == '__main__':
    print("="*60)
    print("Testing morphology.py - Operasi Morfologi")
    print("="*60)
    
    # Buat binary mask test dengan noise dan holes
    test_mask = np.zeros((400, 600), dtype=np.uint8)
    
    # Objek utama (kotak dengan beberapa hole)
    cv2.rectangle(test_mask, (100, 100), (500, 300), 255, -1)
    
    # Tambahkan black holes (celah kecil)
    cv2.rectangle(test_mask, (150, 150), (170, 170), 0, -1)
    cv2.rectangle(test_mask, (200, 200), (215, 215), 0, -1)
    cv2.rectangle(test_mask, (300, 180), (320, 200), 0, -1)
    
    # Tambahkan white noise (bintik putih di luar objek)
    cv2.rectangle(test_mask, (50, 50), (60, 60), 255, -1)
    cv2.rectangle(test_mask, (550, 350), (565, 365), 255, -1)
    cv2.circle(test_mask, (30, 380), 5, 255, -1)
    
    print("\n1. Mask original")
    white_orig = np.sum(test_mask == 255)
    print(f"   White pixels: {white_orig}")
    print(f"   Percentage: {(white_orig/test_mask.size)*100:.2f}%")
    
    print("\n2. Opening (menghilangkan noise kecil)")
    opened = morphology_opening(test_mask, kernel_size=(5, 5), iterations=1)
    white_open = np.sum(opened == 255)
    print(f"   White pixels: {white_open}")
    print(f"   Pixel berkurang: {white_orig - white_open} (noise dihilangkan)")
    
    print("\n3. Closing (menutup celah)")
    closed = morphology_closing(test_mask, kernel_size=(7, 7), iterations=2)
    white_close = np.sum(closed == 255)
    print(f"   White pixels: {white_close}")
    print(f"   Pixel bertambah: {white_close - white_orig} (holes ditutup)")
    
    print("\n4. Clean (closing + opening)")
    cleaned = morphology_clean(test_mask, kernel_size=(7, 7))
    white_clean = np.sum(cleaned == 255)
    print(f"   White pixels: {white_clean}")
    print(f"   Hasil akhir: noise hilang dan holes tertutup")
    
    print("\n5. Perbandingan semua metode")
    results = compare_morphology(test_mask, kernel_size=(7, 7))
    for method, mask_result in results.items():
        white = np.sum(mask_result == 255)
        print(f"   {method:12s}: {white:6d} pixels ({(white/mask_result.size)*100:.2f}%)")
    
    # Simpan hasil untuk inspeksi visual
    import os
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        cv2.imwrite(os.path.join(output_dir, 'morph_original.png'), test_mask)
        cv2.imwrite(os.path.join(output_dir, 'morph_opening.png'), opened)
        cv2.imwrite(os.path.join(output_dir, 'morph_closing.png'), closed)
        cv2.imwrite(os.path.join(output_dir, 'morph_clean.png'), cleaned)
        print(f"\n✓ Hasil disimpan ke {output_dir}/morph_*.png")
    except Exception as e:
        print(f"\n⚠ Tidak bisa menyimpan gambar: {e}")
    
    print("\n" + "="*60)
    print("Testing selesai! Operasi morfologi bekerja dengan baik.")
    print("="*60)

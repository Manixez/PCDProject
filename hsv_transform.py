"""
hsv_transform.py
Modul untuk transformasi RGB ke HSV dan segmentasi warna berbasis kamus warna.
Dapat dijalankan secara standalone untuk testing.
"""
import cv2
import numpy as np


def rgb_to_hsv(img_bgr):
    """
    Konversi gambar BGR (OpenCV format) ke HSV.
    Args:
        img_bgr: numpy array (H, W, 3) dalam format BGR
    Returns:
        hsv: numpy array (H, W, 3) dalam format HSV
             H: 0-180, S: 0-255, V: 0-255
    """
    if img_bgr is None or len(img_bgr.shape) != 3:
        raise ValueError("Input harus berupa gambar BGR 3-channel")
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    return hsv


def segment_by_color_dict(hsv_img, color_dict):
    """
    Segmentasi gambar HSV menggunakan kamus warna.
    
    Args:
        hsv_img: numpy array HSV (H, W, 3)
        color_dict: dict {nama_warna: [(lower_hsv, upper_hsv), ...]}
                    contoh: {'Group_Red': [((0,80,50), (10,255,255)), ...]}
    
    Returns:
        masks: dict {nama_warna: mask_binary}
               mask_binary adalah numpy array (H, W) uint8 dengan nilai 0 atau 255
    """
    if hsv_img is None or len(hsv_img.shape) != 3:
        raise ValueError("Input harus berupa gambar HSV 3-channel")
    
    masks = {}
    for color_name, ranges in color_dict.items():
        # Gabungkan semua range untuk warna yang sama
        combined_mask = np.zeros(hsv_img.shape[:2], dtype=np.uint8)
        
        for (lower, upper) in ranges:
            lower_arr = np.array(lower, dtype=np.uint8)
            upper_arr = np.array(upper, dtype=np.uint8)
            mask = cv2.inRange(hsv_img, lower_arr, upper_arr)
            combined_mask = cv2.bitwise_or(combined_mask, mask)
        
        masks[color_name] = combined_mask
    
    return masks


def visualize_hsv_channels(hsv_img):
    """
    Visualisasi channel H, S, V secara terpisah untuk debugging.
    
    Args:
        hsv_img: numpy array HSV (H, W, 3)
    
    Returns:
        tuple (h_vis, s_vis, v_vis): channel H, S, V dalam format BGR untuk visualisasi
    """
    h, s, v = cv2.split(hsv_img)
    
    # Konversi ke BGR untuk visualisasi yang lebih baik
    h_vis = cv2.cvtColor(h, cv2.COLOR_GRAY2BGR)
    s_vis = cv2.cvtColor(s, cv2.COLOR_GRAY2BGR)
    v_vis = cv2.cvtColor(v, cv2.COLOR_GRAY2BGR)
    
    return h_vis, s_vis, v_vis




# ===== STANDALONE TESTING =====
if __name__ == '__main__':
    import os
    import sys
    
    def test_hsv_transform(image_path):
        """Test HSV transformation dan segmentasi"""
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            print(f"Error: Tidak bisa membuka {image_path}")
            return
        
        print("="*70)
        print("TESTING HSV_TRANSFORM.PY - Transformasi HSV & Segmentasi")
        print("="*70)
        print(f"Gambar: {image_path}")
        print(f"Ukuran: {img.shape}")
        
        # Create output directory
        output_dir = "output_hsv_transform"
        os.makedirs(output_dir, exist_ok=True)
        
        # 1. Convert to HSV
        print("\n[1/4] Konversi RGB -> HSV...")
        hsv = rgb_to_hsv(img)
        print(f"      Shape HSV: {hsv.shape}")
        print(f"      H range: {hsv[:,:,0].min()} - {hsv[:,:,0].max()}")
        print(f"      S range: {hsv[:,:,1].min()} - {hsv[:,:,1].max()}")
        print(f"      V range: {hsv[:,:,2].min()} - {hsv[:,:,2].max()}")
        
        # 2. Visualize HSV channels
        print("\n[2/4] Visualisasi Channel H, S, V...")
        h_vis, s_vis, v_vis = visualize_hsv_channels(hsv)
        
        # Save and show HSV channels
        scale = 0.4
        h_resized = cv2.resize(h_vis, None, fx=scale, fy=scale)
        s_resized = cv2.resize(s_vis, None, fx=scale, fy=scale)
        v_resized = cv2.resize(v_vis, None, fx=scale, fy=scale)
        
        hsv_channels = np.hstack([h_resized, s_resized, v_resized])
        cv2.putText(hsv_channels, "H (Hue)", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(hsv_channels, "S (Saturation)", (h_resized.shape[1] + 10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(hsv_channels, "V (Value)", (h_resized.shape[1]*2 + 10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        cv2.imwrite(os.path.join(output_dir, "1_hsv_channels.jpg"), hsv_channels)
        try:
            cv2.imshow("HSV Channels - Press any key", hsv_channels)
            cv2.waitKey(0)
        except cv2.error:
            print("      (No display, saved to file)")
        
        # 3. Import color dict
        try:
            from color_dict import COLOR_DICT
        except:
            print("      WARNING: color_dict.py tidak ditemukan, gunakan default")
            COLOR_DICT = {
                'Group_Red': [((0, 80, 50), (10, 255, 255)), ((170, 80, 50), (180, 255, 255))],
                'Group_Green': [((35, 60, 40), (85, 255, 255))],
                'Group_Blue': [((90, 60, 40), (140, 255, 255))],
            }
        
        # 4. Segment by color
        print("\n[3/4] Segmentasi berdasarkan Color Dictionary...")
        color_masks = {}
        for color_name, ranges in COLOR_DICT.items():
            combined_mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            for (lower, upper) in ranges:
                mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
                combined_mask = cv2.bitwise_or(combined_mask, mask)
            color_masks[color_name] = combined_mask
            pixel_count = cv2.countNonZero(combined_mask)
            print(f"      {color_name}: {pixel_count:,} pixels")
        
        # Create segmented overlay
        result_img = img.copy()
        color_map = {
            'Group_Red': (0, 0, 255),
            'Group_Pink': (203, 192, 255),
            'Group_Green': (0, 255, 0),
            'Group_Blue': (255, 0, 0),
            'Group_Purple': (255, 0, 255),
        }
        for color_name, mask in color_masks.items():
            if np.sum(mask) > 0:
                color = color_map.get(color_name, (0, 255, 255))
                result_img[mask > 0] = color
        
        # Create comparison
        img_resized = cv2.resize(img, None, fx=scale, fy=scale)
        result_resized = cv2.resize(result_img, None, fx=scale, fy=scale)
        comparison = np.hstack([img_resized, result_resized])
        
        cv2.putText(comparison, "Original", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(comparison, "Segmented", (img_resized.shape[1] + 10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        cv2.imwrite(os.path.join(output_dir, "2_segmentation.jpg"), comparison)
        try:
            cv2.imshow("Segmentation - Press any key", comparison)
            cv2.waitKey(0)
        except cv2.error:
            print("      (No display, saved to file)")
        
        # 5. Show each color mask separately
        print("\n[4/4] Visualisasi per Color Group...")
        for color_name, mask in color_masks.items():
            if cv2.countNonZero(mask) > 0:
                # Create visualization
                mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                overlay = img.copy()
                color = color_map.get(color_name, (0, 255, 255))
                overlay[mask > 0] = color
                extracted = cv2.bitwise_and(img, img, mask=mask)
                
                # Resize and stack
                mask_resized = cv2.resize(mask_bgr, None, fx=scale, fy=scale)
                overlay_resized = cv2.resize(overlay, None, fx=scale, fy=scale)
                extracted_resized = cv2.resize(extracted, None, fx=scale, fy=scale)
                
                result = np.hstack([mask_resized, overlay_resized, extracted_resized])
                
                cv2.putText(result, f"{color_name}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(result, "Mask", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(result, "Overlay", (mask_resized.shape[1] + 10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(result, "Extracted", (mask_resized.shape[1]*2 + 10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                cv2.imwrite(os.path.join(output_dir, f"3_mask_{color_name}.jpg"), result)
                print(f"      {color_name} -> {cv2.countNonZero(mask):,} pixels")
                try:
                    cv2.imshow(f"{color_name} - Press any key", result)
                    cv2.waitKey(0)
                except cv2.error:
                    pass
        
        try:
            cv2.destroyAllWindows()
        except:
            pass
        print(f"\n{'='*70}")
        print(f"✓ Semua hasil disimpan di folder '{output_dir}/'")
        print(f"{'='*70}")
    
    # Test dengan gambar
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        # Default image dari Dataset (relative to this script)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(script_dir, "Dataset", "Untitled.jpeg")
    
    test_hsv_transform(image_path)

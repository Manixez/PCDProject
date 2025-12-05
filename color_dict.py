# Example color dictionary for HSV segmentation
# H: 0-180, S:0-255, V:0-255
# Pink vs Red: Pink punya Saturation lebih rendah (less saturated) dan Value lebih tinggi

COLOR_DICT = {
    'Group_Red': [
        # Merah murni dengan saturasi TINGGI (includes Zee merah gelap)
        # H: 0-10 (lower reds), Saturation: 150-255 (sangat jenuh), Value: 40-255
        ((0, 150, 40), (10, 255, 255)),
        # H: 170-180 (upper reds), Saturation: 150-255, Value: 40-255 (termasuk Zee H=178, S=194, V=138)
        ((170, 150, 40), (180, 255, 255)),
    ],
    'Group_Pink': [
        # Pink = Merah dengan saturasi RENDAH dan brightness TINGGI (cerah/terang)
        # H: 0-10 (lower pink), Saturation: 20-149, Value: 150-255 (terang)
        ((0, 20, 150), (10, 149, 255)),
        # H: 170-180 (upper pink), Saturation: 20-149
        ((170, 20, 150), (180, 149, 255)),
        # Pink juga bisa di range magenta (H: 140-169)
        ((140, 20, 150), (169, 180, 255)),
        # Dark red/maroon untuk Zee (H=178, S=194, V=138) - saturasi tinggi tapi gelap
        ((170, 150, 100), (180, 255, 180)),
    ],
    'Group_Green': [
        ((35, 60, 40), (85, 255, 255)),
    ],
    'Group_Blue': [
        ((90, 60, 40), (140, 255, 255)),
    ],
    'Group_Purple': [
        # Purple/Violet murni (bukan pink)
        ((125, 60, 40), (140, 255, 255)),
    ],
    'Group_Yellow': [
        # Kuning (Milo kuning, Ultra Milk vanilla)
        ((20, 60, 100), (35, 255, 255)),
    ],
    'Group_Brown': [
        # Coklat (Nescafe coklat, Ultra Milk coklat)
        ((10, 60, 40), (25, 200, 200)),
    ],
    'Group_White': [
        # Putih/Cream (Tropicana Slim, Zee putih): low saturation, high value
        ((0, 0, 180), (180, 30, 255)),
    ],
}


# ===== STANDALONE TESTING =====
if __name__ == "__main__":
    import cv2
    import numpy as np
    import os
    import sys
    
    def test_color_dict(image_path):
        """Test dan visualisasi setiap color group"""
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            print(f"Error: Tidak bisa membuka {image_path}")
            return
        
        print("="*70)
        print(f"TESTING COLOR_DICT.PY - Visualisasi Color Groups")
        print("="*70)
        print(f"Gambar: {image_path}")
        print(f"Ukuran: {img.shape}")
        
        # Convert to HSV
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Create output directory
        output_dir = "output_color_dict"
        os.makedirs(output_dir, exist_ok=True)
        
        # Test setiap color group
        for color_name, color_ranges in COLOR_DICT.items():
            print(f"\n{'='*70}")
            print(f"Testing: {color_name}")
            print(f"{'='*70}")
            
            # Create combined mask for this color
            combined_mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            
            for i, (lower, upper) in enumerate(color_ranges):
                mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
                combined_mask = cv2.bitwise_or(combined_mask, mask)
                pixel_count = cv2.countNonZero(mask)
                print(f"  Range {i+1}: H[{lower[0]:3d}-{upper[0]:3d}] "
                      f"S[{lower[1]:3d}-{upper[1]:3d}] "
                      f"V[{lower[2]:3d}-{upper[2]:3d}] "
                      f"-> {pixel_count:,} pixels")
            
            total_pixels = cv2.countNonZero(combined_mask)
            print(f"  TOTAL: {total_pixels:,} pixels")
            
            if total_pixels == 0:
                print(f"  SKIP: Tidak ada pixel terdeteksi untuk {color_name}")
                continue
            
            # Create visualization
            # 1. Binary mask
            mask_vis = combined_mask.copy()
            
            # 2. Colored overlay
            overlay = img.copy()
            overlay[combined_mask > 0] = [0, 255, 0]  # Green overlay
            
            # 3. Extracted region (only show detected color)
            extracted = cv2.bitwise_and(img, img, mask=combined_mask)
            
            # 4. Contours for this color
            contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contour_img = img.copy()
            cv2.drawContours(contour_img, contours, -1, (0, 255, 0), 2)
            
            # Add info text
            print(f"  Kontur terdeteksi: {len(contours)}")
            for idx, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                if area > 100:  # Filter small noise
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = h / w if w > 0 else 0
                    cv2.rectangle(contour_img, (x, y), (x+w, y+h), (255, 0, 0), 2)
                    text = f"A:{int(area)} AR:{aspect_ratio:.2f}"
                    cv2.putText(contour_img, text, (x, y-5), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
                    print(f"    #{idx+1}: Area={int(area):,}, W={w}, H={h}, AR={aspect_ratio:.2f}")
            
            # Stack horizontally
            h, w = img.shape[:2]
            mask_vis_bgr = cv2.cvtColor(mask_vis, cv2.COLOR_GRAY2BGR)
            
            # Resize untuk display yang lebih baik
            scale = 0.4
            display_h, display_w = int(h * scale), int(w * scale)
            
            row1 = np.hstack([
                cv2.resize(img, (display_w, display_h)),
                cv2.resize(mask_vis_bgr, (display_w, display_h))
            ])
            row2 = np.hstack([
                cv2.resize(overlay, (display_w, display_h)),
                cv2.resize(contour_img, (display_w, display_h))
            ])
            result = np.vstack([row1, row2])
            
            # Add labels
            cv2.putText(result, "Original", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(result, "Mask", (display_w + 10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(result, "Overlay", (10, display_h + 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(result, f"Contours ({len(contours)})", (display_w + 10, display_h + 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(result, f"{color_name}: {total_pixels:,} pixels", (10, display_h*2 - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            # Save
            output_path = os.path.join(output_dir, f"{color_name}.jpg")
            cv2.imwrite(output_path, result)
            print(f"  Saved: {output_path}")
            
            # Show window (skip if no display available)
            try:
                cv2.imshow(f"{color_name} - Press any key to continue", result)
                cv2.waitKey(0)
            except cv2.error:
                print(f"  (No display available, output saved to file)")
        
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
        image_path = os.path.join(script_dir, "Dataset", "Untitled3.jpeg")
    
    test_color_dict(image_path)

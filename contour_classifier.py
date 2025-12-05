"""
contour_classifier.py
Modul untuk deteksi kontur dan klasifikasi produk berdasarkan warna + ukuran.
Dapat dijalankan secara standalone untuk testing.
"""
import cv2
import numpy as np


# DATABASE PRODUK: Rules untuk klasifikasi berdasarkan warna + ukuran
# Disesuaikan dengan dataset kulkas YANG SEBENARNYA
PRODUCT_RULES = {
    # ===== RED GROUP (Teh Botol merah terang, Teh Kotak varian merah) =====
    'Teh Botol': {
        'color_group': 'Group_Red',
        'min_area': 300,
        'max_area': 8000,  # Reduced from 100000 to avoid detecting large stacks as single product
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 3.0,
    },
    'Teh Kotak': {
        'color_group': 'Group_Red',
        'min_area': 300,
        'max_area': 10000,
        'aspect_ratio_min': 0.2,
        'aspect_ratio_max': 3.0,
    },
    
    # ===== PINK GROUP (Greenfields Strawberry, Zee merah gelap, Teh Kotak pink) =====
    'Greenfields Strawberry': {
        'color_group': 'Group_Pink',
        'min_area': 300,
        'max_area': 20000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 6.0,
    },
    'Zee': {
        'color_group': 'Group_Pink',
        'min_area': 150,
        'max_area': 6000,
        'aspect_ratio_min': 0.15,
        'aspect_ratio_max': 3.0,
    },
    'Teh Kotak': {
        'color_group': 'Group_Pink',
        'min_area': 300,
        'max_area': 10000,
        'aspect_ratio_min': 0.2,
        'aspect_ratio_max': 3.0,
    },
    
    # ===== BLUE GROUP (Greenfields Original Biru) =====
    'Greenfields Original': {
        'color_group': 'Group_Blue',
        'min_area': 300,
        'max_area': 15000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 8.0,
    },
    
    # ===== PURPLE GROUP (Teh Kotak Blackcurrant, Teh Kotak Leci) =====
    'Teh Kotak': {
        'color_group': 'Group_Purple',
        'min_area': 300,
        'max_area': 10000,
        'aspect_ratio_min': 0.2,
        'aspect_ratio_max': 3.0,
    },
    
    # ===== YELLOW GROUP (Teh Kotak) =====
    'Teh Kotak': {
        'color_group': 'Group_Yellow',
        'min_area': 300,
        'max_area': 10000,
        'aspect_ratio_min': 0.2,
        'aspect_ratio_max': 3.0,
    },
    
    # ===== BROWN GROUP (Greenfields Coklat, Kapal Api, Good Day, ABC Kopi, Teh Kotak Coklat) =====
    'Greenfields Coklat': {
        'color_group': 'Group_Brown',
        'min_area': 300,
        'max_area': 15000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 4.0,
    },
    'Teh Kotak': {
        'color_group': 'Group_Brown',
        'min_area': 300,
        'max_area': 10000,
        'aspect_ratio_min': 0.2,
        'aspect_ratio_max': 3.0,
    },
    'Kapal Api Signature': {
        'color_group': 'Group_Brown',
        'min_area': 200,
        'max_area': 60000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 4.0,
    },
    'Kapal Api White Coffee': {
        'color_group': 'Group_Brown',
        'min_area': 200,
        'max_area': 60000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 4.0,
    },
    'Good Day': {
        'color_group': 'Group_Brown',
        'min_area': 200,
        'max_area': 5000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 4.0,
    },
    'ABC Kopi': {
        'color_group': 'Group_Brown',
        'min_area': 200,
        'max_area': 5000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 4.0,
    },
    
    # ===== WHITE/GRAY GROUP (Tropicana Slim/Zee Putih) =====
    'Tropicana Slim': {
        'color_group': 'Group_White',
        'min_area': 200,
        'max_area': 10000,
        'aspect_ratio_min': 0.3,
        'aspect_ratio_max': 5.0,
    },
}


def find_contours(mask):
    """
    Temukan kontur dari binary mask.
    
    Args:
        mask: binary mask (numpy array H×W, dtype uint8)
    
    Returns:
        contours: list of contours
        hierarchy: hierarchy information
    """
    if mask is None or len(mask.shape) != 2:
        raise ValueError("Input harus berupa binary mask 2D")
    
    contours, hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return contours, hierarchy


def classify_contour_by_shape(contour, color_group='Unknown', min_area=300):
    """
    Klasifikasi kontur menjadi produk spesifik berdasarkan warna + ukuran.
    
    Args:
        contour: single contour (numpy array)
        color_group: nama color group ('Group_Red', 'Group_Green', dll)
        min_area: area minimum untuk dianggap valid
    
    Returns:
        classification: dict dengan info:
            - 'product_name': nama produk (misal 'Coca Cola', 'Sprite')
            - 'area': luas kontur
            - 'aspect_ratio': w/h
            - 'bbox': (x, y, w, h)
            - 'confidence': tingkat kepercayaan (0-1)
    """
    area = cv2.contourArea(contour)
    
    if area < min_area:
        return {
            'product_name': None,
            'area': area,
            'aspect_ratio': 0,
            'bbox': (0, 0, 0, 0),
            'confidence': 0.0,
            'color_group': color_group
        }
    
    x, y, w, h = cv2.boundingRect(contour)
    aspect_ratio = w / float(h) if h > 0 else 0
    
    # Cari produk yang cocok berdasarkan warna + ukuran
    best_match = None
    best_confidence = 0.0
    
    for product_name, rules in PRODUCT_RULES.items():
        # Check warna
        if rules['color_group'] != color_group:
            continue
        
        # Check area
        if area < rules['min_area'] or area > rules['max_area']:
            continue
        
        # Check aspect ratio
        if aspect_ratio < rules['aspect_ratio_min'] or aspect_ratio > rules['aspect_ratio_max']:
            continue
        
        # Hitung confidence: seberapa pas di tengah range
        area_mid = (rules['min_area'] + rules['max_area']) / 2
        area_range = rules['max_area'] - rules['min_area']
        area_score = 1.0 - min(abs(area - area_mid) / area_range, 1.0)
        
        ar_mid = (rules['aspect_ratio_min'] + rules['aspect_ratio_max']) / 2
        ar_range = rules['aspect_ratio_max'] - rules['aspect_ratio_min']
        ar_score = 1.0 - min(abs(aspect_ratio - ar_mid) / ar_range, 1.0) if ar_range > 0 else 1.0
        
        confidence = (area_score + ar_score) / 2
        
        if confidence > best_confidence:
            best_confidence = confidence
            best_match = product_name
    
    # Jika tidak ada match, gunakan generic label
    if best_match is None:
        # Fallback ke klasifikasi bentuk sederhana
        if aspect_ratio < 0.5:
            best_match = f'{color_group} (Tall)'
        elif aspect_ratio > 2.0:
            best_match = f'{color_group} (Wide)'
        else:
            best_match = f'{color_group} (Square)'
        best_confidence = 0.0
    
    return {
        'product_name': best_match,
        'area': area,
        'aspect_ratio': aspect_ratio,
        'bbox': (x, y, w, h),
        'confidence': best_confidence,
        'color_group': color_group
    }


def classify_all_contours(contours, color_group='Unknown', min_area=300):
    """
    Klasifikasi semua kontur yang diberikan.
    
    Args:
        contours: list of contours
        color_group: nama color group untuk semua contours
        min_area: area minimum
    
    Returns:
        classifications: list of classification dicts
    """
    results = []
    for i, cnt in enumerate(contours):
        result = classify_contour_by_shape(cnt, color_group, min_area)
        result['contour_id'] = i
        if result['product_name']:  # Hanya tambahkan jika valid
            results.append(result)
    return results


def merge_overlapping_boxes(classifications, iou_threshold=0.3, distance_threshold=50):
    """
    Gabungkan bounding box yang overlap atau berdekatan.
    Berguna untuk produk multi-warna yang terdeteksi sebagai beberapa objek.
    
    Args:
        classifications: list hasil dari classify_all_contours
        iou_threshold: minimum IoU untuk dianggap overlap (0-1)
        distance_threshold: jarak maksimal antar box untuk digabung (pixels)
    
    Returns:
        merged_classifications: list setelah merge
    """
    if not classifications:
        return []
    
    def calculate_iou(box1, box2):
        """Hitung Intersection over Union (IoU) antara 2 box"""
        x1, y1, w1, h1 = box1
        x2, y2, w2, h2 = box2
        
        # Koordinat intersection
        xi1 = max(x1, x2)
        yi1 = max(y1, y2)
        xi2 = min(x1 + w1, x2 + w2)
        yi2 = min(y1 + h1, y2 + h2)
        
        inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
        
        box1_area = w1 * h1
        box2_area = w2 * h2
        union_area = box1_area + box2_area - inter_area
        
        return inter_area / union_area if union_area > 0 else 0
    
    def calculate_distance(box1, box2):
        """Hitung jarak terdekat antara 2 box"""
        x1, y1, w1, h1 = box1
        x2, y2, w2, h2 = box2
        
        # Center points
        cx1, cy1 = x1 + w1/2, y1 + h1/2
        cx2, cy2 = x2 + w2/2, y2 + h2/2
        
        return ((cx1 - cx2)**2 + (cy1 - cy2)**2)**0.5
    
    def merge_two_boxes(cls1, cls2):
        """Gabungkan 2 classification menjadi 1"""
        x1, y1, w1, h1 = cls1['bbox']
        x2, y2, w2, h2 = cls2['bbox']
        
        # Bounding box yang mengelilingi keduanya
        x = min(x1, x2)
        y = min(y1, y2)
        w = max(x1 + w1, x2 + w2) - x
        h = max(y1 + h1, y2 + h2) - y
        
        # Pilih product_name dengan confidence lebih tinggi
        if cls1['confidence'] >= cls2['confidence']:
            product_name = cls1['product_name']
            color_group = cls1['color_group']
        else:
            product_name = cls2['product_name']
            color_group = cls2['color_group']
        
        return {
            'product_name': product_name,
            'bbox': (x, y, w, h),
            'area': w * h,
            'aspect_ratio': w / h if h > 0 else 0,
            'confidence': max(cls1['confidence'], cls2['confidence']),
            'color_group': color_group,
            'merged': True
        }
    
    # Copy list untuk dimodifikasi
    merged = list(classifications)
    changed = True
    
    while changed:
        changed = False
        i = 0
        while i < len(merged):
            j = i + 1
            while j < len(merged):
                iou = calculate_iou(merged[i]['bbox'], merged[j]['bbox'])
                dist = calculate_distance(merged[i]['bbox'], merged[j]['bbox'])
                
                # Jika overlap atau sangat dekat, gabungkan
                if iou > iou_threshold or dist < distance_threshold:
                    merged[i] = merge_two_boxes(merged[i], merged[j])
                    merged.pop(j)
                    changed = True
                else:
                    j += 1
            i += 1
    
    return merged


def filter_contours_by_label(classifications, target_label):
    """
    Filter kontur berdasarkan label tertentu.
    
    Args:
        classifications: list hasil dari classify_all_contours
        target_label: 'tall', 'wide', atau 'square'
    
    Returns:
        filtered: list classifications yang sesuai label
    """
    return [c for c in classifications if c['label'] == target_label]


def visualize_contours_with_labels(img, classifications, thickness=2):
    """
    Gambar kontur dan label produk pada gambar.
    
    Args:
        img: gambar BGR
        classifications: list hasil dari classify_all_contours
        thickness: ketebalan garis
    
    Returns:
        annotated_img: gambar dengan bbox dan nama produk
    """
    result = img.copy()
    
    for cls in classifications:
        if cls['product_name'] is None:
            continue
        
        x, y, w, h = cls['bbox']
        product_name = cls['product_name']
        confidence = cls['confidence']
        
        # Warna berdasarkan color group
        color_group = cls.get('color_group', 'Unknown')
        if 'Red' in color_group:
            color = (0, 0, 255)  # Merah
        elif 'Pink' in color_group:
            color = (203, 192, 255)  # Pink (BGR format)
        elif 'Green' in color_group:
            color = (0, 255, 0)  # Hijau
        elif 'Blue' in color_group:
            color = (255, 0, 0)  # Biru
        elif 'Purple' in color_group:
            color = (255, 0, 255)  # Ungu
        elif 'Yellow' in color_group:
            color = (0, 255, 255)  # Kuning
        elif 'Brown' in color_group:
            color = (19, 69, 139)  # Coklat (BGR)
        else:
            color = (128, 128, 128)  # Abu-abu (Unknown)
        
        # Gambar bounding box
        cv2.rectangle(result, (x, y), (x+w, y+h), color, thickness)
        
        # Label dengan confidence
        if confidence > 0:
            label_text = f"{product_name} ({confidence*100:.0f}%)"
        else:
            label_text = product_name
        
        # Background untuk text
        (text_w, text_h), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        cv2.rectangle(result, (x, y-text_h-8), (x+text_w+4, y), color, -1)
        cv2.putText(result, label_text, (x+2, y-5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    return result


# ===== STANDALONE TESTING =====
if __name__ == '__main__':
    import os
    import sys
    from color_dict import COLOR_DICT
    from hsv_transform import rgb_to_hsv
    from morphology import morphology_clean
    
    # Color map untuk visualisasi
    COLOR_MAP = {
        'Group_Red': (0, 0, 255),
        'Group_Pink': (203, 192, 255),
        'Group_Green': (0, 255, 0),
        'Group_Blue': (255, 0, 0),
        'Group_Purple': (255, 0, 255),
        'Group_Yellow': (0, 255, 255),
        'Group_Brown': (19, 69, 139),
        'Group_White': (255, 255, 255),
    }
    
    def test_contour_classifier(image_path, min_area=100, merge_enabled=True):
        """Test contour detection dan klasifikasi produk"""
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            print(f"Error: Tidak bisa membuka {image_path}")
            return
        
        print("="*70)
        print("TESTING CONTOUR_CLASSIFIER.PY - Deteksi & Klasifikasi")
        print("="*70)
        print(f"Gambar: {image_path}")
        print(f"Min Area: {min_area}")
        print(f"Merge Multi-Color: {merge_enabled}")
        
        # Create output directory
        output_dir = "output_contour_classifier"
        os.makedirs(output_dir, exist_ok=True)
        
        # 1. Convert to HSV and segment
        print("\n[1/3] Konversi HSV & Segmentasi...")
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        color_masks = {}
        for color_name, ranges in COLOR_DICT.items():
            combined_mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            for (lower, upper) in ranges:
                mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
                combined_mask = cv2.bitwise_or(combined_mask, mask)
            color_masks[color_name] = combined_mask
        
        # 2. Process each color
        all_boxes = []
        
        print("\n[2/3] Deteksi Kontur per Warna...")
        for color_name, mask in color_masks.items():
            # Clean mask
            cleaned_mask = morphology_clean(mask)
            
            # Find contours
            contours, _ = cv2.findContours(cleaned_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if len(contours) == 0:
                continue
            
            print(f"\n  {color_name}: {len(contours)} contours")
            
            # Visualize this color's contours
            color_result = img.copy()
            valid_count = 0
            
            for idx, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                
                if area < min_area:
                    continue
                
                valid_count += 1
                
                # Get bounding box
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = h / w if w > 0 else 0
                
                # Classify
                cls = classify_contour_by_shape(contour, color_name)
                product_name = cls['product_name']
                confidence = cls['confidence']
                
                # Draw on color-specific image
                cv2.drawContours(color_result, [contour], -1, (0, 255, 0), 2)
                cv2.rectangle(color_result, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
                # Detail text
                text_y = y - 10
                cv2.putText(color_result, f"{product_name}", (x, text_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                cv2.putText(color_result, f"A:{int(area)}", (x, text_y + 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
                cv2.putText(color_result, f"AR:{aspect_ratio:.2f}", (x, text_y + 35), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
                cv2.putText(color_result, f"C:{confidence:.0%}", (x, text_y + 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
                
                # Print details
                print(f"    #{idx+1}: {product_name} (Conf:{confidence:.0%})")
                print(f"         Area={int(area)}, W={w}, H={h}, AR={aspect_ratio:.2f}")
                
                # Store box
                all_boxes.append((x, y, w, h, color_name, confidence, product_name))
            
            # Save color-specific result
            if valid_count > 0:
                cv2.imwrite(os.path.join(output_dir, f"contours_{color_name}.jpg"), color_result)
                print(f"    Valid objects: {valid_count}")
                try:
                    cv2.imshow(f"{color_name} - Press any key", color_result)
                    cv2.waitKey(0)
                except cv2.error:
                    pass
        
        # 3. Merge multi-color products
        print(f"\n[3/3] Klasifikasi Final...")
        print(f"  Total boxes sebelum merge: {len(all_boxes)}")
        
        detected_products = {}
        
        if merge_enabled and len(all_boxes) > 1:
            # Convert to mergeable format
            boxes_to_merge = [(x, y, w, h, color, conf) for x, y, w, h, color, conf, _ in all_boxes]
            
            # Simple merge algorithm
            merged_boxes = []
            used = [False] * len(boxes_to_merge)
            
            for i in range(len(boxes_to_merge)):
                if used[i]:
                    continue
                
                x1, y1, w1, h1, c1, conf1 = boxes_to_merge[i]
                current = boxes_to_merge[i]
                used[i] = True
                
                for j in range(i+1, len(boxes_to_merge)):
                    if used[j]:
                        continue
                    
                    x2, y2, w2, h2, c2, conf2 = boxes_to_merge[j]
                    
                    # Check overlap
                    xi1 = max(x1, x2)
                    yi1 = max(y1, y2)
                    xi2 = min(x1+w1, x2+w2)
                    yi2 = min(y1+h1, y2+h2)
                    
                    inter_area = max(0, xi2-xi1) * max(0, yi2-yi1)
                    union_area = w1*h1 + w2*h2 - inter_area
                    iou = inter_area / union_area if union_area > 0 else 0
                    
                    # Check distance
                    cx1, cy1 = x1+w1/2, y1+h1/2
                    cx2, cy2 = x2+w2/2, y2+h2/2
                    dist = ((cx1-cx2)**2 + (cy1-cy2)**2)**0.5
                    
                    if iou > 0.3 or dist < 50:
                        # Merge
                        x1 = min(x1, x2)
                        y1 = min(y1, y2)
                        w1 = max(x1+w1, x2+w2) - x1
                        h1 = max(y1+h1, y2+h2) - y1
                        conf1 = max(conf1, conf2)
                        current = (x1, y1, w1, h1, c1, conf1)
                        used[j] = True
                
                merged_boxes.append(current)
            
            print(f"  Total boxes setelah merge: {len(merged_boxes)}")
            
            # Re-classify merged boxes
            final_result = img.copy()
            
            for idx, (x, y, w, h, color, conf) in enumerate(merged_boxes):
                # Create contour from bounding box for re-classification
                box_contour = np.array([[[x, y]], [[x+w, y]], [[x+w, y+h]], [[x, y+h]]])
                cls = classify_contour_by_shape(box_contour, color)
                product_name = cls['product_name']
                
                area = w * h
                aspect_ratio = h / w if w > 0 else 0
                
                # Draw
                color_bgr = COLOR_MAP.get(color, (128, 128, 128))
                cv2.rectangle(final_result, (x, y), (x+w, y+h), color_bgr, 3)
                
                # Text
                text_y = y - 10
                cv2.putText(final_result, f"{product_name}", (x, text_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_bgr, 2)
                cv2.putText(final_result, f"A:{int(area)} AR:{aspect_ratio:.2f}", (x, text_y + 25), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_bgr, 1)
                
                # Count products
                detected_products[product_name] = detected_products.get(product_name, 0) + 1
                
                print(f"  #{idx+1} {product_name} ({color})")
                print(f"      Area={int(area)}, W={w}, H={h}, AR={aspect_ratio:.2f}")
        else:
            # No merge, use original boxes
            final_result = img.copy()
            
            for idx, (x, y, w, h, color, conf, product_name) in enumerate(all_boxes):
                area = w * h
                aspect_ratio = h / w if w > 0 else 0
                
                color_bgr = COLOR_MAP.get(color, (128, 128, 128))
                cv2.rectangle(final_result, (x, y), (x+w, y+h), color_bgr, 3)
                
                text_y = y - 10
                cv2.putText(final_result, f"{product_name}", (x, text_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_bgr, 2)
                cv2.putText(final_result, f"A:{int(area)} AR:{aspect_ratio:.2f}", (x, text_y + 25), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_bgr, 1)
                
                detected_products[product_name] = detected_products.get(product_name, 0) + 1
        
        # 4. Summary
        print(f"\n{'='*70}")
        print("RINGKASAN PRODUK TERDETEKSI:")
        print(f"{'='*70}")
        for product, count in sorted(detected_products.items()):
            print(f"  {product}: {count} buah")
        
        # Save final result
        cv2.imwrite(os.path.join(output_dir, "final_classification.jpg"), final_result)
        
        # Create comparison
        scale = 0.5
        img_resized = cv2.resize(img, None, fx=scale, fy=scale)
        final_resized = cv2.resize(final_result, None, fx=scale, fy=scale)
        comparison = np.hstack([img_resized, final_resized])
        
        cv2.putText(comparison, "Original", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(comparison, "Classified", (img_resized.shape[1] + 10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Add product summary to image
        y_offset = 60
        for product, count in sorted(detected_products.items()):
            cv2.putText(comparison, f"{product}: {count}", 
                       (img_resized.shape[1] + 10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            y_offset += 20
        
        cv2.imwrite(os.path.join(output_dir, "comparison.jpg"), comparison)
        try:
            cv2.imshow("Final Result - Press any key to close", comparison)
            cv2.waitKey(0)
        except cv2.error:
            print("\n  (No display available, all outputs saved to files)")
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
    
    # Parse arguments
    min_area = 100
    merge_enabled = True
    
    if len(sys.argv) > 2:
        min_area = int(sys.argv[2])
    if len(sys.argv) > 3:
        merge_enabled = sys.argv[3].lower() in ['true', '1', 'yes']
    
    test_contour_classifier(image_path, min_area, merge_enabled)

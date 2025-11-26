import cv2
import numpy as np


def preprocess(img, max_size=1024):
    """Resize image to have max dimension = max_size while keeping aspect ratio, and apply mild blur."""
    h, w = img.shape[:2]
    scale = 1.0
    if max(h, w) > max_size:
        scale = max_size / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    img_blur = cv2.GaussianBlur(img, (3, 3), 0)
    return img_blur, scale


def segment_by_threshold(img_gray, method='adaptive'):
    """Segment image into a binary mask using thresholding.
    method: 'adaptive' or 'otsu' or 'global'
    """
    if method == 'adaptive':
        th = cv2.adaptiveThreshold(img_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY_INV, 31, 10)
    elif method == 'otsu':
        _, th = cv2.threshold(img_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    else:
        _, th = cv2.threshold(img_gray, 127, 255, cv2.THRESH_BINARY_INV)
    return th


def rgb_to_hsv(img_bgr):
    """Convert BGR image to HSV (returns HSV image)."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    return hsv


def segment_by_color_dict(hsv_img, color_dict):
    """Segment hsv_img using a color dictionary.
    color_dict: dict of name -> list of (lower_hsv, upper_hsv) tuples (values in H:0-180, S:0-255, V:0-255)
    Returns a dict name -> mask (binary uint8)
    """
    masks = {}
    for name, ranges in color_dict.items():
        accum = np.zeros(hsv_img.shape[:2], dtype=np.uint8)
        for (lo, hi) in ranges:
            lo = np.array(lo, dtype=np.uint8)
            hi = np.array(hi, dtype=np.uint8)
            m = cv2.inRange(hsv_img, lo, hi)
            accum = cv2.bitwise_or(accum, m)
        masks[name] = accum
    return masks


def classify_contour_by_shape(cnt, min_area=300):
    """Simple heuristic classifier based on contour area and aspect ratio.
    Returns a label like 'tall', 'wide', or 'square' or None if too small.
    """
    area = cv2.contourArea(cnt)
    if area < min_area:
        return None
    x, y, w, h = cv2.boundingRect(cnt)
    ar = w / float(h)
    # heuristics
    if ar < 0.5:
        return 'tall'
    elif ar > 2.0:
        return 'wide'
    else:
        return 'square'


def morph_clean(mask, kernel_size=(7, 7)):
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, kernel_size)
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel, iterations=1)
    return opened


def find_candidate_bboxes(mask, min_area=500, max_area_ratio=0.5):
    """Find bounding boxes from mask. Returns list of (x,y,w,h)"""
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    h, w = mask.shape[:2]
    bboxes = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue
        x, y, ww, hh = cv2.boundingRect(cnt)
        if area > max_area_ratio * (w * h):
            continue
        # Optional aspect ratio filter
        ar = ww / float(hh)
        bboxes.append((x, y, ww, hh))
    # sort by x coordinate (left to right)
    bboxes = sorted(bboxes, key=lambda b: b[0])
    return bboxes


def extract_rois(img, bboxes, pad=5):
    """Crop ROIs from image given bboxes. Returns list of crops and adjusted boxes."""
    h, w = img.shape[:2]
    crops = []
    adj_boxes = []
    for (x, y, ww, hh) in bboxes:
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(w, x + ww + pad)
        y2 = min(h, y + hh + pad)
        crops.append(img[y1:y2, x1:x2].copy())
        adj_boxes.append((x1, y1, x2 - x1, y2 - y1))
    return crops, adj_boxes


if __name__ == '__main__':
    print('Pipeline module - lightweight tests')
    # create a dummy image and test functions
    dummy = np.zeros((600, 800, 3), dtype=np.uint8)
    cv2.rectangle(dummy, (50, 100), (200, 400), (255, 255, 255), -1)
    img_blur, _ = preprocess(dummy, max_size=800)
    gray = cv2.cvtColor(img_blur, cv2.COLOR_BGR2GRAY)
    mask = segment_by_threshold(gray)
    clean = morph_clean(mask)
    bboxes = find_candidate_bboxes(clean, min_area=100)
    crops, adj = extract_rois(dummy, bboxes)
    print('Found', len(bboxes), 'bboxes')

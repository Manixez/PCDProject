import numpy as np
import cv2
from pipeline import preprocess, segment_by_threshold, morph_clean, find_candidate_bboxes, extract_rois


def test_pipeline_smoke():
    # synthetic image with two rectangles
    img = np.zeros((600, 800, 3), dtype=np.uint8)
    cv2.rectangle(img, (50, 100), (200, 400), (255, 255, 255), -1)
    cv2.rectangle(img, (300, 150), (450, 450), (255, 255, 255), -1)
    img_p, _ = preprocess(img, max_size=800)
    gray = cv2.cvtColor(img_p, cv2.COLOR_BGR2GRAY)
    mask = segment_by_threshold(gray, method='otsu')
    clean = morph_clean(mask)
    bboxes = find_candidate_bboxes(clean, min_area=100)
    assert len(bboxes) >= 2
    crops, adj = extract_rois(img_p, bboxes)
    assert len(crops) >= 2

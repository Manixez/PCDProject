import numpy as np
import cv2
from pipeline import preprocess, rgb_to_hsv, segment_by_color_dict, morph_clean, find_candidate_bboxes
from color_dict import COLOR_DICT


def test_hsv_segmentation():
    # create synthetic image with a red rectangle and blue rectangle
    img = np.zeros((400, 600, 3), dtype=np.uint8)
    # OpenCV uses BGR
    cv2.rectangle(img, (50, 50), (200, 350), (0, 0, 255), -1)  # red in BGR
    cv2.rectangle(img, (300, 80), (500, 300), (255, 0, 0), -1)  # blue in BGR
    img_p, _ = preprocess(img, max_size=800)
    hsv = rgb_to_hsv(img_p)
    masks = segment_by_color_dict(hsv, COLOR_DICT)
    assert 'Group_Red' in masks and 'Group_Blue' in masks
    # morph and find bboxes
    red_clean = morph_clean(masks['Group_Red'], kernel_size=(5,5))
    bboxes = find_candidate_bboxes(red_clean, min_area=100)
    assert len(bboxes) >= 1

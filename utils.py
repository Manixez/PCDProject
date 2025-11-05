import numpy as np
import cv2


def numpy_to_qimage(img):
    """Convert a BGR or grayscale numpy image to QImage-compatible format (RGB888)."""
    # Lazy import to avoid requiring PyQt during unit-tests
    from PyQt5.QtGui import QImage

    if img is None:
        return QImage()
    if len(img.shape) == 2:
        h, w = img.shape
        bytes_per_line = w
        qimg = QImage(img.data, w, h, bytes_per_line, QImage.Format_Grayscale8)
        return qimg
    h, w, ch = img.shape
    assert ch == 3
    # convert BGR -> RGB
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    bytes_per_line = 3 * w
    qimg = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
    return qimg


def apply_highlight_mask(original_img, boxes, selected_idxs):
    """Return an image where selected boxes remain in color and other boxes are darkened (grayscale).
    boxes: list of (x,y,w,h)
    selected_idxs: set or list of indices to keep
    """
    img = original_img.copy()
    overlay = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    mask = np.zeros(img.shape[:2], dtype=np.uint8)
    for i, (x, y, w, h) in enumerate(boxes):
        if i in selected_idxs:
            mask[y:y+h, x:x+w] = 255
    # combine
    result = np.where(mask[..., None] == 255, img, overlay)
    result = result.astype(np.uint8)
    return result

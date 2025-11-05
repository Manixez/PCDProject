import pytesseract
import cv2
import numpy as np
import re
from difflib import get_close_matches


def ocr_image(img, lang='eng', psm=6):
    """Run pytesseract OCR on an image (numpy BGR or gray). Returns raw text."""
    # ensure grayscale
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img
    # simple preprocessing
    gray = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    config = f'--psm {psm} -l {lang}'
    text = pytesseract.image_to_string(th, config=config)
    return text


def clean_text(text):
    # remove non-alphanumeric (keep spaces), collapse spaces
    if text is None:
        return ''
    s = text.strip()
    s = re.sub(r'[^A-Za-z0-9\s]', '', s)
    s = re.sub(r'\s+', ' ', s)
    return s.upper()


def match_brand(text, brands_list, cutoff=0.6):
    """Attempt to match OCR text to a known brand list. Returns best match or None."""
    if not text:
        return None, 0.0
    cleaned = clean_text(text)
    # try exact
    for b in brands_list:
        if cleaned.find(b.upper()) >= 0:
            return b, 1.0
    # use get_close_matches on words
    words = cleaned.split()
    candidates = []
    for w in words:
        matches = get_close_matches(w, [b.upper() for b in brands_list], n=1, cutoff=cutoff)
        if matches:
            # find original brand name for matched uppercase
            for b in brands_list:
                if b.upper() == matches[0]:
                    candidates.append((b, 0.8))
    if candidates:
        return candidates[0]
    return None, 0.0


if __name__ == '__main__':
    # quick smoke test (requires pytesseract installed)
    try:
        sample = np.zeros((100, 300), dtype=np.uint8)
        print('OCR test (empty image) ->', ocr_image(sample))
    except Exception as e:
        print('OCR module test skipped (pytesseract not available):', e)

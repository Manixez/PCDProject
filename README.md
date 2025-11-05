Bottle Label Segmentation & OCR (prototype)

Overview
--------
This small prototype demonstrates a desktop PyQt application that:
- Lets user upload a photo (e.g., a fridge shelf with multiple drinks)
- Runs segmentation (threshold + morphology) to find candidate label regions
- Runs OCR (pytesseract) on each candidate and attempts to match against a small brand list
- Presents detected regions and allows manual labeling if OCR fails
- Highlights selected brand(s) while darkening others

Requirements
------------
- Python 3.8+
- System-level Tesseract installed (Ubuntu: sudo apt install tesseract-ocr)
- Install Python deps:

```bash
pip install -r requirements.txt
```

How to run
----------
From the `Tubes/Kode` directory:

```bash
python main.py
```

Notes & next steps
------------------
- The segmentation pipeline is simple; for more robust detection use a trained object detector (YOLOv5/YOLOv8)
- OCR performance depends on image quality; consider deskewing, super-resolution, or interactive crop corrections
- Add persistence for user-labeled crops to build a small training set

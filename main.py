import sys
import os
import cv2
import numpy as np
from PyQt5 import QtWidgets, QtGui, QtCore

from pipeline import preprocess, segment_by_threshold, morph_clean, find_candidate_bboxes, extract_rois
from ocr_utils import ocr_image, clean_text, match_brand
from utils import numpy_to_qimage, apply_highlight_mask


class ManualLabelDialog(QtWidgets.QDialog):
    def __init__(self, crop, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Manual Label')
        self.crop = crop
        self.resize(400, 300)
        layout = QtWidgets.QVBoxLayout()
        self.label_img = QtWidgets.QLabel()
        qimg = numpy_to_qimage(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
        pix = QtGui.QPixmap.fromImage(qimg).scaledToWidth(300, QtCore.Qt.SmoothTransformation)
        self.label_img.setPixmap(pix)
        layout.addWidget(self.label_img)
        self.input = QtWidgets.QLineEdit()
        self.input.setPlaceholderText('Type brand name...')
        layout.addWidget(self.input)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)
        self.setLayout(layout)

    def label(self):
        return self.input.text().strip()


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Bottle Label Segmentation & OCR')
        self.resize(1000, 700)
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QHBoxLayout()
        central.setLayout(layout)

        left = QtWidgets.QVBoxLayout()
        right = QtWidgets.QVBoxLayout()
        layout.addLayout(left, 3)
        layout.addLayout(right, 1)

        # Image display
        self.image_label = QtWidgets.QLabel('No image loaded')
        self.image_label.setAlignment(QtCore.Qt.AlignCenter)
        left.addWidget(self.image_label)

        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_load = QtWidgets.QPushButton('Load Image')
        self.btn_segment = QtWidgets.QPushButton('Segment & OCR')
        self.btn_segment.setEnabled(False)
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_segment)
        left.addLayout(btn_layout)

        # Right: detected brands list
        right.addWidget(QtWidgets.QLabel('Detected Brands:'))
        self.brand_list = QtWidgets.QListWidget()
        right.addWidget(self.brand_list)

        self.btn_highlight = QtWidgets.QPushButton('Highlight Selected')
        self.btn_highlight.setEnabled(False)
        right.addWidget(self.btn_highlight)

        # status
        self.status = QtWidgets.QLabel('Ready')
        right.addWidget(self.status)

        # connect
        self.btn_load.clicked.connect(self.load_image)
        self.btn_segment.clicked.connect(self.do_segment_and_ocr)
        self.btn_highlight.clicked.connect(self.highlight_selected)
        self.brand_list.itemDoubleClicked.connect(self.on_brand_double_click)

        # data
        self.orig_img = None
        self.display_img = None
        self.scale = 1.0
        self.bboxes = []  # in display image coords
        self.crops = []
        self.detected = []  # list of (brand_name or None)
        self.brands_unique = []

    def load_image(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'Open image', os.getcwd(), 'Images (*.png *.jpg *.jpeg)')
        if not path:
            return
        img = cv2.imread(path)
        if img is None:
            QtWidgets.QMessageBox.warning(self, 'Error', 'Cannot read image')
            return
        self.orig_img = img
        self.display_img, self.scale = preprocess(img, max_size=900)
        self.show_image(self.display_img)
        self.status.setText(f'Loaded {os.path.basename(path)}')
        self.btn_segment.setEnabled(True)

    def show_image(self, img):
        qimg = numpy_to_qimage(img)
        pix = QtGui.QPixmap.fromImage(qimg).scaled(self.image_label.width(), self.image_label.height(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        self.image_label.setPixmap(pix)

    def do_segment_and_ocr(self):
        if self.display_img is None:
            return
        self.status.setText('Running segmentation...')
        QtWidgets.QApplication.processEvents()
        gray = cv2.cvtColor(self.display_img, cv2.COLOR_BGR2GRAY)
        mask = segment_by_threshold(gray, method='adaptive')
        mask = morph_clean(mask, kernel_size=(7,7))
        bboxes = find_candidate_bboxes(mask, min_area=2000)
        crops, adj_boxes = extract_rois(self.display_img, bboxes, pad=5)
        self.bboxes = adj_boxes
        self.crops = crops
        self.detected = []
        # a simple brand list (could be loaded from file)
        known_brands = ['CocaCola', 'Sprite', 'Fanta', 'Pepsi', 'Aqua', 'Milo']
        for crop in crops:
            text = ocr_image(crop)
            clean = clean_text(text)
            brand, score = match_brand(clean, known_brands)
            if brand is None:
                # let user label manually
                brand = None
            self.detected.append(brand)
        # populate list of unique brands
        self.brands_unique = []
        self.brand_list.clear()
        for i, b in enumerate(self.detected):
            label = b if b is not None else '(unknown)'
            item = QtWidgets.QListWidgetItem(f'[{i}] {label}')
            self.brand_list.addItem(item)
            if b and b not in self.brands_unique:
                self.brands_unique.append(b)
        self.status.setText(f'Found {len(self.bboxes)} candidate regions')
        self.btn_highlight.setEnabled(True)
        # show mask overlay (draw rects)
        vis = self.display_img.copy()
        for (x, y, w, h) in self.bboxes:
            cv2.rectangle(vis, (x, y), (x+w, y+h), (0,255,0), 2)
        self.show_image(vis)

    def highlight_selected(self):
        # highlight selected items in brand_list
        items = self.brand_list.selectedItems()
        if not items:
            QtWidgets.QMessageBox.information(self, 'Info', 'Select one or more items in the list (use ctrl-click)')
            return
        idxs = []
        for it in items:
            # parse index from item text '[i] label'
            txt = it.text()
            if txt.startswith('['):
                try:
                    i = int(txt.split(']')[0][1:])
                    idxs.append(i)
                except:
                    continue
        selected_set = set(idxs)
        result = apply_highlight_mask(self.display_img, self.bboxes, selected_set)
        self.show_image(result)

    def on_brand_double_click(self, item):
        # allow manual labeling of that crop
        txt = item.text()
        i = int(txt.split(']')[0][1:])
        crop = self.crops[i]
        dlg = ManualLabelDialog(crop, self)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            label = dlg.label()
            if label:
                self.detected[i] = label
                # update list
                item.setText(f'[{i}] {label}')
                if label not in self.brands_unique:
                    self.brands_unique.append(label)


def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()

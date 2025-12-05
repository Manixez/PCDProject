"""
main.py - UI Desktop PyQt
Menghubungkan hsv_transform.py, morphology.py, contour_classifier.py, dan color_dict.py
"""
import sys, os, cv2
import numpy as np
from PyQt5 import QtWidgets, QtGui, QtCore

try:
    from hsv_transform import rgb_to_hsv, segment_by_color_dict, visualize_hsv_channels
    from morphology import morphology_clean, morphology_opening, morphology_closing
    from contour_classifier import find_contours, classify_all_contours, visualize_contours_with_labels, merge_overlapping_boxes
    from color_dict import COLOR_DICT
except ImportError as e:
    print(f"Import error: {e}")
    print("Gunakan fallback minimal")
    def rgb_to_hsv(img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    def visualize_hsv_channels(hsv):
        return hsv, hsv, hsv
    def segment_by_color_dict(hsv, cdict):
        return {}
    def morphology_clean(mask, kernel_size=(7,7), close_iter=2, open_iter=1):
        return mask
    def morphology_opening(mask, kernel_size=(7,7), iterations=1):
        return mask
    def morphology_closing(mask, kernel_size=(7,7), iterations=2):
        return mask
    def find_contours(mask):
        return [], None
    def classify_all_contours(cnts, color_group='Unknown', min_area=300):
        return []
    def visualize_contours_with_labels(img, classifications):
        return img
    COLOR_DICT = {}

def preprocess(img, max_size=900):
    h, w = img.shape[:2]
    scale = 1.0
    if max(h, w) > max_size:
        scale = max_size / max(h, w)
        img = cv2.resize(img, (int(w*scale), int(h*scale)), interpolation=cv2.INTER_AREA)
    return img, scale

def numpy_to_qimage(img):
    if img is None:
        return QtGui.QImage()
    if len(img.shape) == 2:
        h, w = img.shape
        return QtGui.QImage(img.data, w, h, w, QtGui.QImage.Format_Grayscale8)
    h, w, ch = img.shape
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return QtGui.QImage(rgb.data, w, h, 3*w, QtGui.QImage.Format_RGB888)

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Segmentasi HSV + Klasifikasi Kontur')
        self.resize(1200, 700)
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QVBoxLayout(central)
        
        # Combo box untuk memilih tahap visualisasi
        viz_row = QtWidgets.QHBoxLayout()
        viz_row.addWidget(QtWidgets.QLabel('Pilih Tahap:'))
        self.combo_stage = QtWidgets.QComboBox()
        self.combo_stage.addItems([
            'Original',
            'HSV - Channel H',
            'HSV - Channel S', 
            'HSV - Channel V',
            'Segmentasi Warna',
            'Morfologi (Before)',
            'Morfologi (After Clean)',
            'Kontur & Klasifikasi'
        ])
        self.combo_stage.currentIndexChanged.connect(self.update_visualization)
        viz_row.addWidget(self.combo_stage)
        viz_row.addStretch()
        
        # Tambahkan slider untuk min_area
        viz_row.addWidget(QtWidgets.QLabel('Min Area:'))
        self.spin_min_area = QtWidgets.QSpinBox()
        self.spin_min_area.setMinimum(50)
        self.spin_min_area.setMaximum(5000)
        self.spin_min_area.setValue(500)
        self.spin_min_area.setSingleStep(50)
        self.spin_min_area.setToolTip('Area minimum untuk deteksi objek (pixel)')
        viz_row.addWidget(self.spin_min_area)
        
        # Checkbox untuk merge overlapping boxes
        self.check_merge = QtWidgets.QCheckBox('Merge Multi-Warna')
        self.check_merge.setChecked(True)
        self.check_merge.setToolTip('Gabungkan bounding box yang overlap (untuk produk multi-warna)')
        viz_row.addWidget(self.check_merge)
        
        layout.addLayout(viz_row)
        
        self.image_label = QtWidgets.QLabel('Klik Load untuk mulai')
        self.image_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.image_label)
        
        btn_row = QtWidgets.QHBoxLayout()
        self.btn_load = QtWidgets.QPushButton('Load Image')
        self.btn_segment = QtWidgets.QPushButton('Segment & Classify')
        self.btn_segment.setEnabled(False)
        self.btn_check_hsv = QtWidgets.QPushButton('🔍 Check HSV (Klik)')
        self.btn_check_hsv.setCheckable(True)
        self.btn_check_hsv.setEnabled(False)
        self.btn_check_hsv.setToolTip('Aktifkan mode check HSV, lalu klik pada gambar')
        self.btn_check_hsv.clicked.connect(self.toggle_hsv_check_mode)
        btn_row.addWidget(self.btn_load)
        btn_row.addWidget(self.btn_segment)
        btn_row.addWidget(self.btn_check_hsv)
        layout.addLayout(btn_row)
        
        # Area untuk tombol filter produk
        filter_label = QtWidgets.QLabel('Filter Produk:')
        layout.addWidget(filter_label)
        
        # Scroll area untuk tombol produk
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(100)
        scroll_widget = QtWidgets.QWidget()
        self.products_layout = QtWidgets.QHBoxLayout(scroll_widget)
        self.products_layout.setAlignment(QtCore.Qt.AlignLeft)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        # Tombol "Show All"
        self.btn_show_all = QtWidgets.QPushButton('🔄 Show All')
        self.btn_show_all.setEnabled(False)
        self.btn_show_all.clicked.connect(self.show_all_products)
        self.products_layout.addWidget(self.btn_show_all)
        
        self.product_buttons = {}  # Dictionary untuk menyimpan tombol produk
        
        self.list_results = QtWidgets.QListWidget()
        layout.addWidget(self.list_results)
        
        self.status = QtWidgets.QLabel('Status: Siap')
        layout.addWidget(self.status)
        
        self.btn_load.clicked.connect(self.load_image)
        self.btn_segment.clicked.connect(self.segment_hsv)
        
        # Storage untuk hasil setiap tahap
        self.original_img = None
        self.disp_img = None
        self.hsv_img = None
        self.h_channel = None
        self.s_channel = None
        self.v_channel = None
        self.color_masks = {}
        self.masks_before_morph = {}
        self.masks_after_morph = {}
        self.all_classifications = []
        self.bboxes = []
        self.detected_products = set()  # Set produk yang terdeteksi
        self.active_filter = None  # Produk yang sedang di-filter (None = show all)
        self.hsv_check_mode = False  # Mode untuk cek HSV dengan klik
        
        # Install event filter untuk klik pada image
        self.image_label.installEventFilter(self)
    
    def load_image(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'Pilih Gambar', os.getcwd(), 'Images (*.png *.jpg *.jpeg)')
        if not path:
            return
        img = cv2.imread(path)
        if img is None:
            QtWidgets.QMessageBox.warning(self, 'Error', 'Gagal membaca gambar')
            return
        self.original_img = img.copy()
        self.disp_img, _ = preprocess(img, max_size=900)
        
        # Reset semua hasil
        self.hsv_img = None
        self.h_channel = None
        self.s_channel = None
        self.v_channel = None
        self.color_masks = {}
        self.masks_before_morph = {}
        self.masks_after_morph = {}
        self.all_classifications = []
        self.bboxes = []
        
        self.show_image(self.disp_img)
        self.status.setText(f'Loaded: {os.path.basename(path)}')
        self.btn_segment.setEnabled(True)
        self.btn_check_hsv.setEnabled(False)  # Enable setelah segment
        self.combo_stage.setCurrentIndex(0)  # Reset ke Original
    
    def show_image(self, img):
        qimg = numpy_to_qimage(img)
        pix = QtGui.QPixmap.fromImage(qimg).scaled(700, 500, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        self.image_label.setPixmap(pix)
    
    def segment_hsv(self):
        if self.disp_img is None:
            return
        self.status.setText('Processing...')
        QtWidgets.QApplication.processEvents()
        
        # 1. Transformasi HSV
        self.hsv_img = rgb_to_hsv(self.disp_img)
        self.h_channel, self.s_channel, self.v_channel = visualize_hsv_channels(self.hsv_img)
        
        # 2. Segmentasi Warna
        masks = segment_by_color_dict(self.hsv_img, COLOR_DICT)
        self.color_masks = masks
        
        # 3. Morfologi & Klasifikasi
        self.bboxes = []
        self.list_results.clear()
        self.all_classifications = []
        
        for color_name, mask in masks.items():
            self.masks_before_morph[color_name] = mask.copy()
            
            # Morfologi cleaning
            clean = morphology_clean(mask, kernel_size=(7,7))
            self.masks_after_morph[color_name] = clean
            
            # Deteksi kontur
            contours, _ = find_contours(clean)
            # Gunakan nilai min_area dari spinbox
            min_area_value = self.spin_min_area.value()
            classifications = classify_all_contours(contours, color_group=color_name, min_area=min_area_value)
            
            for cls in classifications:
                if cls['product_name']:
                    self.all_classifications.append(cls)
        
        # 4. MERGE bounding box yang overlap/berdekatan (untuk produk multi-warna)
        if self.check_merge.isChecked():
            self.all_classifications = merge_overlapping_boxes(self.all_classifications, 
                                                               iou_threshold=0.3, 
                                                               distance_threshold=50)
        
        # Update bboxes setelah merge
        self.bboxes = [cls['bbox'] for cls in self.all_classifications]
        
        # Kumpulkan produk yang terdeteksi
        self.detected_products = set()
        for cls in self.all_classifications:
            self.detected_products.add(cls['product_name'])
        
        # Buat tombol untuk setiap produk yang terdeteksi
        self.create_product_buttons()
                    
        # Update list hasil dengan nama produk
        self.list_results.clear()
        for cls in self.all_classifications:
            conf_str = f"{cls['confidence']*100:.0f}%" if cls['confidence'] > 0 else "?"
            merged_tag = " [Merged]" if cls.get('merged', False) else ""
            self.list_results.addItem(
                f"🏷️ {cls['product_name']} ({conf_str}){merged_tag} - Area:{cls['area']:.0f}"
            )
        
        self.status.setText(f'Ditemukan {len(self.all_classifications)} produk')
        self.btn_check_hsv.setEnabled(True)  # Enable tombol Check HSV
        self.update_visualization()
    
    def update_visualization(self):
        """Update tampilan berdasarkan tahap yang dipilih"""
        if self.disp_img is None:
            return
        
        stage = self.combo_stage.currentText()
        
        if stage == 'Original':
            self.show_image(self.disp_img)
            
        elif stage == 'HSV - Channel H':
            if self.h_channel is not None:
                self.show_image(self.h_channel)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
                
        elif stage == 'HSV - Channel S':
            if self.s_channel is not None:
                self.show_image(self.s_channel)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
                
        elif stage == 'HSV - Channel V':
            if self.v_channel is not None:
                self.show_image(self.v_channel)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
                
        elif stage == 'Segmentasi Warna':
            if self.color_masks:
                # Gabungkan semua mask warna dalam satu visualisasi
                combined = np.zeros_like(self.disp_img)
                colors_map = {
                    'Group_Red': (0, 0, 255),
                    'Group_Pink': (203, 192, 255),
                    'Group_Green': (0, 255, 0),
                    'Group_Blue': (255, 0, 0),
                    'Group_Purple': (255, 0, 255),
                    'Group_Yellow': (0, 255, 255),
                    'Group_Brown': (19, 69, 139),
                    'Group_White': (255, 255, 255),
                }
                for color_name, mask in self.color_masks.items():
                    if color_name in colors_map:
                        color_bgr = colors_map[color_name]
                        combined[mask > 0] = color_bgr
                
                # Blend dengan original
                vis = cv2.addWeighted(self.disp_img, 0.5, combined, 0.5, 0)
                self.show_image(vis)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
                
        elif stage == 'Morfologi (Before)':
            if self.masks_before_morph:
                # Gabungkan semua mask sebelum morfologi
                combined = np.zeros(self.disp_img.shape[:2], dtype=np.uint8)
                for mask in self.masks_before_morph.values():
                    combined = cv2.bitwise_or(combined, mask)
                combined_bgr = cv2.cvtColor(combined, cv2.COLOR_GRAY2BGR)
                self.show_image(combined_bgr)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
                
        elif stage == 'Morfologi (After Clean)':
            if self.masks_after_morph:
                # Gabungkan semua mask setelah morfologi
                combined = np.zeros(self.disp_img.shape[:2], dtype=np.uint8)
                for mask in self.masks_after_morph.values():
                    combined = cv2.bitwise_or(combined, mask)
                combined_bgr = cv2.cvtColor(combined, cv2.COLOR_GRAY2BGR)
                self.show_image(combined_bgr)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
                
        elif stage == 'Kontur & Klasifikasi':
            if self.all_classifications:
                # Jika ada filter aktif, buat background hitam dan hanya tampilkan produk yang dipilih
                if self.active_filter:
                    vis = np.zeros_like(self.disp_img)  # Background hitam
                    
                    # Copy hanya area produk yang di-filter ke background hitam
                    for cls in self.all_classifications:
                        if cls['product_name'] == self.active_filter:
                            x, y, w, h = cls['bbox']
                            # Pastikan koordinat tidak keluar batas
                            x = max(0, x)
                            y = max(0, y)
                            x2 = min(self.disp_img.shape[1], x + w)
                            y2 = min(self.disp_img.shape[0], y + h)
                            
                            # Copy region dari gambar asli ke background hitam
                            if y2 > y and x2 > x:
                                vis[y:y2, x:x2] = self.disp_img[y:y2, x:x2]
                else:
                    # Tidak ada filter, tampilkan gambar asli
                    vis = self.disp_img.copy()
                
                # Gambar bounding box HANYA untuk produk yang sesuai filter (atau semua jika tidak ada filter)
                for cls in self.all_classifications:
                    # Skip jika ada filter dan produk tidak match
                    if self.active_filter and cls['product_name'] != self.active_filter:
                        continue
                    
                    x, y, w, h = cls['bbox']
                    product_name = cls['product_name']
                    confidence = cls['confidence']
                    color_group = cls.get('color_group', 'Unknown')
                    
                    # Warna berbeda berdasarkan color group
                    if 'Red' in color_group:
                        color = (0, 0, 255)  # Merah
                    elif 'Pink' in color_group:
                        color = (203, 192, 255)  # Pink
                    elif 'Green' in color_group:
                        color = (0, 255, 0)  # Hijau
                    elif 'Blue' in color_group:
                        color = (255, 0, 0)  # Biru
                    elif 'Purple' in color_group:
                        color = (255, 0, 255)  # Ungu
                    elif 'Yellow' in color_group:
                        color = (0, 255, 255)  # Kuning
                    elif 'Brown' in color_group:
                        color = (19, 69, 139)  # Coklat
                    elif 'White' in color_group:
                        color = (255, 255, 255)  # Putih
                    else:
                        color = (128, 128, 128)  # Abu-abu
                    
                    # Gambar bounding box
                    cv2.rectangle(vis, (x, y), (x+w, y+h), color, 2)
                    
                    # Tampilkan nama produk dan confidence
                    if confidence > 0:
                        label = f"{product_name} ({confidence*100:.0f}%)"
                    else:
                        label = product_name
                    
                    # Background untuk text agar lebih mudah dibaca
                    (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    cv2.rectangle(vis, (x, y-text_h-5), (x+text_w, y), color, -1)
                    cv2.putText(vis, label, (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 
                               0.5, (255, 255, 255), 1)
                
                self.show_image(vis)
            else:
                self.status.setText('Jalankan Segment & Classify terlebih dahulu')
    
    def create_product_buttons(self):
        """Buat tombol untuk setiap produk yang terdeteksi"""
        # Hapus tombol lama (kecuali Show All)
        for product_name, btn in list(self.product_buttons.items()):
            if product_name != 'show_all':
                self.products_layout.removeWidget(btn)
                btn.deleteLater()
        self.product_buttons.clear()
        
        # Keep Show All button reference
        self.product_buttons['show_all'] = self.btn_show_all
        
        # Buat tombol untuk setiap produk
        for product_name in sorted(self.detected_products):
            btn = QtWidgets.QPushButton(f'🏷️ {product_name}')
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, name=product_name: self.filter_product(name))
            self.products_layout.addWidget(btn)
            self.product_buttons[product_name] = btn
        
        # Enable Show All button
        self.btn_show_all.setEnabled(True)
    
    def filter_product(self, product_name):
        """Filter untuk menampilkan hanya produk tertentu"""
        self.active_filter = product_name
        
        # Uncheck tombol lain
        for name, btn in self.product_buttons.items():
            if name != product_name and name != 'show_all':
                btn.setChecked(False)
        
        # Update visualisasi dengan filter
        self.update_visualization()
        self.status.setText(f'Filter: {product_name}')
    
    def show_all_products(self):
        """Tampilkan semua produk (hapus filter)"""
        self.active_filter = None
        
        # Uncheck semua tombol produk
        for name, btn in self.product_buttons.items():
            if name != 'show_all':
                btn.setChecked(False)
        
        # Update visualisasi tanpa filter
        self.update_visualization()
        self.status.setText(f'Ditemukan {len(self.all_classifications)} produk')
    
    def toggle_hsv_check_mode(self, checked):
        """Toggle mode check HSV dengan klik"""
        self.hsv_check_mode = checked
        if checked:
            self.status.setText('🔍 Mode Check HSV: Klik pada gambar untuk melihat nilai HSV')
            self.image_label.setCursor(QtCore.Qt.CrossCursor)
        else:
            self.status.setText('Mode Check HSV dimatikan')
            self.image_label.setCursor(QtCore.Qt.ArrowCursor)
    
    def eventFilter(self, obj, event):
        """Handle klik pada image label untuk check HSV"""
        if obj == self.image_label and self.hsv_check_mode:
            if event.type() == QtCore.QEvent.MouseButtonPress:
                if event.button() == QtCore.Qt.LeftButton:
                    self.check_hsv_at_position(event.pos())
                    return True
        return super().eventFilter(obj, event)
    
    def check_hsv_at_position(self, pos):
        """Cek nilai HSV di posisi klik"""
        if self.disp_img is None or self.hsv_img is None:
            QtWidgets.QMessageBox.warning(self, 'Warning', 'Jalankan Segment & Classify terlebih dahulu!')
            return
        
        # Get pixmap dan scale factor
        pixmap = self.image_label.pixmap()
        if pixmap is None:
            return
        
        # Hitung scaling
        label_w = self.image_label.width()
        label_h = self.image_label.height()
        pixmap_w = pixmap.width()
        pixmap_h = pixmap.height()
        
        # Hitung offset jika gambar di-center
        x_offset = (label_w - pixmap_w) // 2
        y_offset = (label_h - pixmap_h) // 2
        
        # Adjust posisi klik
        img_x = pos.x() - x_offset
        img_y = pos.y() - y_offset
        
        # Cek apakah dalam bounds
        if img_x < 0 or img_y < 0 or img_x >= pixmap_w or img_y >= pixmap_h:
            return
        
        # Scale ke ukuran gambar asli
        scale_x = self.disp_img.shape[1] / pixmap_w
        scale_y = self.disp_img.shape[0] / pixmap_h
        
        orig_x = int(img_x * scale_x)
        orig_y = int(img_y * scale_y)
        
        # Pastikan dalam bounds
        orig_x = max(0, min(orig_x, self.disp_img.shape[1] - 1))
        orig_y = max(0, min(orig_y, self.disp_img.shape[0] - 1))
        
        # Ambil nilai HSV dan BGR
        hsv_value = self.hsv_img[orig_y, orig_x]
        bgr_value = self.disp_img[orig_y, orig_x]
        
        h, s, v = hsv_value
        
        # Buat message box dengan info lengkap
        msg = f"📍 Posisi: ({orig_x}, {orig_y})\n\n"
        msg += f"BGR: ({bgr_value[0]}, {bgr_value[1]}, {bgr_value[2]})\n"
        msg += f"HSV: H={h}, S={s}, V={v}\n\n"
        msg += "Analisis:\n"
        
        # Analisis Saturation
        if s < 20:
            msg += f"  • Saturation SANGAT RENDAH ({s}) - Hampir putih/abu\n"
        elif s < 150:
            msg += f"  • Saturation RENDAH ({s}) - Warna pastel/PINK ✓\n"
        else:
            msg += f"  • Saturation TINGGI ({s}) - Warna jenuh/MERAH ✓\n"
        
        # Analisis Value
        if v > 150:
            msg += f"  • Value TINGGI ({v}) - Cerah/terang ✓\n"
        else:
            msg += f"  • Value RENDAH ({v}) - Gelap\n"
        
        msg += "\nRekomendasi:\n"
        if s < 150 and v > 150:
            msg += "  → Masuk GROUP_PINK\n"
            msg += f"  → Range: H={h-5}~{h+5}, S=20~149, V=150~255"
        elif s >= 150:
            msg += "  → Masuk GROUP_RED\n"
            msg += f"  → Range: H={h-5}~{h+5}, S=150~255, V=50~220"
        else:
            msg += "  → Warna gelap, mungkin bayangan"
        
        QtWidgets.QMessageBox.information(self, 'HSV Value', msg)

def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()

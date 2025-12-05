#!/bin/bash
# Helper script untuk testing semua modul

# Warna untuk output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  TESTING ALL MODULES${NC}"
echo -e "${GREEN}========================================${NC}"

# Cek jika ada argument gambar
if [ -z "$1" ]; then
    IMAGE="Dataset/Untitled.jpeg"
    echo -e "${YELLOW}Menggunakan gambar default: ${IMAGE}${NC}"
else
    IMAGE="$1"
    echo -e "${YELLOW}Menggunakan gambar: ${IMAGE}${NC}"
fi

# Cek jika gambar ada
if [ ! -f "$IMAGE" ]; then
    echo -e "${RED}Error: Gambar tidak ditemukan: ${IMAGE}${NC}"
    exit 1
fi

# Activate virtualenv
echo -e "\n${YELLOW}[1/4] Activating virtualenv...${NC}"
source "../../PCD/bin/activate"

# Test color_dict.py
echo -e "\n${YELLOW}[2/4] Testing color_dict.py...${NC}"
python color_dict.py "$IMAGE"
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ color_dict.py berhasil!${NC}"
else
    echo -e "${RED}✗ color_dict.py gagal!${NC}"
fi

# Test hsv_transform.py
echo -e "\n${YELLOW}[3/4] Testing hsv_transform.py...${NC}"
python hsv_transform.py "$IMAGE"
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ hsv_transform.py berhasil!${NC}"
else
    echo -e "${RED}✗ hsv_transform.py gagal!${NC}"
fi

# Test contour_classifier.py
echo -e "\n${YELLOW}[4/4] Testing contour_classifier.py...${NC}"
MIN_AREA=${2:-200}
MERGE=${3:-true}
python contour_classifier.py "$IMAGE" "$MIN_AREA" "$MERGE"
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ contour_classifier.py berhasil!${NC}"
else
    echo -e "${RED}✗ contour_classifier.py gagal!${NC}"
fi

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}  TESTING SELESAI!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "\n${YELLOW}Output disimpan di:${NC}"
echo -e "  - output_color_dict/"
echo -e "  - output_hsv_transform/"
echo -e "  - output_contour_classifier/"
echo -e "\n${YELLOW}Untuk melihat hasil, buka folder tersebut dan lihat file .jpg${NC}"

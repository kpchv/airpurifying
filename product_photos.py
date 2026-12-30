"""Existing site uploads, ordered by product, room and detail views."""

PHOTOS = {
    "B07VVK39F7": [
        "/assets/uploads/2024/01/01.01_OA1_Core300_01.png.webp",
        "/assets/uploads/2024/01/01.01_OA1_Core300_03.png.webp",
        "/assets/uploads/2024/01/01.01_OA1_Core300_04.png.webp",
    ],
    "B08LSC9HLS": [
        "/assets/uploads/2024/02/Coway-Airmega-200M.png",
    ],
    "B0BGPF71Q6": [
        "/assets/uploads/2024/01/01.00_WA1_1122LAP-V201S-WUS_2022-12-09_01.png-2.webp",
        "/assets/uploads/2024/01/01.00_WA1_1122LAP-V201S-WUS_2022-12-09_02.png.webp",
        "/assets/uploads/2024/01/01.00_S3_1122LAP-V201S-WUS_2022-12-08_02.jpg.webp",
    ],
    "B0B252LDH7": [
        "/assets/uploads/2024/01/01.00_WA1_0722LAP-EL551S-WUS_01_1.png.webp",
        "/assets/uploads/2024/01/01.00_WA1_0722LAP-EL551S-WUS_04.png.webp",
        "/assets/uploads/2024/01/01.00_WA1_0722LAP-EL551S-WUS_02.png.webp",
        "/assets/uploads/2024/01/01.00_WA1_0722LAP-EL551S-WUS_05.png.webp",
        "/assets/uploads/2024/01/01.00_WA1_0722LAP-EL551S-WUS_03.png.webp",
    ],
    "B09BJMY8HL": [
        "/assets/uploads/2024/01/LEVOIT-Core-600s-1.jpeg",
        "/assets/uploads/2024/01/LEVOIT-Core-600s-4.webp",
    ],
    "B0BN2MGV5H": [
        "/assets/uploads/2024/01/Blue211i-Parallax1-2.jpg",
        "/assets/uploads/2024/01/Blue211i-Gallery4.jpg",
        "/assets/uploads/2024/01/Blue211i-Gallery2.jpg",
        "/assets/uploads/2024/01/Blue211i-Parallax2.jpg",
        "/assets/uploads/2024/01/Blue211i-Body1.jpg",
        "/assets/uploads/2024/01/Blue211i-Gallery1.jpg",
        "/assets/uploads/2024/01/Blue211i-Gallery3.jpg",
    ],
    "B07QPW9HL6": [
        "/assets/uploads/2024/01/nuwave-oxypure-air-purifier.jpg",
    ],
    "B01D8DAYII": [
        "/assets/uploads/2024/03/winix-5500-2-air-purifier-with-true-hepa-plasmawave-and-odor-reducing.jpg",
        "/assets/uploads/2024/01/winix-5500-2-4-stage-true-hepa-air-purifier-with-washable-aoc-carbon-filter-plasmawave-technology.webp",
    ],
    "B000R2WEJQ": [
        "/assets/uploads/2024/01/Hamilton-Beach-TrueAir-Air-Purifier.jpg",
    ],
    "B0CDKHKBHD": [
        "/assets/uploads/2024/03/coway-airmega-100-true-hepa-air-purifier-with-air-quality-monitoring-auto.jpg",
    ],
    "B08BR1CR78": [
        "/assets/uploads/2024/03/levoit-air-purifier-for-home-bedroom-hepa-fresheners-filter-small-room.jpg",
    ],
    "B071D58ZY5": [
        "/assets/uploads/2024/03/levoit-air-purifiers-for-home-hepa-filter-for-smoke-dust-and-pollen-in.jpg",
        "/assets/uploads/2024/01/assets_5c5a2dfbd0b84138938c43351f003dd8_2837fbefbe0847cd92fa26c8f1ca5af2.webp",
    ],
    "B07X25BNBR": [
        "/assets/uploads/2024/03/levoit-air-purifiers-for-home-large-room-hepa-filter-cleaner-with-washable.jpg",
    ],
}

SEARCH_PHOTOS = {
    "search-iqair-healthpro-plus": [
        "/assets/uploads/2024/01/IQAir-HealthPro-Plus.jpg",
    ],
    "search-alen-breathesmart-75i": [
        "/assets/uploads/2024/03/Alen-BreatheSmart-75i.jpg",
    ],
    "search-coway-ap-1512hh-mighty": [
        "/assets/uploads/2024/03/coway-airmega-ap-1512hh-w-true-hepa-purifier-with-air-quality-monitoring-.jpg",
        "/assets/uploads/2024/01/Coway-AP-1512HH-Mighty-Air-Purifier-3.jpg",
    ],
    "search-coway-mighty-ap-1512hh": [
        "/assets/uploads/2024/03/coway-airmega-ap-1512hh-w-true-hepa-purifier-with-air-quality-monitoring-.jpg",
        "/assets/uploads/2024/01/Coway-AP-1512HH-Mighty-Air-Purifier-3.jpg",
    ],
    "search-coway-airmega-ap-1512hhs": [
        "/assets/uploads/2024/11/71GMdGX0orL._AC_SL1500_.jpg",
    ],
    "search-coway-ap-1512hhs": [
        "/assets/uploads/2024/11/71GMdGX0orL._AC_SL1500_.jpg",
    ],
    "search-levoit-lv-h132": [
        "/assets/uploads/2024/03/levoit-air-purifiers-for-home-hepa-filter-for-smoke-dust-and-pollen-in.jpg",
        "/assets/uploads/2024/01/assets_5c5a2dfbd0b84138938c43351f003dd8_2837fbefbe0847cd92fa26c8f1ca5af2.webp",
    ],
    "search-iqair-gc-multigas": [
        "/assets/uploads/2024/01/IQAir-GC-MultiGas-4.jpg",
        "/assets/uploads/2024/01/IQAir-GC-MultiGas.jpg",
    ],
}


# Product photos supplied via Coway's editorial press downloads. Retain the
# exact source URLs and model labels in coway-press.json for later checks.
import json
import re
from pathlib import Path

PRESS = json.loads(Path(__file__).with_name('coway-press.json').read_text())
LAUNCHES = {}
for label, record in PRESS.items():
    photos = [image['src'] for image in record['photos']]
    if label in PHOTOS:
        PHOTOS[label] = photos + PHOTOS[label]
    elif label.startswith('Coway '):
        SEARCH_PHOTOS['search-' + re.sub('[^a-z0-9]+','-', label.lower())] = photos
    else:
        LAUNCHES[label] = photos

KENMORE = json.loads(Path(__file__).with_name('kenmore-press.json').read_text())
CAPTIONS = {image['src']:image['alt'] for image in KENMORE['images']}
PHOTOS[KENMORE['asin']] = list(CAPTIONS)

CLOROX = json.loads(Path(__file__).with_name('clorox-press.json').read_text())['models']
for asin, details in CLOROX.items():
    PHOTOS[asin] = [image['src'] for image in details['images']]
    CAPTIONS.update({image['src']:image['alt'] for image in details['images']})

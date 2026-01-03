#!/usr/bin/env python3
"""
نظام الخط العربي المتصل
======================
يفهم أشكال الحروف حسب موقعها:
- منفصل (isolated)
- بداية (initial)
- وسط (medial)
- نهاية (final)
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Dict, Tuple

# ==================== تصنيف الحروف ====================

# الحروف التي لا تتصل من اليسار (لا تتصل بما بعدها)
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== قوالب الحروف حسب الموقع ====================

# كل حرف له 4 أشكال: isolated, initial, medial, final
# الإحداثيات نسبية من -0.5 إلى 0.5

LETTER_FORMS = {
    'ا': {
        'isolated': [(0, -0.45), (0, 0.45)],
        'initial': [(0, -0.45), (0, 0.45)],
        'medial': [(0, -0.35), (0, 0.25)],
        'final': [(0, -0.45), (0, 0.45)],
        'width': {'isolated': 25, 'initial': 25, 'medial': 20, 'final': 25},
        'connects_left': False,
    },
    'ب': {
        'isolated': [(0.4, 0.1), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0.1)],
        'initial': [(0.3, 0.1), (0.15, 0.2), (0, 0.22), (-0.2, 0.15)],
        'medial': [(0.2, 0.1), (0.1, 0.18), (-0.1, 0.18), (-0.2, 0.1)],
        'final': [(0.2, 0.1), (0, 0.22), (-0.2, 0.18), (-0.4, 0.05)],
        'width': {'isolated': 85, 'initial': 60, 'medial': 45, 'final': 70},
        'connects_left': True,
        'dots': [{'x': 0, 'y': 0.4, 's': 9}],
    },
    'ت': {
        'isolated': [(0.4, 0.1), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0.1)],
        'initial': [(0.3, 0.1), (0.15, 0.2), (0, 0.22), (-0.2, 0.15)],
        'medial': [(0.2, 0.1), (0.1, 0.18), (-0.1, 0.18), (-0.2, 0.1)],
        'final': [(0.2, 0.1), (0, 0.22), (-0.2, 0.18), (-0.4, 0.05)],
        'width': {'isolated': 85, 'initial': 60, 'medial': 45, 'final': 70},
        'connects_left': True,
        'dots': [{'x': -0.1, 'y': -0.25, 's': 7}, {'x': 0.1, 'y': -0.25, 's': 7}],
    },
    'ث': {
        'isolated': [(0.4, 0.1), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0.1)],
        'initial': [(0.3, 0.1), (0.15, 0.2), (0, 0.22), (-0.2, 0.15)],
        'medial': [(0.2, 0.1), (0.1, 0.18), (-0.1, 0.18), (-0.2, 0.1)],
        'final': [(0.2, 0.1), (0, 0.22), (-0.2, 0.18), (-0.4, 0.05)],
        'width': {'isolated': 85, 'initial': 60, 'medial': 45, 'final': 70},
        'connects_left': True,
        'dots': [{'x': 0, 'y': -0.4, 's': 6}, {'x': -0.12, 'y': -0.25, 's': 6}, {'x': 0.12, 'y': -0.25, 's': 6}],
    },
    'ج': {
        'isolated': [(0.35, -0.1), (0.1, 0.15), (-0.15, 0.35), (-0.35, 0.2), (-0.15, -0.05), (0.15, -0.1)],
        'initial': [(0.25, 0), (0.1, 0.15), (-0.1, 0.25), (-0.25, 0.1)],
        'medial': [(0.2, 0.05), (0.05, 0.15), (-0.1, 0.2), (-0.2, 0.1)],
        'final': [(0.2, 0), (0, 0.2), (-0.2, 0.35), (-0.35, 0.15)],
        'width': {'isolated': 75, 'initial': 55, 'medial': 45, 'final': 65},
        'connects_left': True,
        'dots': [{'x': 0, 'y': 0.15, 's': 8}],
    },
    'ح': {
        'isolated': [(0.35, -0.1), (0.1, 0.15), (-0.15, 0.35), (-0.35, 0.2), (-0.15, -0.05), (0.15, -0.1)],
        'initial': [(0.25, 0), (0.1, 0.15), (-0.1, 0.25), (-0.25, 0.1)],
        'medial': [(0.2, 0.05), (0.05, 0.15), (-0.1, 0.2), (-0.2, 0.1)],
        'final': [(0.2, 0), (0, 0.2), (-0.2, 0.35), (-0.35, 0.15)],
        'width': {'isolated': 80, 'initial': 55, 'medial': 45, 'final': 70},
        'connects_left': True,
    },
    'خ': {
        'isolated': [(0.35, -0.1), (0.1, 0.15), (-0.15, 0.35), (-0.35, 0.2), (-0.15, -0.05), (0.15, -0.1)],
        'initial': [(0.25, 0), (0.1, 0.15), (-0.1, 0.25), (-0.25, 0.1)],
        'medial': [(0.2, 0.05), (0.05, 0.15), (-0.1, 0.2), (-0.2, 0.1)],
        'final': [(0.2, 0), (0, 0.2), (-0.2, 0.35), (-0.35, 0.15)],
        'width': {'isolated': 80, 'initial': 55, 'medial': 45, 'final': 70},
        'connects_left': True,
        'dots': [{'x': 0, 'y': -0.35, 's': 8}],
    },
    'د': {
        'isolated': [(0.25, -0.15), (0.1, 0.05), (-0.1, 0.15), (-0.25, 0.1)],
        'initial': [(0.25, -0.15), (0.1, 0.05), (-0.1, 0.15), (-0.25, 0.1)],
        'medial': [(0.2, -0.1), (0.05, 0.05), (-0.1, 0.12), (-0.2, 0.08)],
        'final': [(0.2, -0.1), (0.05, 0.08), (-0.15, 0.15), (-0.25, 0.1)],
        'width': {'isolated': 45, 'initial': 45, 'medial': 40, 'final': 45},
        'connects_left': False,
    },
    'ذ': {
        'isolated': [(0.25, -0.15), (0.1, 0.05), (-0.1, 0.15), (-0.25, 0.1)],
        'initial': [(0.25, -0.15), (0.1, 0.05), (-0.1, 0.15), (-0.25, 0.1)],
        'medial': [(0.2, -0.1), (0.05, 0.05), (-0.1, 0.12), (-0.2, 0.08)],
        'final': [(0.2, -0.1), (0.05, 0.08), (-0.15, 0.15), (-0.25, 0.1)],
        'width': {'isolated': 45, 'initial': 45, 'medial': 40, 'final': 45},
        'connects_left': False,
        'dots': [{'x': 0.1, 'y': -0.35, 's': 8}],
    },
    'ر': {
        'isolated': [(0.15, -0.2), (0, 0.05), (-0.15, 0.35)],
        'initial': [(0.15, -0.2), (0, 0.05), (-0.15, 0.35)],
        'medial': [(0.1, -0.15), (0, 0.05), (-0.12, 0.3)],
        'final': [(0.1, -0.15), (0, 0.08), (-0.15, 0.35)],
        'width': {'isolated': 35, 'initial': 35, 'medial': 30, 'final': 35},
        'connects_left': False,
    },
    'ز': {
        'isolated': [(0.15, -0.2), (0, 0.05), (-0.15, 0.35)],
        'initial': [(0.15, -0.2), (0, 0.05), (-0.15, 0.35)],
        'medial': [(0.1, -0.15), (0, 0.05), (-0.12, 0.3)],
        'final': [(0.1, -0.15), (0, 0.08), (-0.15, 0.35)],
        'width': {'isolated': 35, 'initial': 35, 'medial': 30, 'final': 35},
        'connects_left': False,
        'dots': [{'x': 0.1, 'y': -0.4, 's': 8}],
    },
    'س': {
        'isolated': [(0.45, 0.1), (0.3, -0.1), (0.2, 0.1), (0, -0.1), (-0.1, 0.1), (-0.3, -0.1), (-0.4, 0.1)],
        'initial': [(0.35, 0.1), (0.2, -0.08), (0.1, 0.1), (-0.05, -0.08), (-0.15, 0.1), (-0.3, 0.05)],
        'medial': [(0.25, 0.08), (0.15, -0.05), (0.05, 0.08), (-0.1, -0.05), (-0.2, 0.08)],
        'final': [(0.3, 0.08), (0.15, -0.08), (0.05, 0.1), (-0.1, -0.08), (-0.25, 0.1), (-0.4, 0.05)],
        'width': {'isolated': 100, 'initial': 75, 'medial': 55, 'final': 85},
        'connects_left': True,
    },
    'ش': {
        'isolated': [(0.45, 0.1), (0.3, -0.1), (0.2, 0.1), (0, -0.1), (-0.1, 0.1), (-0.3, -0.1), (-0.4, 0.1)],
        'initial': [(0.35, 0.1), (0.2, -0.08), (0.1, 0.1), (-0.05, -0.08), (-0.15, 0.1), (-0.3, 0.05)],
        'medial': [(0.25, 0.08), (0.15, -0.05), (0.05, 0.08), (-0.1, -0.05), (-0.2, 0.08)],
        'final': [(0.3, 0.08), (0.15, -0.08), (0.05, 0.1), (-0.1, -0.08), (-0.25, 0.1), (-0.4, 0.05)],
        'width': {'isolated': 100, 'initial': 75, 'medial': 55, 'final': 85},
        'connects_left': True,
        'dots': [{'x': 0, 'y': -0.4, 's': 6}, {'x': -0.15, 'y': -0.28, 's': 6}, {'x': 0.15, 'y': -0.28, 's': 6}],
    },
    'ص': {
        'isolated': [(0.4, 0.1), (0.2, -0.05), (0, -0.1), (-0.2, -0.05), (-0.35, 0.15), (-0.4, 0.35)],
        'initial': [(0.3, 0.1), (0.1, -0.05), (-0.1, -0.08), (-0.25, 0.08)],
        'medial': [(0.2, 0.08), (0.05, -0.03), (-0.1, -0.05), (-0.2, 0.08)],
        'final': [(0.25, 0.08), (0.05, -0.05), (-0.15, -0.08), (-0.3, 0.12), (-0.4, 0.3)],
        'width': {'isolated': 90, 'initial': 65, 'medial': 50, 'final': 80},
        'connects_left': True,
    },
    'ض': {
        'isolated': [(0.4, 0.1), (0.2, -0.05), (0, -0.1), (-0.2, -0.05), (-0.35, 0.15), (-0.4, 0.35)],
        'initial': [(0.3, 0.1), (0.1, -0.05), (-0.1, -0.08), (-0.25, 0.08)],
        'medial': [(0.2, 0.08), (0.05, -0.03), (-0.1, -0.05), (-0.2, 0.08)],
        'final': [(0.25, 0.08), (0.05, -0.05), (-0.15, -0.08), (-0.3, 0.12), (-0.4, 0.3)],
        'width': {'isolated': 90, 'initial': 65, 'medial': 50, 'final': 80},
        'connects_left': True,
        'dots': [{'x': 0.1, 'y': -0.35, 's': 8}],
    },
    'ط': {
        'isolated': [(0.3, 0.15), (0.1, -0.1), (0, -0.15), (-0.1, -0.1), (-0.3, 0.15), (0, -0.4)],
        'initial': [(0.2, 0.12), (0.05, -0.08), (-0.05, -0.1), (-0.15, -0.05), (-0.25, 0.1)],
        'medial': [(0.15, 0.1), (0.03, -0.05), (-0.05, -0.08), (-0.15, 0.08)],
        'final': [(0.2, 0.1), (0.05, -0.08), (-0.1, -0.1), (-0.25, 0.12)],
        'width': {'isolated': 65, 'initial': 55, 'medial': 40, 'final': 55},
        'connects_left': True,
    },
    'ظ': {
        'isolated': [(0.3, 0.15), (0.1, -0.1), (0, -0.15), (-0.1, -0.1), (-0.3, 0.15), (0, -0.4)],
        'initial': [(0.2, 0.12), (0.05, -0.08), (-0.05, -0.1), (-0.15, -0.05), (-0.25, 0.1)],
        'medial': [(0.15, 0.1), (0.03, -0.05), (-0.05, -0.08), (-0.15, 0.08)],
        'final': [(0.2, 0.1), (0.05, -0.08), (-0.1, -0.1), (-0.25, 0.12)],
        'width': {'isolated': 65, 'initial': 55, 'medial': 40, 'final': 55},
        'connects_left': True,
        'dots': [{'x': 0.15, 'y': -0.45, 's': 8}],
    },
    'ع': {
        'isolated': [(0.2, -0.2), (-0.05, 0), (-0.2, 0.2), (-0.1, 0.35), (0.1, 0.2), (0.2, 0)],
        'initial': [(0.15, -0.15), (0, 0.05), (-0.15, 0.18), (-0.25, 0.1)],
        'medial': [(0.12, -0.1), (0, 0.05), (-0.12, 0.12), (-0.2, 0.05)],
        'final': [(0.15, -0.12), (-0.02, 0.08), (-0.18, 0.25), (-0.1, 0.38), (0.08, 0.22)],
        'width': {'isolated': 60, 'initial': 50, 'medial': 40, 'final': 55},
        'connects_left': True,
    },
    'غ': {
        'isolated': [(0.2, -0.2), (-0.05, 0), (-0.2, 0.2), (-0.1, 0.35), (0.1, 0.2), (0.2, 0)],
        'initial': [(0.15, -0.15), (0, 0.05), (-0.15, 0.18), (-0.25, 0.1)],
        'medial': [(0.12, -0.1), (0, 0.05), (-0.12, 0.12), (-0.2, 0.05)],
        'final': [(0.15, -0.12), (-0.02, 0.08), (-0.18, 0.25), (-0.1, 0.38), (0.08, 0.22)],
        'width': {'isolated': 60, 'initial': 50, 'medial': 40, 'final': 55},
        'connects_left': True,
        'dots': [{'x': 0, 'y': -0.4, 's': 8}],
    },
    'ف': {
        'isolated': [(0.3, 0.1), (0.1, -0.15), (-0.1, -0.15), (-0.3, 0.1), (-0.35, 0.3)],
        'initial': [(0.2, 0.08), (0.05, -0.1), (-0.1, -0.1), (-0.25, 0.08)],
        'medial': [(0.15, 0.05), (0.03, -0.08), (-0.08, -0.08), (-0.18, 0.05)],
        'final': [(0.2, 0.08), (0.03, -0.1), (-0.12, -0.1), (-0.28, 0.1), (-0.35, 0.28)],
        'width': {'isolated': 70, 'initial': 55, 'medial': 40, 'final': 65},
        'connects_left': True,
        'dots': [{'x': 0, 'y': -0.38, 's': 8}],
    },
    'ق': {
        'isolated': [(0.3, 0.1), (0.1, -0.2), (-0.1, -0.2), (-0.3, 0.1), (-0.35, 0.4)],
        'initial': [(0.2, 0.08), (0.05, -0.12), (-0.1, -0.12), (-0.25, 0.08)],
        'medial': [(0.15, 0.05), (0.03, -0.1), (-0.08, -0.1), (-0.18, 0.05)],
        'final': [(0.2, 0.08), (0.03, -0.15), (-0.12, -0.15), (-0.28, 0.1), (-0.35, 0.38)],
        'width': {'isolated': 70, 'initial': 55, 'medial': 40, 'final': 65},
        'connects_left': True,
        'dots': [{'x': -0.1, 'y': -0.4, 's': 7}, {'x': 0.1, 'y': -0.4, 's': 7}],
    },
    'ك': {
        'isolated': [(0.3, 0.25), (0.1, 0.05), (-0.1, -0.15), (0, -0.3), (0.2, -0.1)],
        'initial': [(0.2, 0.18), (0.05, 0.02), (-0.1, -0.1), (-0.2, 0.05)],
        'medial': [(0.15, 0.12), (0.02, 0), (-0.1, -0.08), (-0.18, 0.05)],
        'final': [(0.2, 0.2), (0.05, 0.02), (-0.1, -0.12), (0, -0.25), (0.15, -0.08)],
        'width': {'isolated': 60, 'initial': 50, 'medial': 40, 'final': 55},
        'connects_left': True,
    },
    'ل': {
        'isolated': [(0, -0.4), (-0.1, 0.1), (0.05, 0.3), (0.25, 0.4)],
        'initial': [(0, -0.35), (-0.08, 0.08), (-0.2, 0.15)],
        'medial': [(0, -0.3), (-0.05, 0.05), (-0.15, 0.12)],
        'final': [(0, -0.38), (-0.1, 0.1), (0.05, 0.28), (0.22, 0.38)],
        'width': {'isolated': 35, 'initial': 30, 'medial': 25, 'final': 35},
        'connects_left': True,
    },
    'م': {
        'isolated': [(0.2, 0.1), (0, -0.15), (-0.2, 0.1), (0, 0.25), (0.2, 0.1), (0.35, 0.2)],
        'initial': [(0.15, 0.08), (0, -0.1), (-0.15, 0.08), (-0.25, 0.05)],
        'medial': [(0.12, 0.05), (0, -0.08), (-0.12, 0.05), (-0.2, 0.02)],
        'final': [(0.15, 0.08), (0, -0.12), (-0.18, 0.1), (0, 0.22), (0.18, 0.1), (0.32, 0.18)],
        'width': {'isolated': 55, 'initial': 45, 'medial': 35, 'final': 55},
        'connects_left': True,
    },
    'ن': {
        'isolated': [(0.3, 0.1), (0.15, 0.18), (0, 0.22), (-0.15, 0.18), (-0.3, 0.1)],
        'initial': [(0.2, 0.08), (0.1, 0.15), (0, 0.18), (-0.15, 0.1)],
        'medial': [(0.15, 0.05), (0.05, 0.12), (-0.05, 0.12), (-0.15, 0.05)],
        'final': [(0.2, 0.08), (0.08, 0.15), (-0.05, 0.18), (-0.2, 0.12), (-0.35, 0.05)],
        'width': {'isolated': 70, 'initial': 50, 'medial': 35, 'final': 65},
        'connects_left': True,
        'dots': [{'x': 0, 'y': -0.3, 's': 9}],
    },
    'ه': {
        'isolated': [(0.15, 0.08), (0, -0.1), (-0.15, 0.08), (0, 0.15), (0.15, 0.08)],
        'initial': [(0.12, 0.05), (0, -0.08), (-0.12, 0.05), (-0.2, 0.02)],
        'medial': [(0.1, 0.03), (0, -0.05), (-0.1, 0.03), (-0.15, 0)],
        'final': [(0.12, 0.05), (0, -0.08), (-0.12, 0.08), (0, 0.12), (0.12, 0.05)],
        'width': {'isolated': 40, 'initial': 35, 'medial': 28, 'final': 40},
        'connects_left': True,
    },
    'و': {
        'isolated': [(0.15, -0.15), (0, -0.05), (-0.1, 0.1), (0, 0.25), (0.1, 0.15), (0.12, 0), (-0.2, 0.35)],
        'initial': [(0.15, -0.15), (0, -0.05), (-0.1, 0.1), (0, 0.25), (0.1, 0.15), (0.12, 0), (-0.2, 0.35)],
        'medial': [(0.12, -0.1), (0, 0), (-0.08, 0.1), (0, 0.2), (0.08, 0.12), (-0.15, 0.3)],
        'final': [(0.12, -0.12), (0, 0), (-0.1, 0.12), (0, 0.22), (0.1, 0.12), (-0.18, 0.32)],
        'width': {'isolated': 40, 'initial': 40, 'medial': 35, 'final': 40},
        'connects_left': False,
    },
    'ي': {
        'isolated': [(0.3, 0.1), (0.15, 0.18), (0, 0.22), (-0.15, 0.18), (-0.3, 0.1), (-0.35, 0.3)],
        'initial': [(0.2, 0.08), (0.1, 0.15), (0, 0.18), (-0.15, 0.1)],
        'medial': [(0.15, 0.05), (0.05, 0.12), (-0.05, 0.12), (-0.15, 0.05)],
        'final': [(0.2, 0.08), (0.08, 0.15), (-0.05, 0.2), (-0.2, 0.15), (-0.35, 0.08), (-0.4, 0.28)],
        'width': {'isolated': 75, 'initial': 50, 'medial': 35, 'final': 70},
        'connects_left': True,
        'dots': [{'x': -0.1, 'y': 0.45, 's': 7}, {'x': 0.1, 'y': 0.45, 's': 7}],
    },
    'ى': {
        'isolated': [(0.3, 0.1), (0.1, 0.22), (-0.1, 0.25), (-0.3, 0.12)],
        'initial': [(0.2, 0.08), (0.05, 0.18), (-0.1, 0.2), (-0.2, 0.1)],
        'medial': [(0.15, 0.05), (0.03, 0.12), (-0.08, 0.15), (-0.18, 0.08)],
        'final': [(0.2, 0.08), (0.05, 0.2), (-0.1, 0.22), (-0.28, 0.1)],
        'width': {'isolated': 70, 'initial': 50, 'medial': 38, 'final': 60},
        'connects_left': True,
    },
    'ة': {
        'isolated': [(0.12, 0.08), (0, -0.08), (-0.12, 0.08), (0, 0.12), (0.12, 0.08)],
        'initial': [(0.12, 0.08), (0, -0.08), (-0.12, 0.08), (0, 0.12), (0.12, 0.08)],
        'medial': [(0.1, 0.05), (0, -0.05), (-0.1, 0.05), (0, 0.1), (0.1, 0.05)],
        'final': [(0.12, 0.08), (0, -0.08), (-0.12, 0.08), (0, 0.12), (0.12, 0.08)],
        'width': {'isolated': 40, 'initial': 40, 'medial': 32, 'final': 40},
        'connects_left': False,
        'dots': [{'x': -0.05, 'y': -0.28, 's': 5}, {'x': 0.05, 'y': -0.28, 's': 5}],
    },
    'ء': {
        'isolated': [(0.08, -0.08), (-0.08, 0.08)],
        'initial': [(0.08, -0.08), (-0.08, 0.08)],
        'medial': [(0.05, -0.05), (-0.05, 0.05)],
        'final': [(0.08, -0.08), (-0.08, 0.08)],
        'width': {'isolated': 22, 'initial': 22, 'medial': 18, 'final': 22},
        'connects_left': False,
    },
    'أ': {
        'isolated': [(0, -0.4), (0, 0.4)],
        'initial': [(0, -0.4), (0, 0.4)],
        'medial': [(0, -0.3), (0, 0.2)],
        'final': [(0, -0.4), (0, 0.4)],
        'width': {'isolated': 25, 'initial': 25, 'medial': 20, 'final': 25},
        'connects_left': False,
        'dots': [{'x': 0, 'y': -0.55, 's': 7}],
    },
    'إ': {
        'isolated': [(0, -0.4), (0, 0.4)],
        'initial': [(0, -0.4), (0, 0.4)],
        'medial': [(0, -0.3), (0, 0.2)],
        'final': [(0, -0.4), (0, 0.4)],
        'width': {'isolated': 25, 'initial': 25, 'medial': 20, 'final': 25},
        'connects_left': False,
        'dots': [{'x': 0, 'y': 0.55, 's': 7}],
    },
    'آ': {
        'isolated': [(0, -0.4), (0, 0.4)],
        'initial': [(0, -0.4), (0, 0.4)],
        'medial': [(0, -0.3), (0, 0.2)],
        'final': [(0, -0.4), (0, 0.4)],
        'width': {'isolated': 25, 'initial': 25, 'medial': 20, 'final': 25},
        'connects_left': False,
    },
}


# ==================== محرك الرسم ====================

class ConnectedRenderer:
    """محرك رسم للحروف المتصلة"""
    
    def __init__(self):
        self.bg = (252, 248, 240)
        self.ink = (18, 12, 8)
        self.pen_angle = math.radians(48)
    
    def smooth(self, pts: List[Tuple], n: int = 10) -> List[Tuple]:
        """تنعيم Catmull-Rom"""
        if len(pts) < 4:
            return pts
        
        result = []
        ext = [pts[0]] + list(pts) + [pts[-1]]
        
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
            
            for t in np.linspace(0, 1, n, endpoint=False):
                t2, t3 = t*t, t*t*t
                x = 0.5 * (2*p1[0] + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
                y = 0.5 * (2*p1[1] + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
                result.append((x, y))
        
        result.append(ext[-2])
        return result
    
    def pressure(self, p: float) -> float:
        if p < 0.1:
            return 0.55 + p * 4
        elif p < 0.75:
            return 0.95 - (p - 0.1) * 0.1
        else:
            return 0.85 - (p - 0.75) * 3
    
    def width(self, dir: float, pres: float, base: float) -> int:
        af = abs(math.sin(dir - self.pen_angle))
        w = base * (0.45 + 0.55 * af) * pres
        return max(2, int(w))
    
    def stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base: float = 10) -> None:
        if len(pts) < 2:
            return
        
        sm = self.smooth(pts, 8) if len(pts) >= 4 else pts
        
        for i in range(len(sm) - 1):
            p1, p2 = sm[i], sm[i+1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            dir = math.atan2(dy, dx)
            
            prog = i / max(1, len(sm) - 1)
            pres = self.pressure(prog)
            w = self.width(dir, pres, base)
            
            draw.line([p1, p2], fill=self.ink, width=w)
            
            if w > 3:
                r = w // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink)
    
    def dot(self, draw: ImageDraw.Draw, x: float, y: float, s: float) -> None:
        r = s / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink)
    
    def connect(self, draw: ImageDraw.Draw, x1: float, y1: float, x2: float, y2: float, w: float = 5) -> None:
        draw.line([(x1, y1), (x2, y2)], fill=self.ink, width=int(w))
    
    def effects(self, img: Image.Image) -> Image.Image:
        blurred = img.filter(ImageFilter.GaussianBlur(0.4))
        return ImageEnhance.Contrast(blurred).enhance(1.12)


# ==================== نظام الكتابة المتصلة ====================

class ConnectedArabicSystem:
    """نظام الكتابة العربية المتصلة"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/connected_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.r = ConnectedRenderer()
        self.height = 60  # ارتفاع افتراضي للحرف
    
    def get_letter_form(self, letter: str, position: str) -> Tuple[List[Tuple], int]:
        """الحصول على شكل الحرف حسب موقعه"""
        if letter not in LETTER_FORMS:
            return [(0, 0)], 30
        
        form = LETTER_FORMS[letter]
        points = form.get(position, form['isolated'])
        width = form['width'].get(position, 50)
        
        return points, width
    
    def analyze_word(self, word: str) -> List[Tuple[str, str]]:
        """تحليل الكلمة وتحديد شكل كل حرف"""
        result = []
        letters = list(word)
        n = len(letters)
        
        for i, letter in enumerate(letters):
            if letter == ' ':
                continue
            
            # تحديد ما إذا كان الحرف السابق يتصل
            prev_connects = False
            if i > 0:
                prev_letter = letters[i-1]
                if prev_letter in LETTER_FORMS:
                    prev_connects = LETTER_FORMS[prev_letter].get('connects_left', True)
                    if prev_letter in NON_CONNECTING:
                        prev_connects = False
            
            # تحديد ما إذا كان الحرف الحالي يتصل من اليسار
            curr_connects = letter in LETTER_FORMS and LETTER_FORMS[letter].get('connects_left', True)
            if letter in NON_CONNECTING:
                curr_connects = False
            
            # تحديد ما إذا كان هناك حرف بعده
            has_next = i < n - 1 and letters[i+1] != ' '
            
            # تحديد الشكل
            if not prev_connects and not has_next:
                position = 'isolated'
            elif not prev_connects and has_next:
                position = 'initial'
            elif prev_connects and has_next and curr_connects:
                position = 'medial'
            elif prev_connects and (not has_next or not curr_connects):
                position = 'final'
            else:
                position = 'isolated'
            
            result.append((letter, position))
        
        return result
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة متصلة"""
        analysis = self.analyze_word(word)
        
        # حساب العرض الكلي
        total_width = sum(self.get_letter_form(l, p)[1] for l, p in analysis)
        spacing = len(analysis) * 5
        
        if canvas_size is None:
            canvas_size = (max(250, total_width + spacing + 80), 180)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        baseline = canvas_size[1] // 2
        x = canvas_size[0] - 50
        
        prev_end_x = None
        prev_connects = False
        
        for letter, position in analysis:
            points, width = self.get_letter_form(letter, position)
            
            cx = x - width // 2
            cy = baseline
            
            # رسم خط الربط
            if prev_end_x and prev_connects:
                curr_connects_right = letter not in NON_CONNECTING
                if curr_connects_right:
                    self.r.connect(draw, prev_end_x, baseline, cx + width//2, baseline, 5)
            
            # تحويل النقاط
            actual_pts = [(cx + p[0] * width, cy + p[1] * self.height) for p in points]
            
            # رسم الحرف
            self.r.stroke(draw, actual_pts, 9)
            
            # رسم النقاط
            if letter in LETTER_FORMS and 'dots' in LETTER_FORMS[letter]:
                for d in LETTER_FORMS[letter]['dots']:
                    dx = cx + d['x'] * width
                    dy = cy + d['y'] * self.height
                    self.r.dot(draw, dx, dy, d['s'])
            
            # تحديث للحرف التالي
            prev_end_x = cx - width // 2
            prev_connects = letter in LETTER_FORMS and LETTER_FORMS[letter].get('connects_left', True)
            if letter in NON_CONNECTING:
                prev_connects = False
            
            x -= width + 5
        
        return self.r.effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_width = 0
        for word in words:
            analysis = self.analyze_word(word)
            total_width += sum(self.get_letter_form(l, p)[1] for l, p in analysis)
            total_width += len(analysis) * 5 + 50
        
        canvas_size = (max(700, total_width + 100), 180)
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        baseline = canvas_size[1] // 2
        x = canvas_size[0] - 50
        
        for word in words:
            analysis = self.analyze_word(word)
            prev_end_x = None
            prev_connects = False
            
            for letter, position in analysis:
                points, width = self.get_letter_form(letter, position)
                
                cx = x - width // 2
                cy = baseline
                
                if prev_end_x and prev_connects:
                    curr_connects_right = letter not in NON_CONNECTING
                    if curr_connects_right:
                        self.r.connect(draw, prev_end_x, baseline, cx + width//2, baseline, 4)
                
                actual_pts = [(cx + p[0] * width, cy + p[1] * self.height * 0.85) for p in points]
                self.r.stroke(draw, actual_pts, 7)
                
                if letter in LETTER_FORMS and 'dots' in LETTER_FORMS[letter]:
                    for d in LETTER_FORMS[letter]['dots']:
                        dx = cx + d['x'] * width
                        dy = cy + d['y'] * self.height * 0.85
                        self.r.dot(draw, dx, dy, d['s'] * 0.85)
                
                prev_end_x = cx - width // 2
                prev_connects = letter in LETTER_FORMS and LETTER_FORMS[letter].get('connects_left', True)
                if letter in NON_CONNECTING:
                    prev_connects = False
                
                x -= width + 4
            
            x -= 45
        
        return self.r.effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي المتصل")
        print("="*60)
        
        # كلمات
        words = ['بسم', 'الله', 'محمد', 'سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم', 'شمس', 'قمر', 'الرحمن', 'الرحيم']
        
        for word in words:
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            analysis = self.analyze_word(word)
            forms = ', '.join([f"{l}({p[0]})" for l, p in analysis])
            print(f"✅ {word}: {forms}")
        
        # جمل
        sentences = [
            'بسم الله الرحمن الرحيم',
            'السلام عليكم',
            'الحمد لله',
            'محمد رسول الله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.render_sentence(sentence)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        print(f"\n✅ تم إنشاء العرض في: {self.output_dir}")


def main():
    system = ConnectedArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

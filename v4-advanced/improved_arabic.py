#!/usr/bin/env python3
"""
نظام الخط العربي المحسّن
========================
- أشكال حروف محسّنة
- كلمات خاصة (الله، محمد، بسم)
- ربط أفضل بين الحروف
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple, Optional

# ==================== الحروف غير المتصلة ====================
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== مسارات الحروف المحسّنة ====================
# كل مسار يبدأ من نقطة الاتصال اليمنى وينتهي في نقطة الاتصال اليسرى
# baseline = 0 هو خط الأساس

LETTERS = {
    'ا': {
        'isolated': [(0.5, -0.9), (0.5, 0.1)],
        'initial': [(0.5, -0.9), (0.5, 0.1)],
        'medial': [(0.5, -0.7), (0.5, 0.1)],
        'final': [(0.5, -0.9), (0.5, 0.1)],
        'width': 25,
        'connects': False,
    },
    'ب': {
        'isolated': [(0, 0), (0.15, 0.15), (0.5, 0.25), (0.85, 0.15), (1, 0)],
        'initial': [(0, 0), (0.2, 0.15), (0.5, 0.2), (0.8, 0.1), (1, 0)],
        'medial': [(0, 0), (0.2, 0.12), (0.5, 0.15), (0.8, 0.1), (1, 0)],
        'final': [(0, 0), (0.2, 0.18), (0.5, 0.25), (0.85, 0.15), (1, 0)],
        'width': 70,
        'connects': True,
        'dots': {'below': [(0.5, 0.55, 10)]},
    },
    'ت': {
        'isolated': [(0, 0), (0.15, 0.15), (0.5, 0.25), (0.85, 0.15), (1, 0)],
        'initial': [(0, 0), (0.2, 0.15), (0.5, 0.2), (0.8, 0.1), (1, 0)],
        'medial': [(0, 0), (0.2, 0.12), (0.5, 0.15), (0.8, 0.1), (1, 0)],
        'final': [(0, 0), (0.2, 0.18), (0.5, 0.25), (0.85, 0.15), (1, 0)],
        'width': 70,
        'connects': True,
        'dots': {'above': [(0.4, -0.4, 8), (0.6, -0.4, 8)]},
    },
    'ث': {
        'isolated': [(0, 0), (0.15, 0.15), (0.5, 0.25), (0.85, 0.15), (1, 0)],
        'initial': [(0, 0), (0.2, 0.15), (0.5, 0.2), (0.8, 0.1), (1, 0)],
        'medial': [(0, 0), (0.2, 0.12), (0.5, 0.15), (0.8, 0.1), (1, 0)],
        'final': [(0, 0), (0.2, 0.18), (0.5, 0.25), (0.85, 0.15), (1, 0)],
        'width': 70,
        'connects': True,
        'dots': {'above': [(0.5, -0.55, 7), (0.35, -0.35, 7), (0.65, -0.35, 7)]},
    },
    'ج': {
        'isolated': [(0, 0), (0.2, 0.2), (0.5, 0.5), (0.7, 0.4), (0.5, 0.1), (0.3, -0.1), (0.5, -0.2)],
        'initial': [(0, 0), (0.15, 0.15), (0.35, 0.3), (0.5, 0.2), (0.7, 0.05), (1, 0)],
        'medial': [(0, 0), (0.15, 0.12), (0.3, 0.2), (0.5, 0.15), (0.7, 0.05), (1, 0)],
        'final': [(0, 0), (0.2, 0.25), (0.5, 0.5), (0.7, 0.35), (0.5, 0.1), (0.3, -0.1)],
        'width': 65,
        'connects': True,
        'dots': {'inside': [(0.45, 0.25, 9)]},
    },
    'ح': {
        'isolated': [(0, 0), (0.2, 0.2), (0.5, 0.5), (0.7, 0.4), (0.5, 0.1), (0.3, -0.1), (0.5, -0.2)],
        'initial': [(0, 0), (0.15, 0.15), (0.35, 0.3), (0.5, 0.2), (0.7, 0.05), (1, 0)],
        'medial': [(0, 0), (0.15, 0.12), (0.3, 0.2), (0.5, 0.15), (0.7, 0.05), (1, 0)],
        'final': [(0, 0), (0.2, 0.25), (0.5, 0.5), (0.7, 0.35), (0.5, 0.1), (0.3, -0.1)],
        'width': 70,
        'connects': True,
    },
    'خ': {
        'isolated': [(0, 0), (0.2, 0.2), (0.5, 0.5), (0.7, 0.4), (0.5, 0.1), (0.3, -0.1), (0.5, -0.2)],
        'initial': [(0, 0), (0.15, 0.15), (0.35, 0.3), (0.5, 0.2), (0.7, 0.05), (1, 0)],
        'medial': [(0, 0), (0.15, 0.12), (0.3, 0.2), (0.5, 0.15), (0.7, 0.05), (1, 0)],
        'final': [(0, 0), (0.2, 0.25), (0.5, 0.5), (0.7, 0.35), (0.5, 0.1), (0.3, -0.1)],
        'width': 70,
        'connects': True,
        'dots': {'above': [(0.4, -0.4, 9)]},
    },
    'د': {
        'isolated': [(0, 0), (0.3, -0.2), (0.6, -0.1), (0.8, 0.1), (1, 0.15)],
        'initial': [(0, 0), (0.3, -0.2), (0.6, -0.1), (0.8, 0.1), (1, 0.15)],
        'medial': [(0, 0), (0.25, -0.15), (0.5, -0.08), (0.75, 0.08), (1, 0.12)],
        'final': [(0, 0), (0.3, -0.2), (0.6, -0.1), (0.8, 0.1), (1, 0.15)],
        'width': 45,
        'connects': False,
    },
    'ذ': {
        'isolated': [(0, 0), (0.3, -0.2), (0.6, -0.1), (0.8, 0.1), (1, 0.15)],
        'initial': [(0, 0), (0.3, -0.2), (0.6, -0.1), (0.8, 0.1), (1, 0.15)],
        'medial': [(0, 0), (0.25, -0.15), (0.5, -0.08), (0.75, 0.08), (1, 0.12)],
        'final': [(0, 0), (0.3, -0.2), (0.6, -0.1), (0.8, 0.1), (1, 0.15)],
        'width': 45,
        'connects': False,
        'dots': {'above': [(0.4, -0.5, 9)]},
    },
    'ر': {
        'isolated': [(0, 0), (0.3, -0.15), (0.5, 0.1), (0.6, 0.5)],
        'initial': [(0, 0), (0.3, -0.15), (0.5, 0.1), (0.6, 0.5)],
        'medial': [(0, 0), (0.25, -0.1), (0.45, 0.1), (0.55, 0.4)],
        'final': [(0, 0), (0.3, -0.15), (0.5, 0.1), (0.6, 0.5)],
        'width': 35,
        'connects': False,
    },
    'ز': {
        'isolated': [(0, 0), (0.3, -0.15), (0.5, 0.1), (0.6, 0.5)],
        'initial': [(0, 0), (0.3, -0.15), (0.5, 0.1), (0.6, 0.5)],
        'medial': [(0, 0), (0.25, -0.1), (0.45, 0.1), (0.55, 0.4)],
        'final': [(0, 0), (0.3, -0.15), (0.5, 0.1), (0.6, 0.5)],
        'width': 35,
        'connects': False,
        'dots': {'above': [(0.3, -0.5, 9)]},
    },
    'س': {
        'isolated': [(0, 0), (0.12, -0.2), (0.22, 0), (0.35, -0.2), (0.48, 0), (0.62, -0.2), (0.75, 0), (1, 0)],
        'initial': [(0, 0), (0.15, -0.18), (0.28, 0), (0.42, -0.18), (0.58, 0), (0.72, -0.18), (0.85, 0), (1, 0)],
        'medial': [(0, 0), (0.12, -0.15), (0.25, 0), (0.38, -0.15), (0.52, 0), (0.65, -0.15), (0.78, 0), (1, 0)],
        'final': [(0, 0), (0.12, -0.2), (0.25, 0), (0.38, -0.2), (0.52, 0), (0.65, -0.2), (0.8, 0), (1, 0)],
        'width': 90,
        'connects': True,
    },
    'ش': {
        'isolated': [(0, 0), (0.12, -0.2), (0.22, 0), (0.35, -0.2), (0.48, 0), (0.62, -0.2), (0.75, 0), (1, 0)],
        'initial': [(0, 0), (0.15, -0.18), (0.28, 0), (0.42, -0.18), (0.58, 0), (0.72, -0.18), (0.85, 0), (1, 0)],
        'medial': [(0, 0), (0.12, -0.15), (0.25, 0), (0.38, -0.15), (0.52, 0), (0.65, -0.15), (0.78, 0), (1, 0)],
        'final': [(0, 0), (0.12, -0.2), (0.25, 0), (0.38, -0.2), (0.52, 0), (0.65, -0.2), (0.8, 0), (1, 0)],
        'width': 90,
        'connects': True,
        'dots': {'above': [(0.5, -0.55, 7), (0.35, -0.38, 7), (0.65, -0.38, 7)]},
    },
    'ص': {
        'isolated': [(0, 0), (0.15, -0.15), (0.5, -0.2), (0.75, -0.1), (0.85, 0.1), (0.95, 0.45)],
        'initial': [(0, 0), (0.2, -0.12), (0.5, -0.15), (0.8, -0.05), (1, 0)],
        'medial': [(0, 0), (0.18, -0.1), (0.45, -0.12), (0.75, -0.03), (1, 0)],
        'final': [(0, 0), (0.15, -0.15), (0.5, -0.2), (0.75, -0.08), (0.88, 0.12), (0.98, 0.5)],
        'width': 80,
        'connects': True,
    },
    'ض': {
        'isolated': [(0, 0), (0.15, -0.15), (0.5, -0.2), (0.75, -0.1), (0.85, 0.1), (0.95, 0.45)],
        'initial': [(0, 0), (0.2, -0.12), (0.5, -0.15), (0.8, -0.05), (1, 0)],
        'medial': [(0, 0), (0.18, -0.1), (0.45, -0.12), (0.75, -0.03), (1, 0)],
        'final': [(0, 0), (0.15, -0.15), (0.5, -0.2), (0.75, -0.08), (0.88, 0.12), (0.98, 0.5)],
        'width': 80,
        'connects': True,
        'dots': {'above': [(0.5, -0.5, 9)]},
    },
    'ط': {
        'isolated': [(0, 0.15), (0.2, -0.05), (0.5, -0.15), (0.8, -0.05), (1, 0.15), (0.5, -0.6)],
        'initial': [(0, 0.1), (0.2, -0.05), (0.5, -0.12), (0.8, -0.02), (1, 0.1)],
        'medial': [(0, 0.08), (0.2, -0.03), (0.5, -0.1), (0.8, -0.01), (1, 0.08)],
        'final': [(0, 0.12), (0.2, -0.05), (0.5, -0.15), (0.8, -0.03), (1, 0.15)],
        'width': 60,
        'connects': True,
    },
    'ظ': {
        'isolated': [(0, 0.15), (0.2, -0.05), (0.5, -0.15), (0.8, -0.05), (1, 0.15), (0.5, -0.6)],
        'initial': [(0, 0.1), (0.2, -0.05), (0.5, -0.12), (0.8, -0.02), (1, 0.1)],
        'medial': [(0, 0.08), (0.2, -0.03), (0.5, -0.1), (0.8, -0.01), (1, 0.08)],
        'final': [(0, 0.12), (0.2, -0.05), (0.5, -0.15), (0.8, -0.03), (1, 0.15)],
        'width': 60,
        'connects': True,
        'dots': {'above': [(0.65, -0.7, 9)]},
    },
    'ع': {
        'isolated': [(0, 0), (0.2, -0.25), (0.4, 0), (0.5, 0.35), (0.4, 0.55), (0.2, 0.4), (0, 0.1)],
        'initial': [(0, 0), (0.2, -0.2), (0.4, -0.1), (0.6, 0.05), (1, 0)],
        'medial': [(0, 0), (0.18, -0.15), (0.35, -0.08), (0.55, 0.03), (1, 0)],
        'final': [(0, 0), (0.2, -0.22), (0.4, 0.02), (0.5, 0.38), (0.38, 0.55), (0.18, 0.38)],
        'width': 55,
        'connects': True,
    },
    'غ': {
        'isolated': [(0, 0), (0.2, -0.25), (0.4, 0), (0.5, 0.35), (0.4, 0.55), (0.2, 0.4), (0, 0.1)],
        'initial': [(0, 0), (0.2, -0.2), (0.4, -0.1), (0.6, 0.05), (1, 0)],
        'medial': [(0, 0), (0.18, -0.15), (0.35, -0.08), (0.55, 0.03), (1, 0)],
        'final': [(0, 0), (0.2, -0.22), (0.4, 0.02), (0.5, 0.38), (0.38, 0.55), (0.18, 0.38)],
        'width': 55,
        'connects': True,
        'dots': {'above': [(0.3, -0.5, 9)]},
    },
    'ف': {
        'isolated': [(0, 0), (0.2, -0.25), (0.5, -0.3), (0.8, -0.2), (1, 0), (1.05, 0.4)],
        'initial': [(0, 0), (0.2, -0.2), (0.5, -0.25), (0.8, -0.15), (1, 0)],
        'medial': [(0, 0), (0.18, -0.15), (0.45, -0.2), (0.75, -0.1), (1, 0)],
        'final': [(0, 0), (0.2, -0.25), (0.5, -0.3), (0.8, -0.18), (1, 0.02), (1.08, 0.45)],
        'width': 65,
        'connects': True,
        'dots': {'above': [(0.5, -0.6, 9)]},
    },
    'ق': {
        'isolated': [(0, 0), (0.2, -0.35), (0.5, -0.4), (0.8, -0.3), (1, 0), (1.05, 0.55)],
        'initial': [(0, 0), (0.2, -0.28), (0.5, -0.32), (0.8, -0.2), (1, 0)],
        'medial': [(0, 0), (0.18, -0.22), (0.45, -0.26), (0.75, -0.15), (1, 0)],
        'final': [(0, 0), (0.2, -0.35), (0.5, -0.4), (0.8, -0.28), (1, 0.02), (1.08, 0.6)],
        'width': 65,
        'connects': True,
        'dots': {'above': [(0.4, -0.65, 8), (0.6, -0.65, 8)]},
    },
    'ك': {
        'isolated': [(0, 0.3), (0.25, 0), (0.45, -0.25), (0.35, -0.45), (0.15, -0.25), (0.25, 0)],
        'initial': [(0, 0.2), (0.25, 0), (0.45, -0.18), (0.65, -0.05), (1, 0)],
        'medial': [(0, 0.15), (0.22, 0), (0.4, -0.12), (0.6, -0.02), (1, 0)],
        'final': [(0, 0.28), (0.25, 0), (0.45, -0.22), (0.35, -0.42), (0.15, -0.22)],
        'width': 55,
        'connects': True,
    },
    'ل': {
        'isolated': [(0.5, -0.85), (0.5, 0), (0.65, 0.2), (0.9, 0.3)],
        'initial': [(0.5, -0.8), (0.5, 0), (0.7, 0.08), (1, 0)],
        'medial': [(0.5, -0.65), (0.5, 0), (0.7, 0.05), (1, 0)],
        'final': [(0.5, -0.85), (0.5, 0), (0.65, 0.22), (0.92, 0.32)],
        'width': 35,
        'connects': True,
    },
    'م': {
        'isolated': [(0, 0), (0.25, -0.25), (0.5, -0.25), (0.75, 0), (0.5, 0.2), (0.25, 0.2), (0, 0), (0.4, 0.35)],
        'initial': [(0, 0), (0.25, -0.2), (0.5, -0.2), (0.75, 0), (1, 0)],
        'medial': [(0, 0), (0.22, -0.15), (0.45, -0.15), (0.7, 0), (1, 0)],
        'final': [(0, 0), (0.25, -0.25), (0.5, -0.25), (0.75, 0), (0.5, 0.22), (0.25, 0.22), (0, 0), (0.42, 0.38)],
        'width': 50,
        'connects': True,
    },
    'ن': {
        'isolated': [(0, 0), (0.2, 0.2), (0.5, 0.28), (0.8, 0.2), (1, 0)],
        'initial': [(0, 0), (0.2, 0.15), (0.5, 0.2), (0.8, 0.12), (1, 0)],
        'medial': [(0, 0), (0.18, 0.12), (0.45, 0.15), (0.75, 0.1), (1, 0)],
        'final': [(0, 0), (0.2, 0.2), (0.5, 0.28), (0.8, 0.18), (1, 0)],
        'width': 65,
        'connects': True,
        'dots': {'above': [(0.5, -0.35, 10)]},
    },
    'ه': {
        'isolated': [(0, 0), (0.2, -0.15), (0.5, -0.15), (0.8, 0), (0.5, 0.15), (0.2, 0.15), (0, 0)],
        'initial': [(0, 0), (0.2, -0.12), (0.5, -0.12), (0.8, 0), (1, 0)],
        'medial': [(0, 0), (0.18, -0.1), (0.45, -0.1), (0.75, 0), (1, 0)],
        'final': [(0, 0), (0.2, -0.15), (0.5, -0.15), (0.8, 0), (0.5, 0.15), (0.2, 0.15), (0, 0)],
        'width': 40,
        'connects': True,
    },
    'و': {
        'isolated': [(0, 0), (0.2, -0.2), (0.35, 0), (0.4, 0.25), (0.3, 0.4), (0.15, 0.25), (0.25, 0), (0.6, 0.5)],
        'initial': [(0, 0), (0.2, -0.2), (0.35, 0), (0.4, 0.25), (0.3, 0.4), (0.15, 0.25), (0.25, 0), (0.6, 0.5)],
        'medial': [(0, 0), (0.18, -0.15), (0.32, 0), (0.38, 0.2), (0.28, 0.35), (0.12, 0.2), (0.22, 0), (0.55, 0.45)],
        'final': [(0, 0), (0.2, -0.2), (0.35, 0), (0.4, 0.25), (0.3, 0.4), (0.15, 0.25), (0.25, 0), (0.6, 0.5)],
        'width': 40,
        'connects': False,
    },
    'ي': {
        'isolated': [(0, 0), (0.2, 0.2), (0.5, 0.28), (0.8, 0.2), (1, 0), (1.05, 0.45)],
        'initial': [(0, 0), (0.2, 0.15), (0.5, 0.2), (0.8, 0.12), (1, 0)],
        'medial': [(0, 0), (0.18, 0.12), (0.45, 0.15), (0.75, 0.1), (1, 0)],
        'final': [(0, 0), (0.2, 0.22), (0.5, 0.3), (0.8, 0.2), (1, 0), (1.08, 0.48)],
        'width': 65,
        'connects': True,
        'dots': {'below': [(0.4, 0.6, 8), (0.6, 0.6, 8)]},
    },
    'ى': {
        'isolated': [(0, 0), (0.2, 0.25), (0.5, 0.32), (0.8, 0.22), (1, 0)],
        'initial': [(0, 0), (0.2, 0.18), (0.5, 0.22), (0.8, 0.15), (1, 0)],
        'medial': [(0, 0), (0.18, 0.14), (0.45, 0.18), (0.75, 0.12), (1, 0)],
        'final': [(0, 0), (0.2, 0.25), (0.5, 0.32), (0.8, 0.2), (1, 0)],
        'width': 60,
        'connects': True,
    },
    'ة': {
        'isolated': [(0, 0), (0.2, -0.12), (0.5, -0.12), (0.8, 0), (0.5, 0.12), (0.2, 0.12), (0, 0)],
        'initial': [(0, 0), (0.2, -0.12), (0.5, -0.12), (0.8, 0), (0.5, 0.12), (0.2, 0.12), (0, 0)],
        'medial': [(0, 0), (0.18, -0.1), (0.45, -0.1), (0.75, 0), (0.45, 0.1), (0.18, 0.1), (0, 0)],
        'final': [(0, 0), (0.2, -0.12), (0.5, -0.12), (0.8, 0), (0.5, 0.12), (0.2, 0.12), (0, 0)],
        'width': 38,
        'connects': False,
        'dots': {'above': [(0.45, -0.38, 6), (0.55, -0.38, 6)]},
    },
    'أ': {
        'isolated': [(0.5, -0.9), (0.5, 0.1)],
        'initial': [(0.5, -0.9), (0.5, 0.1)],
        'medial': [(0.5, -0.7), (0.5, 0.1)],
        'final': [(0.5, -0.9), (0.5, 0.1)],
        'width': 25,
        'connects': False,
        'dots': {'above': [(0.5, -1.1, 8)]},
    },
    'إ': {
        'isolated': [(0.5, -0.9), (0.5, 0.1)],
        'initial': [(0.5, -0.9), (0.5, 0.1)],
        'medial': [(0.5, -0.7), (0.5, 0.1)],
        'final': [(0.5, -0.9), (0.5, 0.1)],
        'width': 25,
        'connects': False,
        'dots': {'below': [(0.5, 0.3, 8)]},
    },
    'آ': {
        'isolated': [(0.5, -0.9), (0.5, 0.1)],
        'initial': [(0.5, -0.9), (0.5, 0.1)],
        'medial': [(0.5, -0.7), (0.5, 0.1)],
        'final': [(0.5, -0.9), (0.5, 0.1)],
        'width': 25,
        'connects': False,
    },
}

# ==================== الكلمات الخاصة ====================
SPECIAL_WORDS = {
    'الله': {
        'path': [
            # الألف الطويلة
            (0, -0.9), (0, 0.1),
            # اللام الأولى
            (0.15, 0), (0.25, -0.85), (0.25, 0),
            # اللام الثانية
            (0.35, 0), (0.45, -0.85), (0.45, 0),
            # الهاء المميزة
            (0.55, 0), (0.65, -0.15), (0.8, -0.15), (0.95, 0), (0.8, 0.15), (0.65, 0.15), (0.55, 0),
        ],
        'width': 140,
        'dots': [],
    },
    'محمد': {
        'path': [
            # الميم
            (0, 0), (0.1, -0.2), (0.2, -0.2), (0.3, 0), (0.2, 0.15), (0.1, 0.15), (0, 0),
            # الحاء
            (0.35, 0), (0.45, 0.15), (0.6, 0.35), (0.7, 0.25), (0.55, 0.05), (0.4, -0.05),
            # الميم الثانية
            (0.55, 0), (0.65, -0.18), (0.75, -0.18), (0.85, 0), (0.75, 0.12), (0.65, 0.12), (0.55, 0),
            # الدال
            (0.9, 0), (1.0, -0.15), (1.1, -0.05), (1.2, 0.1),
        ],
        'width': 170,
        'dots': [],
    },
    'بسم': {
        'path': [
            # الباء
            (0, 0), (0.1, 0.15), (0.25, 0.2), (0.4, 0.12), (0.5, 0),
            # السين
            (0.55, 0), (0.62, -0.15), (0.7, 0), (0.78, -0.15), (0.86, 0), (0.94, -0.15), (1.02, 0),
            # الميم
            (1.08, 0), (1.18, -0.18), (1.28, -0.18), (1.38, 0), (1.28, 0.12), (1.18, 0.12), (1.08, 0),
        ],
        'width': 190,
        'dots': [(0.25, 0.45, 10)],  # نقطة الباء
    },
}


# ==================== محرك الرسم ====================

class ImprovedRenderer:
    def __init__(self):
        self.bg = (252, 248, 240)
        self.ink = (12, 8, 5)
        self.pen_angle = math.radians(52)
    
    def smooth(self, pts: List[Tuple], n: int = 15) -> List[Tuple]:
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
            return 0.55 + p * 4.5
        elif p < 0.85:
            return 1.0 - (p - 0.1) * 0.12
        else:
            return 0.9 - (p - 0.85) * 4
    
    def width(self, dir: float, pres: float, base: float) -> int:
        af = abs(math.sin(dir - self.pen_angle))
        w = base * (0.35 + 0.65 * af) * pres
        return max(3, int(w))
    
    def stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base: float = 14) -> None:
        if len(pts) < 2:
            return
        
        sm = self.smooth(pts, 12) if len(pts) >= 4 else pts
        
        for i in range(len(sm) - 1):
            p1, p2 = sm[i], sm[i+1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            dir = math.atan2(dy, dx)
            
            prog = i / max(1, len(sm) - 1)
            pres = self.pressure(prog)
            w = self.width(dir, pres, base)
            
            draw.line([p1, p2], fill=self.ink, width=w)
            
            if w > 4:
                r = w // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink)
    
    def dot(self, draw: ImageDraw.Draw, x: float, y: float, s: float) -> None:
        r = s / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink)
    
    def effects(self, img: Image.Image) -> Image.Image:
        blurred = img.filter(ImageFilter.GaussianBlur(0.6))
        return ImageEnhance.Contrast(blurred).enhance(1.18)


# ==================== نظام الكتابة المحسّن ====================

class ImprovedArabicSystem:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/improved_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.r = ImprovedRenderer()
        self.scale_y = 55
    
    def get_position(self, i: int, n: int, prev_connects: bool, curr_connects: bool) -> str:
        """تحديد موقع الحرف"""
        if n == 1:
            return 'isolated'
        
        has_next = i < n - 1
        
        if i == 0:
            return 'initial' if has_next and curr_connects else 'isolated'
        elif i == n - 1:
            return 'final' if prev_connects else 'isolated'
        else:
            if prev_connects and curr_connects:
                return 'medial'
            elif prev_connects:
                return 'final'
            elif curr_connects:
                return 'initial'
            else:
                return 'isolated'
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة"""
        # التحقق من الكلمات الخاصة
        if word in SPECIAL_WORDS:
            return self.render_special_word(word, canvas_size)
        
        letters = [c for c in word if c in LETTERS]
        n = len(letters)
        
        if n == 0:
            img = Image.new('RGB', (200, 150), self.r.bg)
            return img
        
        # حساب العرض
        total_width = sum(LETTERS[l]['width'] for l in letters) + (n - 1) * 5
        
        if canvas_size is None:
            canvas_size = (max(280, total_width + 100), 180)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        prev_connects = False
        
        for i, letter in enumerate(letters):
            ldata = LETTERS[letter]
            curr_connects = ldata['connects']
            
            pos = self.get_position(i, n, prev_connects, curr_connects)
            path = ldata.get(pos, ldata['isolated'])
            width = ldata['width']
            
            # تحويل النقاط
            pts = [(cx - p[0] * width, cy + p[1] * self.scale_y) for p in path]
            
            # رسم المسار
            self.r.stroke(draw, pts, 13)
            
            # رسم النقاط
            if 'dots' in ldata:
                for dot_type, dots in ldata['dots'].items():
                    for dx, dy, ds in dots:
                        self.r.dot(draw, cx - dx * width, cy + dy * self.scale_y, ds)
            
            # خط الربط
            if prev_connects and letter not in NON_CONNECTING:
                # رسم خط ربط قصير
                pass
            
            prev_connects = curr_connects and letter not in NON_CONNECTING
            cx -= width + 8
        
        return self.r.effects(img)
    
    def render_special_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة خاصة"""
        sw = SPECIAL_WORDS[word]
        width = sw['width']
        
        if canvas_size is None:
            canvas_size = (max(300, width + 100), 180)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        # تحويل النقاط
        pts = [(cx - p[0] * width, cy + p[1] * self.scale_y) for p in sw['path']]
        
        # رسم المسار
        self.r.stroke(draw, pts, 14)
        
        # رسم النقاط
        for dx, dy, ds in sw.get('dots', []):
            self.r.dot(draw, cx - dx * width, cy + dy * self.scale_y, ds)
        
        return self.r.effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_width = 0
        for word in words:
            if word in SPECIAL_WORDS:
                total_width += SPECIAL_WORDS[word]['width']
            else:
                letters = [c for c in word if c in LETTERS]
                total_width += sum(LETTERS[l]['width'] for l in letters) + len(letters) * 5
            total_width += 50
        
        canvas_size = (max(800, total_width + 100), 180)
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        for word in words:
            if word in SPECIAL_WORDS:
                sw = SPECIAL_WORDS[word]
                width = sw['width']
                pts = [(cx - p[0] * width, cy + p[1] * self.scale_y * 0.9) for p in sw['path']]
                self.r.stroke(draw, pts, 12)
                for dx, dy, ds in sw.get('dots', []):
                    self.r.dot(draw, cx - dx * width, cy + dy * self.scale_y * 0.9, ds * 0.9)
                cx -= width + 50
            else:
                letters = [c for c in word if c in LETTERS]
                n = len(letters)
                prev_connects = False
                
                for i, letter in enumerate(letters):
                    ldata = LETTERS[letter]
                    curr_connects = ldata['connects']
                    pos = self.get_position(i, n, prev_connects, curr_connects)
                    path = ldata.get(pos, ldata['isolated'])
                    width = ldata['width']
                    
                    pts = [(cx - p[0] * width, cy + p[1] * self.scale_y * 0.85) for p in path]
                    self.r.stroke(draw, pts, 11)
                    
                    if 'dots' in ldata:
                        for dot_type, dots in ldata['dots'].items():
                            for dx, dy, ds in dots:
                                self.r.dot(draw, cx - dx * width, cy + dy * self.scale_y * 0.85, ds * 0.85)
                    
                    prev_connects = curr_connects and letter not in NON_CONNECTING
                    cx -= width + 6
                
                cx -= 40
        
        return self.r.effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي المحسّن")
        print("="*60)
        
        # كلمات خاصة
        for word in SPECIAL_WORDS.keys():
            img = self.render_word(word)
            img.save(self.output_dir / f"special_{word}.png")
            print(f"✅ خاص: {word}")
        
        # كلمات عادية
        words = ['سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم', 'شمس', 'قمر']
        for word in words:
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # جمل
        sentences = [
            'بسم الله',
            'السلام عليكم',
            'محمد رسول الله',
            'الحمد لله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.render_sentence(sentence)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        print(f"\n✅ تم في: {self.output_dir}")


def main():
    system = ImprovedArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

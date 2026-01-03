#!/usr/bin/env python3
"""
نظام الخط العربي الموحد - كلمات متصلة
=====================================
- يرسم كل كلمة كمسار واحد متصل
- ربط طبيعي بين الحروف
- نتائج أقرب للخط الحقيقي
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple

# ==================== الإعدادات ====================
BG = (250, 246, 238)
INK = (15, 10, 5)

# الحروف التي لا تتصل من اليسار
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== مسارات الحروف ====================
# كل حرف له مسار نسبي (0-1) يُحوّل حسب الموقع والحجم

LETTER_DATA = {
    'ا': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False, 'entry': (0.5, 0.5), 'exit': (0.5, 0.5)},
    'ب': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 65, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (0, 0.4), 'dots': [(0.5, 1.5, 10)]},
    'ت': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 65, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (0, 0.4), 'dots': [(0.4, -0.6, 7), (0.6, -0.6, 7)]},
    'ث': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 65, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (0, 0.4), 'dots': [(0.5, -0.9, 6), (0.35, -0.5, 6), (0.65, -0.5, 6)]},
    'ج': {'segments': [[(1, 0.3), (0.6, 0.5), (0.4, 0.9), (0.2, 0.6), (0.4, 0.2), (0.7, 0.3), (1, 0.3)]], 'w': 50, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0.2, 0.5), 'dots': [(0.45, 0.6, 8)]},
    'ح': {'segments': [[(1, 0.3), (0.6, 0.5), (0.4, 0.9), (0.2, 0.6), (0.4, 0.2), (0.7, 0.3), (1, 0.3)]], 'w': 55, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0.2, 0.5)},
    'خ': {'segments': [[(1, 0.3), (0.6, 0.5), (0.4, 0.9), (0.2, 0.6), (0.4, 0.2), (0.7, 0.3), (1, 0.3)]], 'w': 55, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0.2, 0.5), 'dots': [(0.5, -0.4, 9)]},
    'د': {'segments': [[(1, 0.3), (0.6, 0.2), (0.3, 0.5), (0, 0.8)]], 'w': 40, 'h': 35, 'conn_l': False, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0, 0.8)},
    'ذ': {'segments': [[(1, 0.3), (0.6, 0.2), (0.3, 0.5), (0, 0.8)]], 'w': 40, 'h': 35, 'conn_l': False, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0, 0.8), 'dots': [(0.5, -0.5, 9)]},
    'ر': {'segments': [[(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.3)]], 'w': 30, 'h': 50, 'conn_l': False, 'conn_r': True, 'entry': (1, 0.2), 'exit': (0.3, 1.3)},
    'ز': {'segments': [[(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.3)]], 'w': 30, 'h': 50, 'conn_l': False, 'conn_r': True, 'entry': (1, 0.2), 'exit': (0.3, 1.3), 'dots': [(0.6, -0.5, 9)]},
    'س': {'segments': [[(1, 0.5), (0.85, 0.1), (0.7, 0.5), (0.55, 0.1), (0.4, 0.5), (0.25, 0.1), (0.1, 0.5), (0, 0.5)]], 'w': 85, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.5), 'exit': (0, 0.5)},
    'ش': {'segments': [[(1, 0.5), (0.85, 0.1), (0.7, 0.5), (0.55, 0.1), (0.4, 0.5), (0.25, 0.1), (0.1, 0.5), (0, 0.5)]], 'w': 85, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.5), 'exit': (0, 0.5), 'dots': [(0.5, -0.7, 6), (0.35, -0.35, 6), (0.65, -0.35, 6)]},
    'ص': {'segments': [[(1, 0.4), (0.75, 0.25), (0.45, 0.2), (0.2, 0.35), (0.1, 0.65), (0, 1.2)]], 'w': 75, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (0, 1.2)},
    'ض': {'segments': [[(1, 0.4), (0.75, 0.25), (0.45, 0.2), (0.2, 0.35), (0.1, 0.65), (0, 1.2)]], 'w': 75, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (0, 1.2), 'dots': [(0.5, -0.35, 9)]},
    'ط': {'segments': [[(1, 0.55), (0.7, 0.35), (0.5, 0.3), (0.3, 0.35), (0, 0.55)], [(0.5, 0.3), (0.5, -0.5)]], 'w': 50, 'h': 40, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.55), 'exit': (0, 0.55)},
    'ظ': {'segments': [[(1, 0.55), (0.7, 0.35), (0.5, 0.3), (0.3, 0.35), (0, 0.55)], [(0.5, 0.3), (0.5, -0.5)]], 'w': 50, 'h': 40, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.55), 'exit': (0, 0.55), 'dots': [(0.7, -0.7, 9)]},
    'ع': {'segments': [[(1, 0.3), (0.65, 0.5), (0.45, 0.9), (0.3, 1.1), (0.15, 0.9), (0, 0.5)]], 'w': 45, 'h': 50, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0, 0.5)},
    'غ': {'segments': [[(1, 0.3), (0.65, 0.5), (0.45, 0.9), (0.3, 1.1), (0.15, 0.9), (0, 0.5)]], 'w': 45, 'h': 50, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.3), 'exit': (0, 0.5), 'dots': [(0.5, -0.35, 9)]},
    'ف': {'segments': [[(1, 0.45), (0.7, 0.2), (0.45, 0.15), (0.2, 0.3), (0, 0.45), (-0.05, 1.0)]], 'w': 55, 'h': 40, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.45), 'exit': (-0.05, 1.0), 'dots': [(0.5, -0.35, 9)]},
    'ق': {'segments': [[(1, 0.45), (0.7, 0.15), (0.45, 0.1), (0.2, 0.25), (0, 0.45), (-0.05, 1.2)]], 'w': 55, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.45), 'exit': (-0.05, 1.2), 'dots': [(0.4, -0.4, 7), (0.6, -0.4, 7)]},
    'ك': {'segments': [[(1, 0.65), (0.65, 0.45), (0.45, 0.2), (0.3, 0.05), (0.15, 0.25)]], 'w': 45, 'h': 45, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.65), 'exit': (0.15, 0.25)},
    'ل': {'segments': [[(0.5, 0), (0.5, 0.65), (0.2, 0.8), (0, 0.85)]], 'w': 30, 'h': 85, 'conn_l': True, 'conn_r': True, 'entry': (0.5, 0.35), 'exit': (0, 0.85)},
    'م': {'segments': [[(1, 0.45), (0.75, 0.25), (0.45, 0.2), (0.15, 0.25), (0, 0.45), (0.15, 0.65), (0.45, 0.7), (0.75, 0.65), (1, 0.45)], [(0.45, 0.7), (0.45, 1.3)]], 'w': 40, 'h': 35, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.45), 'exit': (0, 0.45)},
    'ن': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 55, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (0, 0.4), 'dots': [(0.5, 0.05, 10)]},
    'ه': {'segments': [[(1, 0.45), (0.75, 0.25), (0.45, 0.2), (0.15, 0.25), (0, 0.45), (0.15, 0.65), (0.45, 0.7), (0.75, 0.65), (1, 0.45)]], 'w': 35, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.45), 'exit': (0, 0.45)},
    'و': {'segments': [[(1, 0.25), (0.65, 0.45), (0.5, 0.65), (0.4, 0.8), (0.25, 0.65), (0.35, 0.45), (0.1, 1.1)]], 'w': 35, 'h': 50, 'conn_l': False, 'conn_r': True, 'entry': (1, 0.25), 'exit': (0.1, 1.1)},
    'ي': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4), (-0.05, 1.0)]], 'w': 55, 'h': 40, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.4), 'exit': (-0.05, 1.0), 'dots': [(0.4, 1.4, 7), (0.6, 1.4, 7)]},
    'ى': {'segments': [[(1, 0.45), (0.65, 0.8), (0.35, 0.8), (0, 0.45)]], 'w': 50, 'h': 30, 'conn_l': True, 'conn_r': True, 'entry': (1, 0.45), 'exit': (0, 0.45)},
    'ة': {'segments': [[(1, 0.45), (0.75, 0.25), (0.45, 0.2), (0.15, 0.25), (0, 0.45), (0.15, 0.65), (0.45, 0.7), (0.75, 0.65), (1, 0.45)]], 'w': 30, 'h': 25, 'conn_l': False, 'conn_r': True, 'entry': (1, 0.45), 'exit': (1, 0.45), 'dots': [(0.4, -0.25, 5), (0.6, -0.25, 5)]},
    'أ': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False, 'entry': (0.5, 0.5), 'exit': (0.5, 0.5), 'dots': [(0.5, -0.25, 7)]},
    'إ': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False, 'entry': (0.5, 0.5), 'exit': (0.5, 0.5), 'dots': [(0.5, 1.2, 7)]},
    'آ': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False, 'entry': (0.5, 0.5), 'exit': (0.5, 0.5)},
}


# ==================== دوال الرسم ====================

def smooth(pts: List[Tuple], n: int = 10) -> List[Tuple]:
    if len(pts) < 3:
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


def stroke(draw: ImageDraw.Draw, pts: List[Tuple], base_w: float = 13) -> None:
    if len(pts) < 2:
        return
    
    sm = smooth(pts) if len(pts) >= 3 else pts
    pen_angle = math.radians(55)
    
    for i in range(len(sm) - 1):
        p1, p2 = sm[i], sm[i+1]
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        dir_angle = math.atan2(dy, dx)
        
        af = abs(math.sin(dir_angle - pen_angle))
        prog = i / max(1, len(sm) - 1)
        
        if prog < 0.08:
            pres = 0.75 + prog * 3
        elif prog > 0.88:
            pres = 1.0 - (prog - 0.88) * 2.5
        else:
            pres = 1.0
        
        w = int(base_w * (0.45 + 0.55 * af) * pres)
        w = max(3, w)
        
        draw.line([p1, p2], fill=INK, width=w)
        
        if w > 4:
            r = w // 2
            draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=INK)


def dot(draw: ImageDraw.Draw, x: float, y: float, s: float) -> None:
    r = s / 2
    draw.ellipse([x-r, y-r, x+r, y+r], fill=INK)


def effects(img: Image.Image) -> Image.Image:
    blurred = img.filter(ImageFilter.GaussianBlur(0.4))
    return ImageEnhance.Contrast(blurred).enhance(1.08)


# ==================== الكلمات الخاصة ====================

def draw_allah(draw, cx, cy, s=1.0):
    stroke(draw, [(cx, cy-60*s), (cx, cy+20*s)], 16*s)
    stroke(draw, [(cx-35*s, cy-55*s), (cx-35*s, cy+15*s)], 14*s)
    stroke(draw, [(cx-65*s, cy-55*s), (cx-65*s, cy+15*s)], 14*s)
    stroke(draw, [(cx-5*s, cy+15*s), (cx-95*s, cy+15*s)], 10*s)
    haa = [(cx-115*s+25*s*np.cos(t), cy+5*s+20*s*np.sin(t)) for t in np.linspace(0, 2*np.pi, 25)]
    stroke(draw, haa, 12*s)


def draw_muhammad(draw, cx, cy, s=1.0):
    path = [
        (cx+5*s, cy-5*s), (cx-10*s, cy-15*s), (cx-25*s, cy-5*s),
        (cx-20*s, cy+10*s), (cx-5*s, cy+5*s), (cx-30*s, cy+5*s),
        (cx-45*s, cy-5*s), (cx-60*s, cy+15*s), (cx-80*s, cy+20*s),
        (cx-95*s, cy+5*s), (cx-85*s, cy-15*s), (cx-65*s, cy-10*s),
        (cx-100*s, cy+5*s), (cx-115*s, cy-5*s), (cx-130*s, cy-15*s),
        (cx-145*s, cy-5*s), (cx-140*s, cy+10*s), (cx-125*s, cy+5*s),
        (cx-155*s, cy+5*s), (cx-170*s, cy-10*s), (cx-190*s, cy+5*s),
        (cx-205*s, cy+25*s),
    ]
    stroke(draw, path, 13*s)
    stroke(draw, [(cx-15*s, cy+10*s), (cx-15*s, cy+35*s)], 9*s)
    stroke(draw, [(cx-135*s, cy+10*s), (cx-135*s, cy+35*s)], 9*s)


def draw_bism(draw, cx, cy, s=1.0):
    stroke(draw, [(cx, cy), (cx-25*s, cy+15*s), (cx-50*s, cy+18*s), (cx-70*s, cy+10*s)], 12*s)
    dot(draw, cx-35*s, cy+40*s, 12*s)
    stroke(draw, [(cx-75*s, cy+5*s), (cx-85*s, cy-20*s), (cx-95*s, cy+5*s),
                  (cx-105*s, cy-20*s), (cx-115*s, cy+5*s), (cx-125*s, cy-20*s), (cx-140*s, cy+5*s)], 11*s)
    meem = [(cx-165*s+18*s*np.cos(t), cy+18*s*np.sin(t)) for t in np.linspace(0, 2*np.pi, 20)]
    stroke(draw, meem, 10*s)
    stroke(draw, [(cx-165*s, cy+18*s), (cx-165*s, cy+45*s)], 9*s)


def draw_rasool(draw, cx, cy, s=1.0):
    stroke(draw, [(cx, cy-10*s), (cx-15*s, cy+5*s), (cx-25*s, cy+25*s), (cx-30*s, cy+50*s)], 12*s)
    stroke(draw, [(cx-50*s, cy), (cx-60*s, cy-25*s), (cx-70*s, cy),
                  (cx-80*s, cy-25*s), (cx-90*s, cy), (cx-100*s, cy-25*s), (cx-115*s, cy)], 11*s)
    stroke(draw, [(cx-130*s, cy-10*s), (cx-140*s, cy+5*s), (cx-150*s, cy+15*s),
                  (cx-145*s, cy+25*s), (cx-135*s, cy+15*s), (cx-140*s, cy+5*s)], 10*s)
    stroke(draw, [(cx-145*s, cy+25*s), (cx-160*s, cy+50*s)], 9*s)
    stroke(draw, [(cx-180*s, cy-50*s), (cx-180*s, cy+10*s), (cx-200*s, cy+15*s)], 13*s)


SPECIAL = {'الله': draw_allah, 'محمد': draw_muhammad, 'بسم': draw_bism, 'رسول': draw_rasool}


# ==================== النظام الموحد ====================

class UnifiedArabicSystem:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/unified_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.base_h = 45
    
    def build_word_path(self, word: str, cx: float, cy: float, scale: float = 1.0) -> Tuple[List[Tuple], List[Tuple]]:
        """بناء مسار الكلمة كاملة"""
        letters = [c for c in word if c in LETTER_DATA]
        if not letters:
            return [], []
        
        all_pts = []
        all_dots = []
        
        for i, letter in enumerate(letters):
            data = LETTER_DATA[letter]
            w = data['w'] * scale
            h = data['h'] * scale
            
            # رسم كل مقطع من الحرف
            for seg in data['segments']:
                seg_pts = []
                for px, py in seg:
                    x = cx - px * w
                    y = cy + (py - 0.5) * h
                    seg_pts.append((x, y))
                all_pts.extend(seg_pts)
            
            # النقاط
            if 'dots' in data:
                for dx, dy, ds in data['dots']:
                    dot_x = cx - dx * w
                    dot_y = cy + (dy - 0.5) * h
                    all_dots.append((dot_x, dot_y, ds * scale))
            
            # تحديث الموقع
            if data['conn_l'] and letter not in NON_CONNECTING:
                cx -= w + 3 * scale
            else:
                cx -= w + 12 * scale
        
        return all_pts, all_dots
    
    def render_word(self, word: str) -> Image.Image:
        """رسم كلمة"""
        # الكلمات الخاصة
        if word in SPECIAL:
            if word == 'الله':
                img = Image.new('RGB', (300, 180), BG)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 200, 90, 1.0)
            elif word == 'محمد':
                img = Image.new('RGB', (320, 160), BG)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 260, 70, 1.0)
            elif word == 'بسم':
                img = Image.new('RGB', (280, 150), BG)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 220, 60, 1.0)
            elif word == 'رسول':
                img = Image.new('RGB', (320, 160), BG)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 270, 80, 1.0)
            return effects(img)
        
        # كلمة عادية
        letters = [c for c in word if c in LETTER_DATA]
        if not letters:
            return Image.new('RGB', (200, 150), BG)
        
        total_w = sum(LETTER_DATA[l]['w'] for l in letters) + len(letters) * 10
        canvas = (max(220, int(total_w) + 60), 150)
        
        img = Image.new('RGB', canvas, BG)
        draw = ImageDraw.Draw(img)
        
        pts, dots = self.build_word_path(word, canvas[0] - 35, canvas[1] // 2, 1.0)
        
        if pts:
            stroke(draw, pts, 12)
        
        for dx, dy, ds in dots:
            dot(draw, dx, dy, ds)
        
        return effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        total_w = 0
        for word in words:
            if word in SPECIAL:
                total_w += 200
            else:
                letters = [c for c in word if c in LETTER_DATA]
                total_w += sum(LETTER_DATA[l]['w'] for l in letters) + len(letters) * 8
            total_w += 45
        
        canvas = (max(750, total_w + 80), 190)
        img = Image.new('RGB', canvas, BG)
        draw = ImageDraw.Draw(img)
        
        cx = canvas[0] - 55
        cy = canvas[1] // 2
        scale = 0.82
        
        for word in words:
            if word in SPECIAL:
                SPECIAL[word](draw, cx, cy, scale)
                cx -= 180 if word == 'الله' else 200
            else:
                pts, dots = self.build_word_path(word, cx, cy, scale)
                if pts:
                    stroke(draw, pts, 11)
                for dx, dy, ds in dots:
                    dot(draw, dx, dy, ds)
                
                letters = [c for c in word if c in LETTER_DATA]
                word_w = sum(LETTER_DATA[l]['w'] for l in letters) * scale + len(letters) * 8 * scale
                cx -= word_w + 35
        
        return effects(img)
    
    def create_grid(self) -> Image.Image:
        """شبكة الحروف"""
        letters = list(LETTER_DATA.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        
        cell_w, cell_h = 85, 100
        img = Image.new('RGB', (cols * cell_w, rows * cell_h), BG)
        draw = ImageDraw.Draw(img)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell_w + cell_w // 2 + 12
            cy = row * cell_h + cell_h // 2
            
            data = LETTER_DATA[letter]
            w = data['w'] * 0.65
            h = data['h'] * 0.65
            
            for seg in data['segments']:
                pts = [(cx - px * w, cy + (py - 0.5) * h) for px, py in seg]
                stroke(draw, pts, 9)
            
            if 'dots' in data:
                for dx, dy, ds in data['dots']:
                    dot(draw, cx - dx * w, cy + (dy - 0.5) * h, ds * 0.65)
        
        return effects(img)
    
    def showcase(self) -> None:
        """عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي الموحد")
        print("="*60)
        
        # شبكة الحروف
        self.create_grid().save(self.output_dir / "letters_grid.png")
        print("✅ شبكة الحروف")
        
        # الكلمات الخاصة
        for word in SPECIAL.keys():
            self.render_word(word).save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # كلمات عادية
        for word in ['سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم', 'شمس', 'قمر']:
            self.render_word(word).save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # جمل
        sentences = ['بسم الله', 'السلام عليكم', 'محمد رسول الله', 'الحمد لله', 'لا اله الا الله']
        for i, s in enumerate(sentences):
            self.render_sentence(s).save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {s}")
        
        print(f"\n✅ تم في: {self.output_dir}")


if __name__ == "__main__":
    UnifiedArabicSystem().showcase()

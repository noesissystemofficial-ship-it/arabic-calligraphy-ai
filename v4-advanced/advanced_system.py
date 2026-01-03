#!/usr/bin/env python3
"""
نظام الخط العربي المتقدم - الجمل والتنسيقات والصور
=================================================
- كتابة جمل طويلة بتنسيق احترافي
- تنويعات في الأحجام والألوان والخلفيات
- بداية توليد الصور والرسومات
- ميزات مبتكرة للتفوق على Nano Banana Pro
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import math
from pathlib import Path
from typing import List, Tuple, Optional
import colorsys

# ==================== الإعدادات ====================
BG_COLORS = {
    'cream': (250, 246, 238),
    'white': (255, 255, 255),
    'parchment': (245, 235, 220),
    'dark': (30, 25, 20),
    'blue': (230, 240, 250),
    'gold': (255, 248, 220),
}

INK_COLORS = {
    'black': (15, 10, 5),
    'brown': (80, 50, 20),
    'blue': (20, 40, 100),
    'gold': (180, 140, 50),
    'white': (250, 248, 245),
    'red': (150, 30, 30),
}

# الحروف التي لا تتصل من اليسار
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== بيانات الحروف ====================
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


def stroke(draw: ImageDraw.Draw, pts: List[Tuple], base_w: float = 13, ink=None) -> None:
    if len(pts) < 2:
        return
    
    if ink is None:
        ink = INK_COLORS['black']
    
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
        
        draw.line([p1, p2], fill=ink, width=w)
        
        if w > 4:
            r = w // 2
            draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=ink)


def dot(draw: ImageDraw.Draw, x: float, y: float, s: float, ink=None) -> None:
    if ink is None:
        ink = INK_COLORS['black']
    r = s / 2
    draw.ellipse([x-r, y-r, x+r, y+r], fill=ink)


def effects(img: Image.Image, intensity: float = 1.0) -> Image.Image:
    blurred = img.filter(ImageFilter.GaussianBlur(0.4 * intensity))
    return ImageEnhance.Contrast(blurred).enhance(1.0 + 0.08 * intensity)


# ==================== الكلمات الخاصة ====================

def draw_allah(draw, cx, cy, s=1.0, ink=None):
    if ink is None:
        ink = INK_COLORS['black']
    stroke(draw, [(cx, cy-60*s), (cx, cy+20*s)], 16*s, ink)
    stroke(draw, [(cx-35*s, cy-55*s), (cx-35*s, cy+15*s)], 14*s, ink)
    stroke(draw, [(cx-65*s, cy-55*s), (cx-65*s, cy+15*s)], 14*s, ink)
    stroke(draw, [(cx-5*s, cy+15*s), (cx-95*s, cy+15*s)], 10*s, ink)
    haa = [(cx-115*s+25*s*np.cos(t), cy+5*s+20*s*np.sin(t)) for t in np.linspace(0, 2*np.pi, 25)]
    stroke(draw, haa, 12*s, ink)


def draw_muhammad(draw, cx, cy, s=1.0, ink=None):
    if ink is None:
        ink = INK_COLORS['black']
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
    stroke(draw, path, 13*s, ink)
    stroke(draw, [(cx-15*s, cy+10*s), (cx-15*s, cy+35*s)], 9*s, ink)
    stroke(draw, [(cx-135*s, cy+10*s), (cx-135*s, cy+35*s)], 9*s, ink)


def draw_bism(draw, cx, cy, s=1.0, ink=None):
    if ink is None:
        ink = INK_COLORS['black']
    stroke(draw, [(cx, cy), (cx-25*s, cy+15*s), (cx-50*s, cy+18*s), (cx-70*s, cy+10*s)], 12*s, ink)
    dot(draw, cx-35*s, cy+40*s, 12*s, ink)
    stroke(draw, [(cx-75*s, cy+5*s), (cx-85*s, cy-20*s), (cx-95*s, cy+5*s),
                  (cx-105*s, cy-20*s), (cx-115*s, cy+5*s), (cx-125*s, cy-20*s), (cx-140*s, cy+5*s)], 11*s, ink)
    meem = [(cx-165*s+18*s*np.cos(t), cy+18*s*np.sin(t)) for t in np.linspace(0, 2*np.pi, 20)]
    stroke(draw, meem, 10*s, ink)
    stroke(draw, [(cx-165*s, cy+18*s), (cx-165*s, cy+45*s)], 9*s, ink)


def draw_rasool(draw, cx, cy, s=1.0, ink=None):
    if ink is None:
        ink = INK_COLORS['black']
    stroke(draw, [(cx, cy-10*s), (cx-15*s, cy+5*s), (cx-25*s, cy+25*s), (cx-30*s, cy+50*s)], 12*s, ink)
    stroke(draw, [(cx-50*s, cy), (cx-60*s, cy-25*s), (cx-70*s, cy),
                  (cx-80*s, cy-25*s), (cx-90*s, cy), (cx-100*s, cy-25*s), (cx-115*s, cy)], 11*s, ink)
    stroke(draw, [(cx-130*s, cy-10*s), (cx-140*s, cy+5*s), (cx-150*s, cy+15*s),
                  (cx-145*s, cy+25*s), (cx-135*s, cy+15*s), (cx-140*s, cy+5*s)], 10*s, ink)
    stroke(draw, [(cx-145*s, cy+25*s), (cx-160*s, cy+50*s)], 9*s, ink)
    stroke(draw, [(cx-180*s, cy-50*s), (cx-180*s, cy+10*s), (cx-200*s, cy+15*s)], 13*s, ink)


SPECIAL = {'الله': draw_allah, 'محمد': draw_muhammad, 'بسم': draw_bism, 'رسول': draw_rasool}


# ==================== النظام المتقدم ====================

class AdvancedArabicSystem:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/advanced_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def build_word_path(self, word: str, cx: float, cy: float, scale: float = 1.0) -> Tuple[List[Tuple], List[Tuple]]:
        """بناء مسار الكلمة"""
        letters = [c for c in word if c in LETTER_DATA]
        if not letters:
            return [], []
        
        all_pts = []
        all_dots = []
        
        for letter in letters:
            data = LETTER_DATA[letter]
            w = data['w'] * scale
            h = data['h'] * scale
            
            for seg in data['segments']:
                seg_pts = [(cx - px * w, cy + (py - 0.5) * h) for px, py in seg]
                all_pts.extend(seg_pts)
            
            if 'dots' in data:
                for dx, dy, ds in data['dots']:
                    all_dots.append((cx - dx * w, cy + (dy - 0.5) * h, ds * scale))
            
            if data['conn_l'] and letter not in NON_CONNECTING:
                cx -= w + 3 * scale
            else:
                cx -= w + 12 * scale
        
        return all_pts, all_dots
    
    def render_word(self, word: str, bg_name: str = 'cream', ink_name: str = 'black') -> Image.Image:
        """رسم كلمة بألوان مخصصة"""
        bg = BG_COLORS.get(bg_name, BG_COLORS['cream'])
        ink = INK_COLORS.get(ink_name, INK_COLORS['black'])
        
        if word in SPECIAL:
            if word == 'الله':
                img = Image.new('RGB', (300, 180), bg)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 200, 90, 1.0, ink)
            elif word == 'محمد':
                img = Image.new('RGB', (320, 160), bg)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 260, 70, 1.0, ink)
            elif word == 'بسم':
                img = Image.new('RGB', (280, 150), bg)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 220, 60, 1.0, ink)
            elif word == 'رسول':
                img = Image.new('RGB', (320, 160), bg)
                draw = ImageDraw.Draw(img)
                SPECIAL[word](draw, 270, 80, 1.0, ink)
            return effects(img)
        
        letters = [c for c in word if c in LETTER_DATA]
        if not letters:
            return Image.new('RGB', (200, 150), bg)
        
        total_w = sum(LETTER_DATA[l]['w'] for l in letters) + len(letters) * 10
        canvas = (max(220, int(total_w) + 60), 150)
        
        img = Image.new('RGB', canvas, bg)
        draw = ImageDraw.Draw(img)
        
        pts, dots = self.build_word_path(word, canvas[0] - 35, canvas[1] // 2, 1.0)
        
        if pts:
            stroke(draw, pts, 12, ink)
        
        for dx, dy, ds in dots:
            dot(draw, dx, dy, ds, ink)
        
        return effects(img)
    
    def render_sentence(self, sentence: str, bg_name: str = 'cream', ink_name: str = 'black') -> Image.Image:
        """رسم جملة"""
        bg = BG_COLORS.get(bg_name, BG_COLORS['cream'])
        ink = INK_COLORS.get(ink_name, INK_COLORS['black'])
        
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
        img = Image.new('RGB', canvas, bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas[0] - 55
        cy = canvas[1] // 2
        scale = 0.82
        
        for word in words:
            if word in SPECIAL:
                SPECIAL[word](draw, cx, cy, scale, ink)
                cx -= 180 if word == 'الله' else 200
            else:
                pts, dots = self.build_word_path(word, cx, cy, scale)
                if pts:
                    stroke(draw, pts, 11, ink)
                for dx, dy, ds in dots:
                    dot(draw, dx, dy, ds, ink)
                
                letters = [c for c in word if c in LETTER_DATA]
                word_w = sum(LETTER_DATA[l]['w'] for l in letters) * scale + len(letters) * 8 * scale
                cx -= word_w + 35
        
        return effects(img)
    
    def create_decorative_frame(self, text: str, style: str = 'classic') -> Image.Image:
        """إنشاء إطار زخرفي مع النص"""
        if style == 'classic':
            bg, ink = BG_COLORS['parchment'], INK_COLORS['brown']
        elif style == 'modern':
            bg, ink = BG_COLORS['white'], INK_COLORS['black']
        elif style == 'gold':
            bg, ink = BG_COLORS['dark'], INK_COLORS['gold']
        elif style == 'blue':
            bg, ink = BG_COLORS['blue'], INK_COLORS['blue']
        else:
            bg, ink = BG_COLORS['cream'], INK_COLORS['black']
        
        canvas = (800, 400)
        img = Image.new('RGB', canvas, bg)
        draw = ImageDraw.Draw(img)
        
        # إطار زخرفي
        margin = 30
        for i in range(3):
            offset = margin + i * 8
            draw.rectangle([offset, offset, canvas[0]-offset, canvas[1]-offset], outline=ink, width=2-i)
        
        # زخارف الزوايا
        corner_size = 40
        for cx, cy in [(margin+20, margin+20), (canvas[0]-margin-20, margin+20),
                       (margin+20, canvas[1]-margin-20), (canvas[0]-margin-20, canvas[1]-margin-20)]:
            # نجمة صغيرة
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                x1 = cx + corner_size * 0.3 * math.cos(rad)
                y1 = cy + corner_size * 0.3 * math.sin(rad)
                x2 = cx + corner_size * 0.6 * math.cos(rad)
                y2 = cy + corner_size * 0.6 * math.sin(rad)
                draw.line([(x1, y1), (x2, y2)], fill=ink, width=2)
        
        # النص في المنتصف
        words = text.split()
        cx = canvas[0] // 2 + 100
        cy = canvas[1] // 2
        scale = 1.2
        
        for word in words:
            if word in SPECIAL:
                SPECIAL[word](draw, cx, cy, scale, ink)
                cx -= 220
            else:
                pts, dots = self.build_word_path(word, cx, cy, scale)
                if pts:
                    stroke(draw, pts, 14, ink)
                for dx, dy, ds in dots:
                    dot(draw, dx, dy, ds, ink)
                
                letters = [c for c in word if c in LETTER_DATA]
                word_w = sum(LETTER_DATA[l]['w'] for l in letters) * scale + len(letters) * 10 * scale
                cx -= word_w + 50
        
        return effects(img, 0.8)
    
    def create_poster(self, main_text: str, subtitle: str = "") -> Image.Image:
        """إنشاء ملصق فني"""
        canvas = (600, 800)
        
        # خلفية متدرجة
        img = Image.new('RGB', canvas, BG_COLORS['cream'])
        draw = ImageDraw.Draw(img)
        
        # تدرج لوني خفيف
        for y in range(canvas[1]):
            ratio = y / canvas[1]
            r = int(250 - 20 * ratio)
            g = int(246 - 20 * ratio)
            b = int(238 - 15 * ratio)
            draw.line([(0, y), (canvas[0], y)], fill=(r, g, b))
        
        # النص الرئيسي
        words = main_text.split()
        cx = canvas[0] // 2 + 150
        cy = canvas[1] // 3
        scale = 1.5
        ink = INK_COLORS['black']
        
        for word in words:
            if word in SPECIAL:
                SPECIAL[word](draw, cx, cy, scale, ink)
                cx -= 280
            else:
                pts, dots = self.build_word_path(word, cx, cy, scale)
                if pts:
                    stroke(draw, pts, 18, ink)
                for dx, dy, ds in dots:
                    dot(draw, dx, dy, ds, ink)
                
                letters = [c for c in word if c in LETTER_DATA]
                word_w = sum(LETTER_DATA[l]['w'] for l in letters) * scale + len(letters) * 12 * scale
                cx -= word_w + 60
        
        # خط زخرفي
        draw.line([(100, canvas[1]//2), (canvas[0]-100, canvas[1]//2)], fill=INK_COLORS['brown'], width=3)
        
        # العنوان الفرعي
        if subtitle:
            cx = canvas[0] // 2 + 100
            cy = canvas[1] * 2 // 3
            scale = 0.9
            
            for word in subtitle.split():
                if word in SPECIAL:
                    SPECIAL[word](draw, cx, cy, scale, ink)
                    cx -= 180
                else:
                    pts, dots = self.build_word_path(word, cx, cy, scale)
                    if pts:
                        stroke(draw, pts, 11, ink)
                    for dx, dy, ds in dots:
                        dot(draw, dx, dy, ds, ink)
                    
                    letters = [c for c in word if c in LETTER_DATA]
                    word_w = sum(LETTER_DATA[l]['w'] for l in letters) * scale + len(letters) * 8 * scale
                    cx -= word_w + 40
        
        return effects(img, 0.6)
    
    def showcase(self) -> None:
        """عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي المتقدم")
        print("="*60)
        
        # تنويعات الألوان
        color_combos = [
            ('cream', 'black', 'كلاسيكي'),
            ('parchment', 'brown', 'عتيق'),
            ('dark', 'gold', 'ذهبي'),
            ('white', 'blue', 'أزرق'),
        ]
        
        for bg, ink, name in color_combos:
            img = self.render_word('الله', bg, ink)
            img.save(self.output_dir / f"allah_{name}.png")
            print(f"✅ الله - {name}")
        
        # جمل متنوعة
        sentences = [
            ('بسم الله الرحمن الرحيم', 'cream', 'black'),
            ('محمد رسول الله', 'parchment', 'brown'),
            ('لا اله الا الله', 'white', 'black'),
            ('الحمد لله رب العالمين', 'cream', 'black'),
        ]
        
        for i, (text, bg, ink) in enumerate(sentences):
            img = self.render_sentence(text, bg, ink)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {text[:20]}...")
        
        # إطارات زخرفية
        frames = [
            ('بسم الله', 'classic'),
            ('الله', 'gold'),
            ('محمد', 'modern'),
        ]
        
        for text, style in frames:
            img = self.create_decorative_frame(text, style)
            img.save(self.output_dir / f"frame_{style}.png")
            print(f"✅ إطار {style}: {text}")
        
        # ملصقات
        posters = [
            ('الله', 'لا اله الا الله'),
            ('بسم الله', 'الرحمن الرحيم'),
        ]
        
        for i, (main, sub) in enumerate(posters):
            img = self.create_poster(main, sub)
            img.save(self.output_dir / f"poster_{i+1}.png")
            print(f"✅ ملصق: {main}")
        
        print(f"\n✅ تم في: {self.output_dir}")


if __name__ == "__main__":
    AdvancedArabicSystem().showcase()

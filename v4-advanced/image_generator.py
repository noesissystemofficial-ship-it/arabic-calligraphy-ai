#!/usr/bin/env python3
"""
نظام توليد الصور والرسومات المتقدم
===================================
- توليد صور فنية مع خط عربي
- رسومات بيانية مع عناوين عربية
- تصاميم إبداعية متنوعة
- ميزات مبتكرة للتفوق على Nano Banana Pro
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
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
    'navy': (20, 30, 60),
    'forest': (30, 50, 35),
    'burgundy': (60, 20, 30),
}

INK_COLORS = {
    'black': (15, 10, 5),
    'brown': (80, 50, 20),
    'blue': (20, 40, 100),
    'gold': (180, 140, 50),
    'white': (250, 248, 245),
    'red': (150, 30, 30),
    'green': (30, 100, 50),
    'silver': (180, 180, 190),
}

NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== بيانات الحروف ====================
LETTER_DATA = {
    'ا': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False},
    'ب': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 65, 'h': 30, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, 1.5, 10)]},
    'ت': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 65, 'h': 30, 'conn_l': True, 'conn_r': True, 'dots': [(0.4, -0.6, 7), (0.6, -0.6, 7)]},
    'ث': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 65, 'h': 30, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, -0.9, 6), (0.35, -0.5, 6), (0.65, -0.5, 6)]},
    'ج': {'segments': [[(1, 0.3), (0.6, 0.5), (0.4, 0.9), (0.2, 0.6), (0.4, 0.2), (0.7, 0.3), (1, 0.3)]], 'w': 50, 'h': 45, 'conn_l': True, 'conn_r': True, 'dots': [(0.45, 0.6, 8)]},
    'ح': {'segments': [[(1, 0.3), (0.6, 0.5), (0.4, 0.9), (0.2, 0.6), (0.4, 0.2), (0.7, 0.3), (1, 0.3)]], 'w': 55, 'h': 45, 'conn_l': True, 'conn_r': True},
    'خ': {'segments': [[(1, 0.3), (0.6, 0.5), (0.4, 0.9), (0.2, 0.6), (0.4, 0.2), (0.7, 0.3), (1, 0.3)]], 'w': 55, 'h': 45, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, -0.4, 9)]},
    'د': {'segments': [[(1, 0.3), (0.6, 0.2), (0.3, 0.5), (0, 0.8)]], 'w': 40, 'h': 35, 'conn_l': False, 'conn_r': True},
    'ذ': {'segments': [[(1, 0.3), (0.6, 0.2), (0.3, 0.5), (0, 0.8)]], 'w': 40, 'h': 35, 'conn_l': False, 'conn_r': True, 'dots': [(0.5, -0.5, 9)]},
    'ر': {'segments': [[(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.3)]], 'w': 30, 'h': 50, 'conn_l': False, 'conn_r': True},
    'ز': {'segments': [[(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.3)]], 'w': 30, 'h': 50, 'conn_l': False, 'conn_r': True, 'dots': [(0.6, -0.5, 9)]},
    'س': {'segments': [[(1, 0.5), (0.85, 0.1), (0.7, 0.5), (0.55, 0.1), (0.4, 0.5), (0.25, 0.1), (0.1, 0.5), (0, 0.5)]], 'w': 85, 'h': 30, 'conn_l': True, 'conn_r': True},
    'ش': {'segments': [[(1, 0.5), (0.85, 0.1), (0.7, 0.5), (0.55, 0.1), (0.4, 0.5), (0.25, 0.1), (0.1, 0.5), (0, 0.5)]], 'w': 85, 'h': 30, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, -0.7, 6), (0.35, -0.35, 6), (0.65, -0.35, 6)]},
    'ص': {'segments': [[(1, 0.4), (0.75, 0.25), (0.45, 0.2), (0.2, 0.35), (0.1, 0.65), (0, 1.2)]], 'w': 75, 'h': 45, 'conn_l': True, 'conn_r': True},
    'ض': {'segments': [[(1, 0.4), (0.75, 0.25), (0.45, 0.2), (0.2, 0.35), (0.1, 0.65), (0, 1.2)]], 'w': 75, 'h': 45, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, -0.35, 9)]},
    'ط': {'segments': [[(1, 0.55), (0.7, 0.35), (0.5, 0.3), (0.3, 0.35), (0, 0.55)], [(0.5, 0.3), (0.5, -0.5)]], 'w': 50, 'h': 40, 'conn_l': True, 'conn_r': True},
    'ظ': {'segments': [[(1, 0.55), (0.7, 0.35), (0.5, 0.3), (0.3, 0.35), (0, 0.55)], [(0.5, 0.3), (0.5, -0.5)]], 'w': 50, 'h': 40, 'conn_l': True, 'conn_r': True, 'dots': [(0.7, -0.7, 9)]},
    'ع': {'segments': [[(1, 0.3), (0.65, 0.5), (0.45, 0.9), (0.3, 1.1), (0.15, 0.9), (0, 0.5)]], 'w': 45, 'h': 50, 'conn_l': True, 'conn_r': True},
    'غ': {'segments': [[(1, 0.3), (0.65, 0.5), (0.45, 0.9), (0.3, 1.1), (0.15, 0.9), (0, 0.5)]], 'w': 45, 'h': 50, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, -0.35, 9)]},
    'ف': {'segments': [[(1, 0.45), (0.7, 0.2), (0.45, 0.15), (0.2, 0.3), (0, 0.45), (-0.05, 1.0)]], 'w': 55, 'h': 40, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, -0.35, 9)]},
    'ق': {'segments': [[(1, 0.45), (0.7, 0.15), (0.45, 0.1), (0.2, 0.25), (0, 0.45), (-0.05, 1.2)]], 'w': 55, 'h': 45, 'conn_l': True, 'conn_r': True, 'dots': [(0.4, -0.4, 7), (0.6, -0.4, 7)]},
    'ك': {'segments': [[(1, 0.65), (0.65, 0.45), (0.45, 0.2), (0.3, 0.05), (0.15, 0.25)]], 'w': 45, 'h': 45, 'conn_l': True, 'conn_r': True},
    'ل': {'segments': [[(0.5, 0), (0.5, 0.65), (0.2, 0.8), (0, 0.85)]], 'w': 30, 'h': 85, 'conn_l': True, 'conn_r': True},
    'م': {'segments': [[(1, 0.45), (0.75, 0.25), (0.45, 0.2), (0.15, 0.25), (0, 0.45), (0.15, 0.65), (0.45, 0.7), (0.75, 0.65), (1, 0.45)], [(0.45, 0.7), (0.45, 1.3)]], 'w': 40, 'h': 35, 'conn_l': True, 'conn_r': True},
    'ن': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4)]], 'w': 55, 'h': 30, 'conn_l': True, 'conn_r': True, 'dots': [(0.5, 0.05, 10)]},
    'ه': {'segments': [[(1, 0.45), (0.75, 0.25), (0.45, 0.2), (0.15, 0.25), (0, 0.45), (0.15, 0.65), (0.45, 0.7), (0.75, 0.65), (1, 0.45)]], 'w': 35, 'h': 30, 'conn_l': True, 'conn_r': True},
    'و': {'segments': [[(1, 0.25), (0.65, 0.45), (0.5, 0.65), (0.4, 0.8), (0.25, 0.65), (0.35, 0.45), (0.1, 1.1)]], 'w': 35, 'h': 50, 'conn_l': False, 'conn_r': True},
    'ي': {'segments': [[(1, 0.4), (0.7, 0.7), (0.3, 0.7), (0, 0.4), (-0.05, 1.0)]], 'w': 55, 'h': 40, 'conn_l': True, 'conn_r': True, 'dots': [(0.4, 1.4, 7), (0.6, 1.4, 7)]},
    'ى': {'segments': [[(1, 0.45), (0.65, 0.8), (0.35, 0.8), (0, 0.45)]], 'w': 50, 'h': 30, 'conn_l': True, 'conn_r': True},
    'ة': {'segments': [[(1, 0.45), (0.75, 0.25), (0.45, 0.2), (0.15, 0.25), (0, 0.45), (0.15, 0.65), (0.45, 0.7), (0.75, 0.65), (1, 0.45)]], 'w': 30, 'h': 25, 'conn_l': False, 'conn_r': True, 'dots': [(0.4, -0.25, 5), (0.6, -0.25, 5)]},
    'أ': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False, 'dots': [(0.5, -0.25, 7)]},
    'إ': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False, 'dots': [(0.5, 1.2, 7)]},
    'آ': {'segments': [[(0.5, 0), (0.5, 1)]], 'w': 25, 'h': 90, 'conn_l': False, 'conn_r': False},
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


SPECIAL = {'الله': draw_allah, 'محمد': draw_muhammad, 'بسم': draw_bism}


# ==================== نظام توليد الصور ====================

class ImageGenerator:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/generated_images"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def build_word_path(self, word: str, cx: float, cy: float, scale: float = 1.0) -> Tuple[List[Tuple], List[Tuple]]:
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
    
    def draw_text(self, draw, text: str, cx: float, cy: float, scale: float, ink) -> float:
        """رسم نص وإرجاع العرض المستخدم"""
        words = text.split()
        start_cx = cx
        
        for word in words:
            if word in SPECIAL:
                SPECIAL[word](draw, cx, cy, scale, ink)
                cx -= 180 * scale
            else:
                pts, dots = self.build_word_path(word, cx, cy, scale)
                if pts:
                    stroke(draw, pts, 12 * scale, ink)
                for dx, dy, ds in dots:
                    dot(draw, dx, dy, ds, ink)
                letters = [c for c in word if c in LETTER_DATA]
                word_w = sum(LETTER_DATA[l]['w'] for l in letters) * scale + len(letters) * 8 * scale
                cx -= word_w + 35 * scale
        
        return start_cx - cx
    
    def create_gradient_bg(self, size: Tuple[int, int], color1: Tuple, color2: Tuple, direction: str = 'vertical') -> Image.Image:
        """إنشاء خلفية متدرجة"""
        img = Image.new('RGB', size)
        draw = ImageDraw.Draw(img)
        
        if direction == 'vertical':
            for y in range(size[1]):
                ratio = y / size[1]
                r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                draw.line([(0, y), (size[0], y)], fill=(r, g, b))
        else:
            for x in range(size[0]):
                ratio = x / size[0]
                r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                draw.line([(x, 0), (x, size[1])], fill=(r, g, b))
        
        return img
    
    def draw_islamic_pattern(self, draw, cx: float, cy: float, size: float, color: Tuple) -> None:
        """رسم نمط إسلامي هندسي"""
        # نجمة ثمانية
        for i in range(8):
            angle1 = math.radians(i * 45)
            angle2 = math.radians((i + 1) * 45)
            x1 = cx + size * math.cos(angle1)
            y1 = cy + size * math.sin(angle1)
            x2 = cx + size * math.cos(angle2)
            y2 = cy + size * math.sin(angle2)
            draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
            
            # خطوط داخلية
            inner = size * 0.4
            x3 = cx + inner * math.cos(angle1 + math.radians(22.5))
            y3 = cy + inner * math.sin(angle1 + math.radians(22.5))
            draw.line([(cx, cy), (x3, y3)], fill=color, width=1)
    
    def draw_arabesque(self, draw, x: float, y: float, w: float, h: float, color: Tuple) -> None:
        """رسم زخرفة أرابيسك"""
        # منحنيات متشابكة
        pts = []
        for t in np.linspace(0, 2*np.pi, 50):
            px = x + w/2 + w/3 * math.sin(2*t) * math.cos(t)
            py = y + h/2 + h/3 * math.sin(3*t)
            pts.append((px, py))
        
        for i in range(len(pts) - 1):
            draw.line([pts[i], pts[i+1]], fill=color, width=2)
    
    def create_social_media_post(self, text: str, style: str = 'elegant') -> Image.Image:
        """إنشاء منشور لوسائل التواصل الاجتماعي"""
        size = (1080, 1080)  # مربع لإنستغرام
        
        if style == 'elegant':
            img = self.create_gradient_bg(size, (40, 35, 50), (20, 15, 30))
            ink = INK_COLORS['gold']
            frame_color = (180, 140, 50, 100)
        elif style == 'modern':
            img = self.create_gradient_bg(size, (250, 250, 255), (230, 235, 250))
            ink = INK_COLORS['black']
            frame_color = (100, 100, 120, 100)
        elif style == 'nature':
            img = self.create_gradient_bg(size, (200, 220, 200), (150, 180, 150))
            ink = INK_COLORS['brown']
            frame_color = (80, 100, 80, 100)
        else:
            img = Image.new('RGB', size, BG_COLORS['cream'])
            ink = INK_COLORS['black']
            frame_color = (100, 80, 60, 100)
        
        draw = ImageDraw.Draw(img)
        
        # إطار زخرفي
        margin = 60
        for i in range(3):
            offset = margin + i * 15
            draw.rectangle([offset, offset, size[0]-offset, size[1]-offset], 
                          outline=frame_color[:3], width=3-i)
        
        # زخارف في الزوايا
        corner_size = 80
        corners = [(margin+40, margin+40), (size[0]-margin-40, margin+40),
                   (margin+40, size[1]-margin-40), (size[0]-margin-40, size[1]-margin-40)]
        for cx, cy in corners:
            self.draw_islamic_pattern(draw, cx, cy, corner_size * 0.4, frame_color[:3])
        
        # النص الرئيسي
        cx = size[0] // 2 + 200
        cy = size[1] // 2
        self.draw_text(draw, text, cx, cy, 1.5, ink)
        
        return effects(img, 0.5)
    
    def create_quote_image(self, quote: str, author: str = "") -> Image.Image:
        """إنشاء صورة اقتباس"""
        size = (1200, 800)
        
        # خلفية مع نسيج
        img = self.create_gradient_bg(size, (245, 240, 230), (235, 225, 210))
        draw = ImageDraw.Draw(img)
        
        # إضافة نسيج خفيف
        for _ in range(5000):
            x = np.random.randint(0, size[0])
            y = np.random.randint(0, size[1])
            c = np.random.randint(220, 245)
            draw.point((x, y), fill=(c, c-5, c-10))
        
        # علامات الاقتباس
        quote_mark_color = (200, 180, 150)
        # علامة اقتباس كبيرة
        draw.ellipse([80, 100, 120, 140], fill=quote_mark_color)
        draw.ellipse([130, 100, 170, 140], fill=quote_mark_color)
        
        # النص
        cx = size[0] - 100
        cy = size[1] // 2 - 50
        self.draw_text(draw, quote, cx, cy, 1.2, INK_COLORS['black'])
        
        # المؤلف
        if author:
            cx = size[0] - 200
            cy = size[1] - 150
            self.draw_text(draw, author, cx, cy, 0.8, INK_COLORS['brown'])
        
        # خط فاصل
        draw.line([(200, size[1]-180), (size[0]-200, size[1]-180)], 
                  fill=quote_mark_color, width=2)
        
        return effects(img, 0.4)
    
    def create_pie_chart(self, data: dict, title: str) -> Image.Image:
        """إنشاء رسم بياني دائري مع عنوان عربي"""
        size = (800, 700)
        img = Image.new('RGB', size, BG_COLORS['white'])
        draw = ImageDraw.Draw(img)
        
        # العنوان
        cx = size[0] // 2 + 100
        cy = 60
        self.draw_text(draw, title, cx, cy, 0.8, INK_COLORS['black'])
        
        # الرسم البياني
        center = (size[0] // 2, size[1] // 2 + 50)
        radius = 180
        
        colors = [
            (66, 133, 244),   # أزرق
            (234, 67, 53),    # أحمر
            (251, 188, 5),    # أصفر
            (52, 168, 83),    # أخضر
            (153, 102, 204),  # بنفسجي
        ]
        
        total = sum(data.values())
        start_angle = 0
        
        for i, (label, value) in enumerate(data.items()):
            angle = 360 * value / total
            end_angle = start_angle + angle
            
            # رسم القطاع
            draw.pieslice([center[0]-radius, center[1]-radius, 
                          center[0]+radius, center[1]+radius],
                         start=start_angle, end=end_angle,
                         fill=colors[i % len(colors)])
            
            # التسمية
            mid_angle = math.radians((start_angle + end_angle) / 2)
            label_r = radius + 50
            lx = center[0] + label_r * math.cos(mid_angle)
            ly = center[1] + label_r * math.sin(mid_angle)
            
            # مربع اللون
            draw.rectangle([lx-10, ly-10, lx+10, ly+10], fill=colors[i % len(colors)])
            
            start_angle = end_angle
        
        return img
    
    def create_bar_chart(self, data: dict, title: str) -> Image.Image:
        """إنشاء رسم بياني شريطي مع عنوان عربي"""
        size = (900, 600)
        img = Image.new('RGB', size, BG_COLORS['white'])
        draw = ImageDraw.Draw(img)
        
        # العنوان
        cx = size[0] // 2 + 100
        cy = 50
        self.draw_text(draw, title, cx, cy, 0.7, INK_COLORS['black'])
        
        # إعدادات الرسم
        margin = 100
        chart_w = size[0] - 2 * margin
        chart_h = size[1] - 200
        
        # المحاور
        draw.line([(margin, size[1]-margin), (size[0]-margin, size[1]-margin)], 
                  fill=INK_COLORS['black'], width=2)
        draw.line([(margin, margin+50), (margin, size[1]-margin)], 
                  fill=INK_COLORS['black'], width=2)
        
        # الأشرطة
        n = len(data)
        bar_w = chart_w / (n * 2)
        max_val = max(data.values())
        
        colors = [(66, 133, 244), (234, 67, 53), (251, 188, 5), (52, 168, 83), (153, 102, 204)]
        
        for i, (label, value) in enumerate(data.items()):
            x = margin + (2*i + 0.5) * bar_w
            h = (value / max_val) * chart_h * 0.8
            y = size[1] - margin - h
            
            draw.rectangle([x, y, x + bar_w, size[1]-margin], 
                          fill=colors[i % len(colors)])
        
        return img
    
    def create_infographic(self, title: str, items: List[Tuple[str, str]]) -> Image.Image:
        """إنشاء إنفوجرافيك مع عناوين عربية"""
        size = (800, 1200)
        img = self.create_gradient_bg(size, (250, 248, 245), (240, 235, 225))
        draw = ImageDraw.Draw(img)
        
        # العنوان الرئيسي
        cx = size[0] // 2 + 150
        cy = 80
        self.draw_text(draw, title, cx, cy, 1.0, INK_COLORS['black'])
        
        # خط فاصل
        draw.line([(100, 140), (size[0]-100, 140)], fill=INK_COLORS['brown'], width=3)
        
        # العناصر
        y_offset = 200
        colors = [(66, 133, 244), (234, 67, 53), (251, 188, 5), (52, 168, 83)]
        
        for i, (item_title, item_desc) in enumerate(items):
            # رقم
            draw.ellipse([80, y_offset-20, 130, y_offset+30], fill=colors[i % len(colors)])
            
            # العنوان
            cx = size[0] - 150
            self.draw_text(draw, item_title, cx, y_offset, 0.7, INK_COLORS['black'])
            
            # الوصف
            cx = size[0] - 180
            self.draw_text(draw, item_desc, cx, y_offset + 60, 0.5, INK_COLORS['brown'])
            
            # خط فاصل
            draw.line([(150, y_offset + 100), (size[0]-100, y_offset + 100)], 
                      fill=(200, 190, 180), width=1)
            
            y_offset += 150
        
        return effects(img, 0.3)
    
    def create_certificate(self, name: str, achievement: str) -> Image.Image:
        """إنشاء شهادة"""
        size = (1200, 850)
        img = self.create_gradient_bg(size, (255, 252, 245), (250, 245, 235))
        draw = ImageDraw.Draw(img)
        
        # إطار مزخرف
        margin = 40
        for i in range(4):
            offset = margin + i * 8
            color = (180 - i*20, 140 - i*15, 50 - i*10)
            draw.rectangle([offset, offset, size[0]-offset, size[1]-offset], 
                          outline=color, width=3-i)
        
        # زخارف الزوايا
        for cx, cy in [(80, 80), (size[0]-80, 80), (80, size[1]-80), (size[0]-80, size[1]-80)]:
            self.draw_islamic_pattern(draw, cx, cy, 35, INK_COLORS['gold'])
        
        # العنوان
        cx = size[0] // 2 + 100
        cy = 150
        self.draw_text(draw, "شهادة تقدير", cx, cy, 1.2, INK_COLORS['gold'])
        
        # الاسم
        cx = size[0] // 2 + 150
        cy = 350
        self.draw_text(draw, name, cx, cy, 1.5, INK_COLORS['black'])
        
        # الإنجاز
        cx = size[0] // 2 + 200
        cy = 500
        self.draw_text(draw, achievement, cx, cy, 0.9, INK_COLORS['brown'])
        
        # خط زخرفي
        draw.line([(200, 600), (size[0]-200, 600)], fill=INK_COLORS['gold'], width=2)
        
        return effects(img, 0.4)
    
    def showcase(self) -> None:
        """عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام توليد الصور المتقدم")
        print("="*60)
        
        # منشورات سوشيال ميديا
        posts = [
            ('بسم الله', 'elegant'),
            ('الحمد لله', 'modern'),
            ('الله', 'nature'),
        ]
        
        for text, style in posts:
            img = self.create_social_media_post(text, style)
            img.save(self.output_dir / f"post_{style}.png")
            print(f"✅ منشور {style}: {text}")
        
        # اقتباسات
        quotes = [
            ('لا اله الا الله', 'محمد رسول الله'),
            ('الحمد لله رب العالمين', ''),
        ]
        
        for i, (quote, author) in enumerate(quotes):
            img = self.create_quote_image(quote, author)
            img.save(self.output_dir / f"quote_{i+1}.png")
            print(f"✅ اقتباس: {quote[:20]}...")
        
        # رسوم بيانية
        pie_data = {'المبيعات': 35, 'التسويق': 25, 'التطوير': 20, 'الدعم': 20}
        img = self.create_pie_chart(pie_data, "توزيع الميزانية")
        img.save(self.output_dir / "pie_chart.png")
        print("✅ رسم بياني دائري")
        
        bar_data = {'يناير': 100, 'فبراير': 150, 'مارس': 120, 'ابريل': 180}
        img = self.create_bar_chart(bar_data, "المبيعات الشهرية")
        img.save(self.output_dir / "bar_chart.png")
        print("✅ رسم بياني شريطي")
        
        # إنفوجرافيك
        items = [
            ('الخطوة الاولى', 'التخطيط والتصميم'),
            ('الخطوة الثانية', 'التنفيذ والبناء'),
            ('الخطوة الثالثة', 'الاختبار والتحسين'),
            ('الخطوة الرابعة', 'الاطلاق والمتابعة'),
        ]
        img = self.create_infographic("خطوات النجاح", items)
        img.save(self.output_dir / "infographic.png")
        print("✅ إنفوجرافيك")
        
        # شهادة
        img = self.create_certificate("محمد احمد", "التميز في الخط العربي")
        img.save(self.output_dir / "certificate.png")
        print("✅ شهادة تقدير")
        
        print(f"\n✅ تم في: {self.output_dir}")


if __name__ == "__main__":
    ImageGenerator().showcase()

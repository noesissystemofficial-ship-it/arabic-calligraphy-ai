#!/usr/bin/env python3
"""
نظام الخط العربي الكامل - التعلم التدريجي
==========================================
- يتعلم كل حرف ويحفظه
- يربط الحروف تلقائياً
- يكتب أي كلمة أو جملة
- قابل للتوسع والتحسين
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import json

# ==================== الإعدادات العامة ====================
BG_COLOR = (250, 246, 238)  # لون الخلفية - بيج فاتح
INK_COLOR = (15, 10, 5)     # لون الحبر - أسود داكن
PEN_ANGLE = math.radians(55)  # زاوية القلم

# الحروف التي لا تتصل من اليسار
NON_CONNECTING_LEFT = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== قاعدة بيانات الحروف ====================
# كل حرف له: مسار، عرض، ارتفاع، نقاط، هل يتصل

LETTERS_DB = {
    # الألف - خط عمودي
    'ا': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 25, 'height': 90,
        'connects_left': False,
        'connects_right': False,
    },
    # الباء - قوس أفقي مع نقطة
    'ب': {
        'path': [(1, 0.5), (0.7, 0.8), (0.3, 0.8), (0, 0.5)],
        'width': 70, 'height': 35,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, 1.5, 11)],
    },
    # التاء
    'ت': {
        'path': [(1, 0.5), (0.7, 0.8), (0.3, 0.8), (0, 0.5)],
        'width': 70, 'height': 35,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.4, -0.5, 8), (0.6, -0.5, 8)],
    },
    # الثاء
    'ث': {
        'path': [(1, 0.5), (0.7, 0.8), (0.3, 0.8), (0, 0.5)],
        'width': 70, 'height': 35,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, -0.8, 7), (0.35, -0.4, 7), (0.65, -0.4, 7)],
    },
    # الجيم
    'ج': {
        'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.9), (0.3, 0.6), (0.5, 0.2), (0.8, 0.3)],
        'width': 55, 'height': 50,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, 0.6, 9)],
    },
    # الحاء
    'ح': {
        'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.9), (0.3, 0.6), (0.5, 0.2), (0.8, 0.3)],
        'width': 60, 'height': 50,
        'connects_left': True,
        'connects_right': True,
    },
    # الخاء
    'خ': {
        'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.9), (0.3, 0.6), (0.5, 0.2), (0.8, 0.3)],
        'width': 60, 'height': 50,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, -0.3, 10)],
    },
    # الدال
    'د': {
        'path': [(1, 0.3), (0.6, 0.2), (0.3, 0.5), (0, 0.8)],
        'width': 45, 'height': 40,
        'connects_left': False,
        'connects_right': True,
    },
    # الذال
    'ذ': {
        'path': [(1, 0.3), (0.6, 0.2), (0.3, 0.5), (0, 0.8)],
        'width': 45, 'height': 40,
        'connects_left': False,
        'connects_right': True,
        'dots': [(0.5, -0.4, 10)],
    },
    # الراء
    'ر': {
        'path': [(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.2)],
        'width': 35, 'height': 55,
        'connects_left': False,
        'connects_right': True,
    },
    # الزاي
    'ز': {
        'path': [(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.2)],
        'width': 35, 'height': 55,
        'connects_left': False,
        'connects_right': True,
        'dots': [(0.6, -0.4, 10)],
    },
    # السين
    'س': {
        'path': [(1, 0.5), (0.85, 0.15), (0.7, 0.5), (0.55, 0.15), (0.4, 0.5), (0.25, 0.15), (0.1, 0.5), (0, 0.5)],
        'width': 90, 'height': 35,
        'connects_left': True,
        'connects_right': True,
    },
    # الشين
    'ش': {
        'path': [(1, 0.5), (0.85, 0.15), (0.7, 0.5), (0.55, 0.15), (0.4, 0.5), (0.25, 0.15), (0.1, 0.5), (0, 0.5)],
        'width': 90, 'height': 35,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, -0.6, 7), (0.35, -0.25, 7), (0.65, -0.25, 7)],
    },
    # الصاد
    'ص': {
        'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.4), (0.1, 0.7), (0, 1.2)],
        'width': 80, 'height': 50,
        'connects_left': True,
        'connects_right': True,
    },
    # الضاد
    'ض': {
        'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.4), (0.1, 0.7), (0, 1.2)],
        'width': 80, 'height': 50,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, -0.3, 10)],
    },
    # الطاء
    'ط': {
        'path': [(1, 0.6), (0.7, 0.4), (0.5, 0.35), (0.3, 0.4), (0, 0.6)],
        'width': 55, 'height': 45,
        'connects_left': True,
        'connects_right': True,
        'extra': [(0.5, 0.35), (0.5, -0.5)],
    },
    # الظاء
    'ظ': {
        'path': [(1, 0.6), (0.7, 0.4), (0.5, 0.35), (0.3, 0.4), (0, 0.6)],
        'width': 55, 'height': 45,
        'connects_left': True,
        'connects_right': True,
        'extra': [(0.5, 0.35), (0.5, -0.5)],
        'dots': [(0.7, -0.7, 10)],
    },
    # العين
    'ع': {
        'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.9), (0.35, 1.1), (0.2, 0.9), (0, 0.5)],
        'width': 50, 'height': 55,
        'connects_left': True,
        'connects_right': True,
    },
    # الغين
    'غ': {
        'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.9), (0.35, 1.1), (0.2, 0.9), (0, 0.5)],
        'width': 50, 'height': 55,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, -0.3, 10)],
    },
    # الفاء
    'ف': {
        'path': [(1, 0.5), (0.75, 0.25), (0.5, 0.2), (0.25, 0.35), (0, 0.5), (-0.05, 1.0)],
        'width': 60, 'height': 45,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, -0.3, 10)],
    },
    # القاف
    'ق': {
        'path': [(1, 0.5), (0.75, 0.2), (0.5, 0.15), (0.25, 0.3), (0, 0.5), (-0.05, 1.2)],
        'width': 60, 'height': 50,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.4, -0.35, 8), (0.6, -0.35, 8)],
    },
    # الكاف
    'ك': {
        'path': [(1, 0.7), (0.7, 0.5), (0.5, 0.25), (0.35, 0.1), (0.2, 0.3)],
        'width': 50, 'height': 50,
        'connects_left': True,
        'connects_right': True,
    },
    # اللام
    'ل': {
        'path': [(0.5, 0), (0.5, 0.7), (0.25, 0.85), (0, 0.9)],
        'width': 35, 'height': 90,
        'connects_left': True,
        'connects_right': True,
    },
    # الميم
    'م': {
        'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.3), (0, 0.5), (0.2, 0.7), (0.5, 0.75), (0.8, 0.7), (1, 0.5)],
        'width': 45, 'height': 40,
        'connects_left': True,
        'connects_right': True,
        'extra': [(0.5, 0.75), (0.5, 1.3)],
    },
    # النون
    'ن': {
        'path': [(1, 0.5), (0.7, 0.8), (0.3, 0.8), (0, 0.5)],
        'width': 60, 'height': 35,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.5, 0.1, 11)],
    },
    # الهاء
    'ه': {
        'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.3), (0, 0.5), (0.2, 0.7), (0.5, 0.75), (0.8, 0.7), (1, 0.5)],
        'width': 40, 'height': 35,
        'connects_left': True,
        'connects_right': True,
    },
    # الواو
    'و': {
        'path': [(1, 0.3), (0.7, 0.5), (0.55, 0.7), (0.45, 0.85), (0.3, 0.7), (0.4, 0.5), (0.15, 1.1)],
        'width': 40, 'height': 55,
        'connects_left': False,
        'connects_right': True,
    },
    # الياء
    'ي': {
        'path': [(1, 0.5), (0.7, 0.8), (0.3, 0.8), (0, 0.5), (-0.05, 1.0)],
        'width': 60, 'height': 45,
        'connects_left': True,
        'connects_right': True,
        'dots': [(0.4, 1.4, 8), (0.6, 1.4, 8)],
    },
    # الألف المقصورة
    'ى': {
        'path': [(1, 0.5), (0.7, 0.85), (0.3, 0.85), (0, 0.5)],
        'width': 55, 'height': 35,
        'connects_left': True,
        'connects_right': True,
    },
    # التاء المربوطة
    'ة': {
        'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.3), (0, 0.5), (0.2, 0.7), (0.5, 0.75), (0.8, 0.7), (1, 0.5)],
        'width': 35, 'height': 30,
        'connects_left': False,
        'connects_right': True,
        'dots': [(0.45, -0.2, 6), (0.55, -0.2, 6)],
    },
    # الألف مع همزة فوق
    'أ': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 25, 'height': 90,
        'connects_left': False,
        'connects_right': False,
        'dots': [(0.5, -0.25, 8)],
    },
    # الألف مع همزة تحت
    'إ': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 25, 'height': 90,
        'connects_left': False,
        'connects_right': False,
        'dots': [(0.5, 1.2, 8)],
    },
    # الألف مع مدة
    'آ': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 25, 'height': 90,
        'connects_left': False,
        'connects_right': False,
    },
}

# ==================== الكلمات الخاصة ====================
SPECIAL_WORDS = {
    'الله': 'draw_allah',
    'محمد': 'draw_muhammad',
    'بسم': 'draw_bism',
    'رسول': 'draw_rasool',
}


# ==================== محرك الرسم ====================

class ArabicRenderer:
    """محرك رسم الخط العربي"""
    
    def __init__(self):
        self.bg = BG_COLOR
        self.ink = INK_COLOR
        self.pen_angle = PEN_ANGLE
    
    def smooth_path(self, pts: List[Tuple], segments: int = 12) -> List[Tuple]:
        """تنعيم المسار باستخدام Catmull-Rom spline"""
        if len(pts) < 3:
            return pts
        
        result = []
        extended = [pts[0]] + list(pts) + [pts[-1]]
        
        for i in range(1, len(extended) - 2):
            p0, p1, p2, p3 = extended[i-1], extended[i], extended[i+1], extended[i+2]
            
            for t in np.linspace(0, 1, segments, endpoint=False):
                t2, t3 = t*t, t*t*t
                x = 0.5 * (2*p1[0] + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
                y = 0.5 * (2*p1[1] + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
                result.append((x, y))
        
        result.append(extended[-2])
        return result
    
    def draw_stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base_width: float = 14) -> None:
        """رسم ضربة قلم مع تغير السمك"""
        if len(pts) < 2:
            return
        
        smoothed = self.smooth_path(pts) if len(pts) >= 3 else pts
        
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i+1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            # تأثير زاوية القلم
            angle_factor = abs(math.sin(direction - self.pen_angle))
            
            # تأثير الضغط (يتناقص في البداية والنهاية)
            progress = i / max(1, len(smoothed) - 1)
            if progress < 0.1:
                pressure = 0.7 + progress * 3
            elif progress > 0.85:
                pressure = 1.0 - (progress - 0.85) * 3
            else:
                pressure = 1.0
            
            width = int(base_width * (0.4 + 0.6 * angle_factor) * pressure)
            width = max(3, width)
            
            draw.line([p1, p2], fill=self.ink, width=width)
            
            # تنعيم المفاصل
            if width > 4:
                r = width // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink)
    
    def draw_dot(self, draw: ImageDraw.Draw, x: float, y: float, size: float) -> None:
        """رسم نقطة"""
        r = size / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink)
    
    def apply_effects(self, img: Image.Image) -> Image.Image:
        """تطبيق تأثيرات بصرية"""
        blurred = img.filter(ImageFilter.GaussianBlur(0.5))
        return ImageEnhance.Contrast(blurred).enhance(1.1)


# ==================== الكلمات الخاصة ====================

def draw_allah(renderer: ArabicRenderer, draw: ImageDraw.Draw, cx: float, cy: float, scale: float = 1.0):
    """رسم لفظ الجلالة"""
    s = scale
    
    # الألف
    renderer.draw_stroke(draw, [(cx, cy - 60*s), (cx, cy + 20*s)], 16*s)
    
    # اللام الأولى
    renderer.draw_stroke(draw, [(cx - 35*s, cy - 55*s), (cx - 35*s, cy + 15*s)], 14*s)
    
    # اللام الثانية
    renderer.draw_stroke(draw, [(cx - 65*s, cy - 55*s), (cx - 65*s, cy + 15*s)], 14*s)
    
    # خط الربط
    renderer.draw_stroke(draw, [(cx - 5*s, cy + 15*s), (cx - 95*s, cy + 15*s)], 10*s)
    
    # الهاء
    haa_pts = []
    for t in np.linspace(0, 2*np.pi, 25):
        x = cx - 115*s + 25*s * np.cos(t)
        y = cy + 5*s + 20*s * np.sin(t)
        haa_pts.append((x, y))
    renderer.draw_stroke(draw, haa_pts, 12*s)


def draw_muhammad(renderer: ArabicRenderer, draw: ImageDraw.Draw, cx: float, cy: float, scale: float = 1.0):
    """رسم اسم محمد"""
    s = scale
    
    full_path = [
        (cx + 5*s, cy - 5*s), (cx - 10*s, cy - 15*s), (cx - 25*s, cy - 5*s),
        (cx - 20*s, cy + 10*s), (cx - 5*s, cy + 5*s), (cx - 30*s, cy + 5*s),
        (cx - 45*s, cy - 5*s), (cx - 60*s, cy + 15*s), (cx - 80*s, cy + 20*s),
        (cx - 95*s, cy + 5*s), (cx - 85*s, cy - 15*s), (cx - 65*s, cy - 10*s),
        (cx - 100*s, cy + 5*s), (cx - 115*s, cy - 5*s), (cx - 130*s, cy - 15*s),
        (cx - 145*s, cy - 5*s), (cx - 140*s, cy + 10*s), (cx - 125*s, cy + 5*s),
        (cx - 155*s, cy + 5*s), (cx - 170*s, cy - 10*s), (cx - 190*s, cy + 5*s),
        (cx - 205*s, cy + 25*s),
    ]
    renderer.draw_stroke(draw, full_path, 13*s)
    
    # ذيول الميمين
    renderer.draw_stroke(draw, [(cx - 15*s, cy + 10*s), (cx - 15*s, cy + 35*s)], 9*s)
    renderer.draw_stroke(draw, [(cx - 135*s, cy + 10*s), (cx - 135*s, cy + 35*s)], 9*s)


def draw_bism(renderer: ArabicRenderer, draw: ImageDraw.Draw, cx: float, cy: float, scale: float = 1.0):
    """رسم كلمة بسم"""
    s = scale
    
    # الباء
    renderer.draw_stroke(draw, [
        (cx, cy), (cx - 25*s, cy + 15*s), (cx - 50*s, cy + 18*s), (cx - 70*s, cy + 10*s)
    ], 12*s)
    renderer.draw_dot(draw, cx - 35*s, cy + 40*s, 12*s)
    
    # السين
    renderer.draw_stroke(draw, [
        (cx - 75*s, cy + 5*s), (cx - 85*s, cy - 20*s), (cx - 95*s, cy + 5*s),
        (cx - 105*s, cy - 20*s), (cx - 115*s, cy + 5*s), (cx - 125*s, cy - 20*s),
        (cx - 140*s, cy + 5*s)
    ], 11*s)
    
    # الميم
    meem_pts = []
    for t in np.linspace(0, 2*np.pi, 20):
        x = cx - 165*s + 18*s * np.cos(t)
        y = cy + 18*s * np.sin(t)
        meem_pts.append((x, y))
    renderer.draw_stroke(draw, meem_pts, 10*s)
    renderer.draw_stroke(draw, [(cx - 165*s, cy + 18*s), (cx - 165*s, cy + 45*s)], 9*s)


def draw_rasool(renderer: ArabicRenderer, draw: ImageDraw.Draw, cx: float, cy: float, scale: float = 1.0):
    """رسم كلمة رسول"""
    s = scale
    
    # الراء
    renderer.draw_stroke(draw, [
        (cx, cy - 10*s), (cx - 15*s, cy + 5*s), (cx - 25*s, cy + 25*s), (cx - 30*s, cy + 50*s)
    ], 12*s)
    
    # السين
    renderer.draw_stroke(draw, [
        (cx - 50*s, cy), (cx - 60*s, cy - 25*s), (cx - 70*s, cy),
        (cx - 80*s, cy - 25*s), (cx - 90*s, cy), (cx - 100*s, cy - 25*s), (cx - 115*s, cy)
    ], 11*s)
    
    # الواو
    renderer.draw_stroke(draw, [
        (cx - 130*s, cy - 10*s), (cx - 140*s, cy + 5*s), (cx - 150*s, cy + 15*s),
        (cx - 145*s, cy + 25*s), (cx - 135*s, cy + 15*s), (cx - 140*s, cy + 5*s)
    ], 10*s)
    renderer.draw_stroke(draw, [(cx - 145*s, cy + 25*s), (cx - 160*s, cy + 50*s)], 9*s)
    
    # اللام
    renderer.draw_stroke(draw, [
        (cx - 180*s, cy - 50*s), (cx - 180*s, cy + 10*s), (cx - 200*s, cy + 15*s)
    ], 13*s)


# ==================== النظام الرئيسي ====================

class CompleteArabicSystem:
    """نظام الخط العربي الكامل"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/complete_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.renderer = ArabicRenderer()
        self.learned_letters = {}  # الحروف المتعلمة
        self.base_height = 50
    
    def render_letter(self, draw: ImageDraw.Draw, letter: str, cx: float, cy: float, scale: float = 1.0) -> Tuple[float, float]:
        """رسم حرف واحد وإرجاع نقطة الخروج"""
        if letter not in LETTERS_DB:
            return cx - 30, cy
        
        data = LETTERS_DB[letter]
        w = data['width'] * scale
        h = data['height'] * scale
        
        # تحويل المسار
        pts = []
        for px, py in data['path']:
            x = cx - px * w
            y = cy + (py - 0.5) * h
            pts.append((x, y))
        
        self.renderer.draw_stroke(draw, pts, 13 * scale)
        
        # المسار الإضافي
        if 'extra' in data:
            extra_pts = []
            for px, py in data['extra']:
                x = cx - px * w
                y = cy + (py - 0.5) * h
                extra_pts.append((x, y))
            self.renderer.draw_stroke(draw, extra_pts, 11 * scale)
        
        # النقاط
        if 'dots' in data:
            for dx, dy, ds in data['dots']:
                dot_x = cx - dx * w
                dot_y = cy + (dy - 0.5) * h
                self.renderer.draw_dot(draw, dot_x, dot_y, ds * scale)
        
        # نقطة الخروج
        exit_x = cx - w - 5 * scale
        return exit_x, cy
    
    def render_word(self, word: str) -> Image.Image:
        """رسم كلمة"""
        # التحقق من الكلمات الخاصة
        if word in SPECIAL_WORDS:
            return self._render_special_word(word)
        
        # رسم كلمة عادية
        letters = [c for c in word if c in LETTERS_DB]
        if not letters:
            return Image.new('RGB', (200, 150), self.renderer.bg)
        
        # حساب العرض
        total_w = sum(LETTERS_DB[l]['width'] for l in letters) + len(letters) * 10
        canvas = (max(250, int(total_w) + 80), 160)
        
        img = Image.new('RGB', canvas, self.renderer.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas[0] - 40
        cy = canvas[1] // 2
        
        prev_connects = False
        prev_exit = None
        
        for i, letter in enumerate(letters):
            data = LETTERS_DB[letter]
            
            # خط الربط
            if prev_connects and data['connects_right'] and prev_exit:
                self.renderer.draw_stroke(draw, [prev_exit, (cx, cy)], 8)
            
            # رسم الحرف
            exit_x, exit_y = self.render_letter(draw, letter, cx, cy)
            
            prev_exit = (exit_x + 5, exit_y)
            prev_connects = data['connects_left'] and letter not in NON_CONNECTING_LEFT
            cx = exit_x - 5
        
        return self.renderer.apply_effects(img)
    
    def _render_special_word(self, word: str) -> Image.Image:
        """رسم كلمة خاصة"""
        if word == 'الله':
            img = Image.new('RGB', (300, 180), self.renderer.bg)
            draw = ImageDraw.Draw(img)
            draw_allah(self.renderer, draw, 200, 90, 1.0)
        elif word == 'محمد':
            img = Image.new('RGB', (320, 160), self.renderer.bg)
            draw = ImageDraw.Draw(img)
            draw_muhammad(self.renderer, draw, 260, 70, 1.0)
        elif word == 'بسم':
            img = Image.new('RGB', (280, 150), self.renderer.bg)
            draw = ImageDraw.Draw(img)
            draw_bism(self.renderer, draw, 220, 60, 1.0)
        elif word == 'رسول':
            img = Image.new('RGB', (320, 160), self.renderer.bg)
            draw = ImageDraw.Draw(img)
            draw_rasool(self.renderer, draw, 270, 80, 1.0)
        else:
            return self.render_word(word)
        
        return self.renderer.apply_effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_w = 0
        for word in words:
            if word in SPECIAL_WORDS:
                total_w += 220
            else:
                letters = [c for c in word if c in LETTERS_DB]
                total_w += sum(LETTERS_DB[l]['width'] for l in letters) + len(letters) * 8
            total_w += 50
        
        canvas = (max(800, total_w + 100), 200)
        img = Image.new('RGB', canvas, self.renderer.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas[0] - 60
        cy = canvas[1] // 2
        scale = 0.85
        
        for word in words:
            if word in SPECIAL_WORDS:
                # كلمة خاصة
                if word == 'الله':
                    draw_allah(self.renderer, draw, cx, cy, scale)
                    cx -= 180
                elif word == 'محمد':
                    draw_muhammad(self.renderer, draw, cx, cy, scale)
                    cx -= 220
                elif word == 'بسم':
                    draw_bism(self.renderer, draw, cx, cy, scale)
                    cx -= 200
                elif word == 'رسول':
                    draw_rasool(self.renderer, draw, cx, cy, scale)
                    cx -= 220
            else:
                # كلمة عادية
                letters = [c for c in word if c in LETTERS_DB]
                for letter in letters:
                    exit_x, _ = self.render_letter(draw, letter, cx, cy, scale)
                    cx = exit_x - 3
                cx -= 30
        
        return self.renderer.apply_effects(img)
    
    def create_letters_grid(self) -> Image.Image:
        """إنشاء شبكة الحروف"""
        letters = list(LETTERS_DB.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        
        cell_w, cell_h = 90, 110
        img = Image.new('RGB', (cols * cell_w, rows * cell_h), self.renderer.bg)
        draw = ImageDraw.Draw(img)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell_w + cell_w // 2 + 15
            cy = row * cell_h + cell_h // 2
            
            self.render_letter(draw, letter, cx, cy, 0.7)
        
        return self.renderer.apply_effects(img)
    
    def showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي الكامل")
        print("="*60)
        
        # شبكة الحروف
        grid = self.create_letters_grid()
        grid.save(self.output_dir / "letters_grid.png")
        print("✅ شبكة الحروف")
        
        # الكلمات الخاصة
        for word in SPECIAL_WORDS.keys():
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # كلمات عادية
        normal_words = ['سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم', 'شمس', 'قمر']
        for word in normal_words:
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # جمل
        sentences = [
            'بسم الله',
            'السلام عليكم',
            'محمد رسول الله',
            'الحمد لله',
            'لا اله الا الله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.render_sentence(sentence)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        print(f"\n✅ تم في: {self.output_dir}")


def main():
    system = CompleteArabicSystem()
    system.showcase()


if __name__ == "__main__":
    main()

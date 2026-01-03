#!/usr/bin/env python3
"""
نظام الخط العربي المتقدم v3
===========================
- كتابة خاصة للفظ الجلالة "الله"
- تحسين ربط الحروف
- دعم الكلمات الخاصة
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
import json
from typing import List, Dict, Tuple, Optional

# ==================== الكلمات الخاصة ====================

# لفظ الجلالة "الله" له شكل خاص في الخط العربي
SPECIAL_WORDS = {
    'الله': {
        'template': [
            # الألف الأولى (طويلة)
            {'type': 'stroke', 'points': [(0.85, -0.4), (0.85, 0.4)]},
            # اللام الأولى (مائلة)
            {'type': 'stroke', 'points': [(0.65, -0.45), (0.55, 0.1), (0.45, 0.3)]},
            # اللام الثانية (مائلة)
            {'type': 'stroke', 'points': [(0.4, -0.45), (0.3, 0.1), (0.2, 0.3)]},
            # الهاء (دائرة صغيرة)
            {'type': 'circle', 'center': (0, 0.1), 'radius': 0.15},
            # خط الربط السفلي
            {'type': 'stroke', 'points': [(0.45, 0.3), (0.2, 0.3), (-0.1, 0.25)]},
        ],
        'width': 180,
        'height': 120,
    },
    'محمد': {
        'template': [
            # الميم
            {'type': 'stroke', 'points': [(0.8, 0.1), (0.7, -0.1), (0.55, 0.1), (0.65, 0.25), (0.8, 0.15)]},
            # الحاء
            {'type': 'stroke', 'points': [(0.5, -0.05), (0.3, 0.15), (0.1, 0.25), (0, 0.15), (0.15, -0.05), (0.35, -0.1)]},
            # الميم الثانية
            {'type': 'stroke', 'points': [(-0.1, 0.1), (-0.2, -0.1), (-0.35, 0.1), (-0.25, 0.25), (-0.1, 0.15)]},
            # الدال
            {'type': 'stroke', 'points': [(-0.45, -0.1), (-0.55, 0.1), (-0.7, 0.2)]},
            # خط الربط
            {'type': 'stroke', 'points': [(0.65, 0.25), (0.35, 0.25), (0, 0.25), (-0.25, 0.25), (-0.45, 0.2)]},
        ],
        'width': 200,
        'height': 80,
    },
    'بسم': {
        'template': [
            # الباء
            {'type': 'stroke', 'points': [(0.8, 0.15), (0.6, 0.25), (0.4, 0.3), (0.3, 0.25)]},
            {'type': 'dot', 'center': (0.55, 0.45), 'size': 10},
            # السين
            {'type': 'stroke', 'points': [(0.25, 0.2), (0.15, 0), (0.05, 0.2), (-0.05, 0), (-0.15, 0.2), (-0.3, 0.35)]},
            # الميم
            {'type': 'stroke', 'points': [(-0.4, 0.15), (-0.5, -0.05), (-0.65, 0.15), (-0.55, 0.3), (-0.4, 0.2)]},
            # خط الربط
            {'type': 'stroke', 'points': [(0.3, 0.25), (0.25, 0.25), (-0.3, 0.3), (-0.4, 0.25)]},
        ],
        'width': 180,
        'height': 70,
    },
}


# ==================== قوالب الحروف المحسّنة ====================

LETTER_TEMPLATES = {
    'ا': [(0, -0.45), (0, 0.45)],
    'ب': [(0.4, 0.05), (0.25, 0.18), (0.1, 0.22), (-0.1, 0.22), (-0.25, 0.18), (-0.4, 0.05), (-0.48, 0.35)],
    'ت': [(0.4, 0.05), (0.25, 0.18), (0.1, 0.22), (-0.1, 0.22), (-0.25, 0.18), (-0.4, 0.05), (-0.48, 0.35)],
    'ث': [(0.4, 0.05), (0.25, 0.18), (0.1, 0.22), (-0.1, 0.22), (-0.25, 0.18), (-0.4, 0.05), (-0.48, 0.35)],
    'ج': [(0.35, -0.12), (0.15, 0.08), (-0.08, 0.32), (-0.32, 0.22), (-0.18, -0.02), (0.12, -0.12)],
    'ح': [(0.35, -0.12), (0.15, 0.08), (-0.08, 0.32), (-0.32, 0.22), (-0.18, -0.02), (0.12, -0.12)],
    'خ': [(0.35, -0.12), (0.15, 0.08), (-0.08, 0.32), (-0.32, 0.22), (-0.18, -0.02), (0.12, -0.12)],
    'د': [(0.22, -0.18), (0.08, 0.05), (-0.12, 0.18), (-0.22, 0.12)],
    'ذ': [(0.22, -0.18), (0.08, 0.05), (-0.12, 0.18), (-0.22, 0.12)],
    'ر': [(0.12, -0.22), (0, 0.05), (-0.18, 0.38)],
    'ز': [(0.12, -0.22), (0, 0.05), (-0.18, 0.38)],
    'س': [(0.42, 0.08), (0.28, -0.12), (0.18, 0.08), (0.02, -0.12), (-0.08, 0.08), (-0.28, -0.12), (-0.38, 0.08), (-0.48, 0.32)],
    'ش': [(0.42, 0.08), (0.28, -0.12), (0.18, 0.08), (0.02, -0.12), (-0.08, 0.08), (-0.28, -0.12), (-0.38, 0.08), (-0.48, 0.32)],
    'ص': [(0.38, 0.08), (0.18, -0.08), (0, -0.12), (-0.18, -0.08), (-0.32, 0.12), (-0.42, 0.38)],
    'ض': [(0.38, 0.08), (0.18, -0.08), (0, -0.12), (-0.18, -0.08), (-0.32, 0.12), (-0.42, 0.38)],
    'ط': [(0.28, 0.12), (0.12, -0.12), (0, -0.18), (-0.12, -0.12), (-0.28, 0.12), (0, -0.42)],
    'ظ': [(0.28, 0.12), (0.12, -0.12), (0, -0.18), (-0.12, -0.12), (-0.28, 0.12), (0, -0.42)],
    'ع': [(0.18, -0.22), (-0.02, -0.02), (-0.22, 0.18), (-0.12, 0.38), (0.08, 0.22), (0.22, 0)],
    'غ': [(0.18, -0.22), (-0.02, -0.02), (-0.22, 0.18), (-0.12, 0.38), (0.08, 0.22), (0.22, 0)],
    'ف': [(0.28, 0.08), (0.08, -0.18), (-0.08, -0.18), (-0.28, 0.08), (-0.38, 0.32)],
    'ق': [(0.28, 0.08), (0.08, -0.22), (-0.08, -0.22), (-0.28, 0.08), (-0.38, 0.42)],
    'ك': [(0.28, 0.28), (0.08, 0.08), (-0.08, -0.18), (0, -0.32), (0.18, -0.12)],
    'ل': [(0, -0.42), (-0.12, 0.08), (0.05, 0.32), (0.28, 0.42)],
    'م': [(0.22, 0.08), (0, -0.18), (-0.22, 0.08), (0, 0.28), (0.22, 0.08), (0.38, 0.22)],
    'ن': [(0.28, 0.08), (0.12, 0.18), (0, 0.22), (-0.12, 0.18), (-0.28, 0.08), (-0.38, 0.28)],
    'ه': [(0.18, 0.08), (0, -0.12), (-0.18, 0.08), (0, 0.18), (0.18, 0.08)],
    'و': [(0.18, -0.18), (0, -0.08), (-0.12, 0.08), (-0.02, 0.28), (0.08, 0.18), (0.12, 0), (-0.22, 0.38)],
    'ي': [(0.28, 0.08), (0.12, 0.18), (0, 0.22), (-0.12, 0.18), (-0.28, 0.08), (-0.38, 0.32)],
    'ى': [(0.28, 0.08), (0.08, 0.22), (-0.08, 0.28), (-0.28, 0.12), (-0.38, 0.32)],
    'ة': [(0.12, 0.08), (0, -0.08), (-0.12, 0.08), (0, 0.12), (0.12, 0.08)],
    'ء': [(0.08, -0.08), (-0.08, 0.08)],
    'أ': [(0, -0.42), (0, 0.42)],
    'إ': [(0, -0.42), (0, 0.42)],
    'آ': [(0, -0.42), (0, 0.42)],
    'ؤ': [(0.18, -0.18), (0, -0.08), (-0.12, 0.08), (-0.02, 0.28), (0.08, 0.18), (0.12, 0), (-0.22, 0.38)],
    'ئ': [(0.28, 0.08), (0.12, 0.18), (0, 0.22), (-0.12, 0.18), (-0.28, 0.08), (-0.38, 0.32)],
}

LETTER_METRICS = {
    'ا': {'w': 28, 'h': 110, 'cr': False, 'cl': False, 'yo': 0},
    'ب': {'w': 95, 'h': 55, 'cr': True, 'cl': True, 'yo': 0},
    'ت': {'w': 95, 'h': 55, 'cr': True, 'cl': True, 'yo': 0},
    'ث': {'w': 95, 'h': 55, 'cr': True, 'cl': True, 'yo': 0},
    'ج': {'w': 80, 'h': 68, 'cr': True, 'cl': True, 'yo': 12},
    'ح': {'w': 95, 'h': 58, 'cr': True, 'cl': True, 'yo': 8},
    'خ': {'w': 95, 'h': 58, 'cr': True, 'cl': True, 'yo': 8},
    'د': {'w': 48, 'h': 48, 'cr': False, 'cl': True, 'yo': 0},
    'ذ': {'w': 48, 'h': 48, 'cr': False, 'cl': True, 'yo': 0},
    'ر': {'w': 38, 'h': 58, 'cr': False, 'cl': True, 'yo': 12},
    'ز': {'w': 38, 'h': 58, 'cr': False, 'cl': True, 'yo': 12},
    'س': {'w': 115, 'h': 48, 'cr': True, 'cl': True, 'yo': 0},
    'ش': {'w': 115, 'h': 48, 'cr': True, 'cl': True, 'yo': 0},
    'ص': {'w': 100, 'h': 52, 'cr': True, 'cl': True, 'yo': 0},
    'ض': {'w': 100, 'h': 52, 'cr': True, 'cl': True, 'yo': 0},
    'ط': {'w': 68, 'h': 78, 'cr': True, 'cl': True, 'yo': 0},
    'ظ': {'w': 68, 'h': 78, 'cr': True, 'cl': True, 'yo': 0},
    'ع': {'w': 68, 'h': 58, 'cr': True, 'cl': True, 'yo': 8},
    'غ': {'w': 68, 'h': 58, 'cr': True, 'cl': True, 'yo': 8},
    'ف': {'w': 78, 'h': 58, 'cr': True, 'cl': True, 'yo': 0},
    'ق': {'w': 78, 'h': 62, 'cr': True, 'cl': True, 'yo': 5},
    'ك': {'w': 68, 'h': 68, 'cr': True, 'cl': True, 'yo': 0},
    'ل': {'w': 38, 'h': 105, 'cr': True, 'cl': True, 'yo': -22},
    'م': {'w': 58, 'h': 58, 'cr': True, 'cl': True, 'yo': 0},
    'ن': {'w': 78, 'h': 48, 'cr': True, 'cl': True, 'yo': 0},
    'ه': {'w': 48, 'h': 42, 'cr': True, 'cl': True, 'yo': 0},
    'و': {'w': 48, 'h': 58, 'cr': False, 'cl': True, 'yo': 8},
    'ي': {'w': 78, 'h': 52, 'cr': True, 'cl': True, 'yo': 8},
    'ى': {'w': 78, 'h': 48, 'cr': True, 'cl': True, 'yo': 0},
    'ة': {'w': 48, 'h': 42, 'cr': False, 'cl': True, 'yo': 0},
    'ء': {'w': 28, 'h': 28, 'cr': False, 'cl': False, 'yo': -12},
    'أ': {'w': 28, 'h': 105, 'cr': False, 'cl': False, 'yo': 0},
    'إ': {'w': 28, 'h': 105, 'cr': False, 'cl': False, 'yo': 0},
    'آ': {'w': 28, 'h': 105, 'cr': False, 'cl': False, 'yo': 0},
    'ؤ': {'w': 48, 'h': 58, 'cr': False, 'cl': True, 'yo': 8},
    'ئ': {'w': 78, 'h': 52, 'cr': True, 'cl': True, 'yo': 8},
}

LETTER_DOTS = {
    'ب': [{'x': 0, 'y': 0.42, 's': 10}],
    'ت': [{'x': -0.1, 'y': -0.32, 's': 8}, {'x': 0.1, 'y': -0.32, 's': 8}],
    'ث': [{'x': 0, 'y': -0.42, 's': 7}, {'x': -0.12, 'y': -0.28, 's': 7}, {'x': 0.12, 'y': -0.28, 's': 7}],
    'ج': [{'x': 0, 'y': 0.18, 's': 9}],
    'خ': [{'x': 0, 'y': -0.42, 's': 9}],
    'ذ': [{'x': 0.1, 'y': -0.42, 's': 9}],
    'ز': [{'x': 0.1, 'y': -0.42, 's': 9}],
    'ش': [{'x': 0, 'y': -0.52, 's': 7}, {'x': -0.15, 'y': -0.38, 's': 7}, {'x': 0.15, 'y': -0.38, 's': 7}],
    'ض': [{'x': 0.1, 'y': -0.42, 's': 9}],
    'ظ': [{'x': 0.15, 'y': -0.52, 's': 9}],
    'غ': [{'x': 0, 'y': -0.42, 's': 9}],
    'ف': [{'x': 0, 'y': -0.42, 's': 9}],
    'ق': [{'x': -0.1, 'y': -0.42, 's': 8}, {'x': 0.1, 'y': -0.42, 's': 8}],
    'ن': [{'x': 0, 'y': -0.32, 's': 10}],
    'ي': [{'x': -0.1, 'y': 0.48, 's': 8}, {'x': 0.1, 'y': 0.48, 's': 8}],
    'ة': [{'x': -0.05, 'y': -0.32, 's': 6}, {'x': 0.05, 'y': -0.32, 's': 6}],
    'أ': [{'x': 0, 'y': -0.58, 's': 8}],
    'إ': [{'x': 0, 'y': 0.58, 's': 8}],
    'آ': [{'x': 0, 'y': -0.52, 's': 6}],
    'ؤ': [{'x': 0.15, 'y': -0.38, 's': 8}],
    'ئ': [{'x': 0, 'y': 0.52, 's': 8}],
}


# ==================== محرك الرسم المتقدم ====================

class AdvancedRenderer:
    """محرك رسم متقدم"""
    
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
        """منحنى الضغط"""
        if p < 0.1:
            return 0.55 + p * 4
        elif p < 0.75:
            return 0.95 - (p - 0.1) * 0.1
        else:
            return 0.85 - (p - 0.75) * 3
    
    def width(self, dir: float, pres: float, base: float) -> int:
        """سمك الخط"""
        af = abs(math.sin(dir - self.pen_angle))
        w = base * (0.45 + 0.55 * af) * pres
        return max(2, int(w))
    
    def stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base: float = 10) -> None:
        """رسم ضربة"""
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
        """رسم نقطة"""
        r = s / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink)
    
    def circle(self, draw: ImageDraw.Draw, cx: float, cy: float, r: float, w: float = 6) -> None:
        """رسم دائرة"""
        pts = []
        for i in range(24):
            angle = 2 * math.pi * i / 24
            pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        pts.append(pts[0])
        self.stroke(draw, pts, w)
    
    def connect(self, draw: ImageDraw.Draw, x1: float, y1: float, x2: float, y2: float, w: float = 5) -> None:
        """خط ربط"""
        draw.line([(x1, y1), (x2, y2)], fill=self.ink, width=int(w))
    
    def effects(self, img: Image.Image) -> Image.Image:
        """تأثيرات"""
        blurred = img.filter(ImageFilter.GaussianBlur(0.4))
        return ImageEnhance.Contrast(blurred).enhance(1.12)


# ==================== النظام الرئيسي ====================

class AdvancedArabicSystem:
    """النظام المتقدم للخط العربي"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/advanced_v3_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.r = AdvancedRenderer()
    
    def render_special_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Optional[Image.Image]:
        """رسم كلمة خاصة"""
        if word not in SPECIAL_WORDS:
            return None
        
        spec = SPECIAL_WORDS[word]
        w, h = spec['width'], spec['height']
        
        if canvas_size is None:
            canvas_size = (w + 80, h + 80)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx, cy = canvas_size[0] // 2, canvas_size[1] // 2
        
        for item in spec['template']:
            if item['type'] == 'stroke':
                pts = [(cx + p[0] * w, cy + p[1] * h) for p in item['points']]
                self.r.stroke(draw, pts, 10)
            elif item['type'] == 'circle':
                c = item['center']
                self.r.circle(draw, cx + c[0] * w, cy + c[1] * h, item['radius'] * min(w, h), 8)
            elif item['type'] == 'dot':
                c = item['center']
                self.r.dot(draw, cx + c[0] * w, cy + c[1] * h, item['size'])
        
        return img
    
    def render_letter(self, letter: str, cx: float, cy: float, scale: float = 1.0) -> Tuple[List[Tuple], dict]:
        """رسم حرف"""
        m = LETTER_METRICS.get(letter, {'w': 50, 'h': 50, 'cr': True, 'cl': True, 'yo': 0})
        t = LETTER_TEMPLATES.get(letter, [(0, 0)])
        
        w, h = m['w'] * scale, m['h'] * scale
        yo = m['yo'] * scale
        
        pts = [(cx + p[0] * w, cy + yo + p[1] * h) for p in t]
        return pts, m
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة"""
        # تحقق من الكلمات الخاصة
        special = self.render_special_word(word, canvas_size)
        if special:
            return self.r.effects(special)
        
        # حساب العرض
        total_w = sum(LETTER_METRICS.get(c, {'w': 50})['w'] for c in word if c != ' ')
        total_w += len(word) * 15
        
        if canvas_size is None:
            canvas_size = (max(300, total_w + 80), 200)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        baseline = canvas_size[1] // 2
        x = canvas_size[0] - 50
        
        prev_x = None
        prev_m = None
        
        for letter in word:
            if letter == ' ':
                x -= 40
                prev_x = None
                prev_m = None
                continue
            
            m = LETTER_METRICS.get(letter, {'w': 50, 'h': 50, 'cr': True, 'cl': True, 'yo': 0})
            w = m['w']
            
            cx = x - w // 2
            cy = baseline + m['yo']
            
            # خط الربط
            if prev_x and prev_m:
                if prev_m['cl'] and m['cr']:
                    self.r.connect(draw, prev_x, baseline, cx + w//2, baseline, 5)
            
            # رسم الحرف
            pts, _ = self.render_letter(letter, cx, cy)
            self.r.stroke(draw, pts, 9)
            
            # النقاط
            for d in LETTER_DOTS.get(letter, []):
                dx = cx + d['x'] * w
                dy = cy + d['y'] * m['h']
                self.r.dot(draw, dx, dy, d['s'])
            
            prev_x = cx - w//2
            prev_m = m
            x -= w + 15
        
        return self.r.effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # تحقق من الكلمات الخاصة
        special_words_in_sentence = [w for w in words if w in SPECIAL_WORDS]
        
        total_w = 0
        for word in words:
            if word in SPECIAL_WORDS:
                total_w += SPECIAL_WORDS[word]['width'] + 50
            else:
                total_w += sum(LETTER_METRICS.get(c, {'w': 50})['w'] for c in word) + len(word) * 12 + 50
        
        canvas_size = (max(800, total_w + 100), 200)
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        baseline = canvas_size[1] // 2
        x = canvas_size[0] - 50
        
        for word in words:
            if word in SPECIAL_WORDS:
                # رسم الكلمة الخاصة
                spec = SPECIAL_WORDS[word]
                sw, sh = spec['width'], spec['height']
                cx = x - sw // 2
                
                for item in spec['template']:
                    if item['type'] == 'stroke':
                        pts = [(cx + p[0] * sw, baseline + p[1] * sh) for p in item['points']]
                        self.r.stroke(draw, pts, 8)
                    elif item['type'] == 'circle':
                        c = item['center']
                        self.r.circle(draw, cx + c[0] * sw, baseline + c[1] * sh, item['radius'] * min(sw, sh), 6)
                    elif item['type'] == 'dot':
                        c = item['center']
                        self.r.dot(draw, cx + c[0] * sw, baseline + c[1] * sh, item['size'] * 0.8)
                
                x -= sw + 50
            else:
                # رسم كلمة عادية
                prev_x = None
                prev_m = None
                
                for letter in word:
                    m = LETTER_METRICS.get(letter, {'w': 50, 'h': 50, 'cr': True, 'cl': True, 'yo': 0})
                    w = m['w']
                    
                    cx = x - w // 2
                    cy = baseline + m['yo']
                    
                    if prev_x and prev_m:
                        if prev_m['cl'] and m['cr']:
                            self.r.connect(draw, prev_x, baseline, cx + w//2, baseline, 4)
                    
                    pts, _ = self.render_letter(letter, cx, cy, 0.85)
                    self.r.stroke(draw, pts, 7)
                    
                    for d in LETTER_DOTS.get(letter, []):
                        dx = cx + d['x'] * w * 0.85
                        dy = cy + d['y'] * m['h'] * 0.85
                        self.r.dot(draw, dx, dy, d['s'] * 0.85)
                    
                    prev_x = cx - w//2
                    prev_m = m
                    x -= w + 10
                
                x -= 40
        
        return self.r.effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي المتقدم v3")
        print("="*60)
        
        # 1. الكلمات الخاصة
        for word in SPECIAL_WORDS.keys():
            img = self.render_special_word(word)
            if img:
                img = self.r.effects(img)
                img.save(self.output_dir / f"special_{word}.png")
                print(f"✅ كلمة خاصة: {word}")
        
        # 2. كلمات عادية
        words = ['سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم', 'شمس', 'قمر']
        for word in words:
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ كلمة: {word}")
        
        # 3. جمل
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
        
        # 4. شبكة الحروف
        letters = list(LETTER_TEMPLATES.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        cell = 85
        
        grid = Image.new('RGB', (cell * cols, cell * rows), self.r.bg)
        draw = ImageDraw.Draw(grid)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell + cell // 2
            cy = row * cell + cell // 2
            
            pts, m = self.render_letter(letter, cx, cy, 0.65)
            self.r.stroke(draw, pts, 5)
            
            for d in LETTER_DOTS.get(letter, []):
                dx = cx + d['x'] * m['w'] * 0.65
                dy = cy + d['y'] * m['h'] * 0.65
                self.r.dot(draw, dx, dy, d['s'] * 0.65)
        
        grid.save(self.output_dir / "letters_grid.png")
        print(f"✅ شبكة الحروف: {len(letters)} حرف")
        
        print(f"\n✅ تم إنشاء العرض في: {self.output_dir}")


def main():
    system = AdvancedArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
نظام الخط العربي المتصل النهائي
================================
- ربط قوي بين الحروف
- كلمات خاصة (الله، محمد، بسم)
- حروف واضحة ومقروءة
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple, Optional

# ==================== الكلمات الخاصة ====================
# مسارات مخصصة للكلمات المهمة

SPECIAL_WORDS = {
    'الله': {
        'path': [
            # الألف الأولى
            (0.95, 0.1), (0.95, 0.6),
            # اللام الأولى (متصلة)
            (0.95, 0.6), (0.85, 0.1), (0.85, 0.55),
            # اللام الثانية (متصلة)
            (0.85, 0.55), (0.75, 0.1), (0.75, 0.55),
            # الهاء (دائرة)
            (0.75, 0.55), (0.65, 0.45), (0.55, 0.5), (0.5, 0.6), (0.55, 0.7), (0.65, 0.65), (0.7, 0.55),
        ],
        'width': 280,
        'height': 180,
    },
    'محمد': {
        'path': [
            # الميم الأولى
            (0.95, 0.5), (0.88, 0.4), (0.8, 0.45), (0.85, 0.55), (0.9, 0.5),
            # خط الربط
            (0.85, 0.55), (0.75, 0.55),
            # الحاء
            (0.75, 0.55), (0.65, 0.45), (0.55, 0.55), (0.6, 0.7), (0.7, 0.65), (0.75, 0.55),
            # خط الربط
            (0.65, 0.55), (0.55, 0.55),
            # الميم الثانية
            (0.55, 0.55), (0.48, 0.45), (0.4, 0.5), (0.45, 0.6), (0.5, 0.55),
            # خط الربط
            (0.45, 0.6), (0.35, 0.6),
            # الدال
            (0.35, 0.5), (0.25, 0.45), (0.15, 0.55), (0.1, 0.65),
        ],
        'width': 320,
        'height': 150,
    },
    'بسم': {
        'path': [
            # الباء
            (0.95, 0.5), (0.85, 0.6), (0.75, 0.55),
            # السين
            (0.75, 0.55), (0.68, 0.35), (0.62, 0.55), (0.55, 0.35), (0.48, 0.55), (0.42, 0.35), (0.35, 0.55),
            # الميم
            (0.35, 0.55), (0.28, 0.45), (0.2, 0.5), (0.25, 0.6), (0.3, 0.55), (0.25, 0.7),
        ],
        'width': 300,
        'height': 140,
        'dots': [(0.85, 0.75, 12)],  # نقطة الباء
    },
    'رسول': {
        'path': [
            # الراء
            (0.95, 0.4), (0.88, 0.5), (0.85, 0.7),
            # السين
            (0.8, 0.5), (0.73, 0.3), (0.67, 0.5), (0.6, 0.3), (0.53, 0.5), (0.47, 0.3), (0.4, 0.5),
            # الواو
            (0.35, 0.4), (0.28, 0.5), (0.25, 0.65), (0.22, 0.5), (0.28, 0.4),
            # اللام
            (0.2, 0.15), (0.2, 0.5), (0.1, 0.55),
        ],
        'width': 340,
        'height': 160,
    },
}

# ==================== الحروف المنفردة ====================
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

LETTER_PATHS = {
    'ا': {'path': [(0.5, 0), (0.5, 1)], 'w': 25, 'h': 1.8, 'conn': False},
    'ب': {'path': [(1, 0.5), (0.7, 0.7), (0.3, 0.7), (0, 0.5)], 'w': 70, 'h': 0.5, 'conn': True, 'dots': [(0.5, 1.3, 11)]},
    'ت': {'path': [(1, 0.5), (0.7, 0.7), (0.3, 0.7), (0, 0.5)], 'w': 70, 'h': 0.5, 'conn': True, 'dots': [(0.4, -0.3, 8), (0.6, -0.3, 8)]},
    'ث': {'path': [(1, 0.5), (0.7, 0.7), (0.3, 0.7), (0, 0.5)], 'w': 70, 'h': 0.5, 'conn': True, 'dots': [(0.5, -0.5, 7), (0.35, -0.2, 7), (0.65, -0.2, 7)]},
    'ج': {'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.8), (0.3, 0.5), (0.5, 0.2), (0.7, 0.3), (1, 0.3)], 'w': 60, 'h': 1.0, 'conn': True, 'dots': [(0.5, 0.55, 9)]},
    'ح': {'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.8), (0.3, 0.5), (0.5, 0.2), (0.7, 0.3), (1, 0.3)], 'w': 65, 'h': 1.0, 'conn': True},
    'خ': {'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.8), (0.3, 0.5), (0.5, 0.2), (0.7, 0.3), (1, 0.3)], 'w': 65, 'h': 1.0, 'conn': True, 'dots': [(0.5, -0.2, 10)]},
    'د': {'path': [(1, 0.3), (0.6, 0.2), (0.3, 0.4), (0, 0.6)], 'w': 45, 'h': 0.7, 'conn': False},
    'ذ': {'path': [(1, 0.3), (0.6, 0.2), (0.3, 0.4), (0, 0.6)], 'w': 45, 'h': 0.7, 'conn': False, 'dots': [(0.5, -0.3, 10)]},
    'ر': {'path': [(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.2)], 'w': 35, 'h': 1.0, 'conn': False},
    'ز': {'path': [(1, 0.2), (0.6, 0.4), (0.4, 0.8), (0.3, 1.2)], 'w': 35, 'h': 1.0, 'conn': False, 'dots': [(0.6, -0.3, 10)]},
    'س': {'path': [(1, 0.5), (0.85, 0.2), (0.75, 0.5), (0.6, 0.2), (0.45, 0.5), (0.3, 0.2), (0.15, 0.5), (0, 0.5)], 'w': 90, 'h': 0.6, 'conn': True},
    'ش': {'path': [(1, 0.5), (0.85, 0.2), (0.75, 0.5), (0.6, 0.2), (0.45, 0.5), (0.3, 0.2), (0.15, 0.5), (0, 0.5)], 'w': 90, 'h': 0.6, 'conn': True, 'dots': [(0.5, -0.4, 7), (0.35, -0.15, 7), (0.65, -0.15, 7)]},
    'ص': {'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.35), (0.1, 0.6), (0, 1.0)], 'w': 80, 'h': 0.9, 'conn': True},
    'ض': {'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.35), (0.1, 0.6), (0, 1.0)], 'w': 80, 'h': 0.9, 'conn': True, 'dots': [(0.5, -0.2, 10)]},
    'ط': {'path': [(1, 0.6), (0.75, 0.4), (0.5, 0.35), (0.25, 0.4), (0, 0.6)], 'w': 60, 'h': 0.8, 'conn': True, 'extra': [(0.5, 0.35), (0.5, -0.3)]},
    'ظ': {'path': [(1, 0.6), (0.75, 0.4), (0.5, 0.35), (0.25, 0.4), (0, 0.6)], 'w': 60, 'h': 0.8, 'conn': True, 'extra': [(0.5, 0.35), (0.5, -0.3)], 'dots': [(0.7, -0.5, 10)]},
    'ع': {'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.8), (0.4, 1.0), (0.2, 0.8), (0, 0.5)], 'w': 55, 'h': 1.0, 'conn': True},
    'غ': {'path': [(1, 0.3), (0.7, 0.5), (0.5, 0.8), (0.4, 1.0), (0.2, 0.8), (0, 0.5)], 'w': 55, 'h': 1.0, 'conn': True, 'dots': [(0.5, -0.2, 10)]},
    'ف': {'path': [(1, 0.5), (0.75, 0.25), (0.5, 0.2), (0.25, 0.3), (0, 0.5), (-0.05, 0.9)], 'w': 65, 'h': 0.8, 'conn': True, 'dots': [(0.5, -0.2, 10)]},
    'ق': {'path': [(1, 0.5), (0.75, 0.2), (0.5, 0.15), (0.25, 0.25), (0, 0.5), (-0.05, 1.1)], 'w': 65, 'h': 0.9, 'conn': True, 'dots': [(0.4, -0.25, 8), (0.6, -0.25, 8)]},
    'ك': {'path': [(1, 0.7), (0.7, 0.5), (0.5, 0.25), (0.4, 0.1), (0.2, 0.25)], 'w': 55, 'h': 0.9, 'conn': True},
    'ل': {'path': [(0.5, 0), (0.5, 0.7), (0.3, 0.85), (0, 0.9)], 'w': 35, 'h': 1.8, 'conn': True},
    'م': {'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.3), (0, 0.5), (0.2, 0.7), (0.5, 0.75), (0.8, 0.7), (1, 0.5)], 'w': 50, 'h': 0.7, 'conn': True, 'extra': [(0.5, 0.75), (0.5, 1.1)]},
    'ن': {'path': [(1, 0.5), (0.7, 0.7), (0.3, 0.7), (0, 0.5)], 'w': 65, 'h': 0.5, 'conn': True, 'dots': [(0.5, 0.1, 11)]},
    'ه': {'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.3), (0, 0.5), (0.2, 0.7), (0.5, 0.75), (0.8, 0.7), (1, 0.5)], 'w': 40, 'h': 0.6, 'conn': True},
    'و': {'path': [(1, 0.3), (0.7, 0.5), (0.6, 0.7), (0.5, 0.85), (0.35, 0.7), (0.45, 0.5), (0.2, 1.0)], 'w': 40, 'h': 1.0, 'conn': False},
    'ي': {'path': [(1, 0.5), (0.7, 0.7), (0.3, 0.7), (0, 0.5), (-0.05, 0.9)], 'w': 65, 'h': 0.8, 'conn': True, 'dots': [(0.4, 1.2, 8), (0.6, 1.2, 8)]},
    'ى': {'path': [(1, 0.5), (0.7, 0.75), (0.3, 0.75), (0, 0.5)], 'w': 60, 'h': 0.5, 'conn': True},
    'ة': {'path': [(1, 0.5), (0.8, 0.3), (0.5, 0.25), (0.2, 0.3), (0, 0.5), (0.2, 0.7), (0.5, 0.75), (0.8, 0.7), (1, 0.5)], 'w': 35, 'h': 0.5, 'conn': False, 'dots': [(0.45, -0.1, 6), (0.55, -0.1, 6)]},
    'أ': {'path': [(0.5, 0), (0.5, 1)], 'w': 25, 'h': 1.8, 'conn': False, 'dots': [(0.5, -0.2, 8)]},
    'إ': {'path': [(0.5, 0), (0.5, 1)], 'w': 25, 'h': 1.8, 'conn': False, 'dots': [(0.5, 1.2, 8)]},
    'آ': {'path': [(0.5, 0), (0.5, 1)], 'w': 25, 'h': 1.8, 'conn': False},
}


class ConnectedRenderer:
    def __init__(self):
        self.bg = (250, 246, 238)
        self.ink = (15, 10, 5)
        self.pen_angle = math.radians(55)
        self.base_h = 50
    
    def smooth(self, pts: List[Tuple], n: int = 12) -> List[Tuple]:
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
    
    def stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base_w: float = 14) -> None:
        if len(pts) < 2:
            return
        
        sm = self.smooth(pts) if len(pts) >= 3 else pts
        
        for i in range(len(sm) - 1):
            p1, p2 = sm[i], sm[i+1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            dir_angle = math.atan2(dy, dx)
            
            # تغير السمك حسب الاتجاه
            af = abs(math.sin(dir_angle - self.pen_angle))
            prog = i / max(1, len(sm) - 1)
            
            # ضغط متغير
            if prog < 0.1:
                pres = 0.7 + prog * 3
            elif prog > 0.85:
                pres = 1.0 - (prog - 0.85) * 3
            else:
                pres = 1.0
            
            w = int(base_w * (0.4 + 0.6 * af) * pres)
            w = max(4, w)
            
            draw.line([p1, p2], fill=self.ink, width=w)
            
            # تنعيم المفاصل
            if w > 5:
                r = w // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink)
    
    def dot(self, draw: ImageDraw.Draw, x: float, y: float, s: float) -> None:
        r = s / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink)
    
    def effects(self, img: Image.Image) -> Image.Image:
        blurred = img.filter(ImageFilter.GaussianBlur(0.6))
        return ImageEnhance.Contrast(blurred).enhance(1.15)


class ConnectedArabicSystem:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/connected_final_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.r = ConnectedRenderer()
    
    def render_special(self, word: str, canvas_size: Tuple[int, int] = None) -> Optional[Image.Image]:
        """رسم كلمة خاصة"""
        if word not in SPECIAL_WORDS:
            return None
        
        spec = SPECIAL_WORDS[word]
        w, h = spec['width'], spec['height']
        
        if canvas_size is None:
            canvas_size = (w + 80, h + 60)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        ox = (canvas_size[0] - w) // 2 + w // 2
        oy = (canvas_size[1] - h) // 2
        
        # تحويل المسار
        pts = []
        for px, py in spec['path']:
            x = ox - (1 - px) * w
            y = oy + py * h
            pts.append((x, y))
        
        self.r.stroke(draw, pts, 16)
        
        # النقاط
        if 'dots' in spec:
            for dx, dy, ds in spec['dots']:
                dot_x = ox - (1 - dx) * w
                dot_y = oy + dy * h
                self.r.dot(draw, dot_x, dot_y, ds)
        
        return self.r.effects(img)
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة عادية"""
        # جرب الكلمات الخاصة أولاً
        special = self.render_special(word)
        if special:
            return special
        
        letters = [c for c in word if c in LETTER_PATHS]
        n = len(letters)
        
        if n == 0:
            return Image.new('RGB', (200, 150), self.r.bg)
        
        # حساب العرض
        total_w = sum(LETTER_PATHS[l]['w'] for l in letters)
        
        if canvas_size is None:
            canvas_size = (max(250, total_w + 100), 180)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        all_pts = []
        all_dots = []
        
        for i, letter in enumerate(letters):
            lp = LETTER_PATHS[letter]
            w = lp['w']
            h = self.r.base_h * lp['h']
            
            # تحويل مسار الحرف
            for px, py in lp['path']:
                x = cx - px * w
                y = cy + (py - 0.5) * h
                all_pts.append((x, y))
            
            # المسار الإضافي
            if 'extra' in lp:
                for px, py in lp['extra']:
                    x = cx - px * w
                    y = cy + (py - 0.5) * h
                    all_pts.append((x, y))
            
            # النقاط
            if 'dots' in lp:
                for dx, dy, ds in lp['dots']:
                    dot_x = cx - dx * w
                    dot_y = cy + (dy - 0.5) * h
                    all_dots.append((dot_x, dot_y, ds))
            
            # تحديث الموقع
            if lp['conn'] and letter not in NON_CONNECTING:
                cx -= w + 5
            else:
                cx -= w + 15
        
        # رسم المسار الكامل
        self.r.stroke(draw, all_pts, 13)
        
        # رسم النقاط
        for dx, dy, ds in all_dots:
            self.r.dot(draw, dx, dy, ds)
        
        return self.r.effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_w = 0
        for word in words:
            if word in SPECIAL_WORDS:
                total_w += SPECIAL_WORDS[word]['width']
            else:
                letters = [c for c in word if c in LETTER_PATHS]
                total_w += sum(LETTER_PATHS[l]['w'] for l in letters)
            total_w += 60
        
        canvas_size = (max(800, total_w + 100), 200)
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        for word in words:
            if word in SPECIAL_WORDS:
                # رسم كلمة خاصة
                spec = SPECIAL_WORDS[word]
                w, h = int(spec['width'] * 0.8), int(spec['height'] * 0.8)
                
                pts = []
                ox = cx
                oy = cy - h // 4
                
                for px, py in spec['path']:
                    x = ox - (1 - px) * w
                    y = oy + py * h * 0.8
                    pts.append((x, y))
                
                self.r.stroke(draw, pts, 12)
                
                if 'dots' in spec:
                    for dx, dy, ds in spec['dots']:
                        dot_x = ox - (1 - dx) * w
                        dot_y = oy + dy * h * 0.8
                        self.r.dot(draw, dot_x, dot_y, ds * 0.8)
                
                cx -= w + 50
            else:
                # رسم كلمة عادية
                letters = [c for c in word if c in LETTER_PATHS]
                
                all_pts = []
                all_dots = []
                word_cx = cx
                
                for letter in letters:
                    lp = LETTER_PATHS[letter]
                    w = int(lp['w'] * 0.85)
                    h = self.r.base_h * lp['h'] * 0.85
                    
                    for px, py in lp['path']:
                        x = word_cx - px * w
                        y = cy + (py - 0.5) * h
                        all_pts.append((x, y))
                    
                    if 'dots' in lp:
                        for dx, dy, ds in lp['dots']:
                            dot_x = word_cx - dx * w
                            dot_y = cy + (dy - 0.5) * h
                            all_dots.append((dot_x, dot_y, ds * 0.85))
                    
                    if lp['conn'] and letter not in NON_CONNECTING:
                        word_cx -= w + 3
                    else:
                        word_cx -= w + 10
                
                self.r.stroke(draw, all_pts, 11)
                
                for dx, dy, ds in all_dots:
                    self.r.dot(draw, dx, dy, ds)
                
                cx = word_cx - 40
        
        return self.r.effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي المتصل النهائي")
        print("="*60)
        
        # الكلمات الخاصة
        for word in SPECIAL_WORDS.keys():
            img = self.render_word(word)
            img.save(self.output_dir / f"special_{word}.png")
            print(f"✅ خاص: {word}")
        
        # كلمات عادية
        words = ['سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم']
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
        
        # شبكة الحروف
        self.create_letters_grid()
        
        print(f"\n✅ تم في: {self.output_dir}")
    
    def create_letters_grid(self) -> None:
        """شبكة الحروف"""
        letters = list(LETTER_PATHS.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        
        cell_w, cell_h = 90, 110
        img = Image.new('RGB', (cols * cell_w, rows * cell_h), self.r.bg)
        draw = ImageDraw.Draw(img)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell_w + cell_w // 2 + 15
            cy = row * cell_h + cell_h // 2
            
            lp = LETTER_PATHS[letter]
            w = lp['w'] * 0.7
            h = self.r.base_h * lp['h'] * 0.7
            
            pts = []
            for px, py in lp['path']:
                x = cx - px * w + w/2
                y = cy + (py - 0.5) * h
                pts.append((x, y))
            
            self.r.stroke(draw, pts, 10)
            
            if 'dots' in lp:
                for dx, dy, ds in lp['dots']:
                    dot_x = cx - dx * w + w/2
                    dot_y = cy + (dy - 0.5) * h
                    self.r.dot(draw, dot_x, dot_y, ds * 0.7)
        
        img = self.r.effects(img)
        img.save(self.output_dir / "letters_grid.png")
        print("✅ شبكة الحروف")


def main():
    system = ConnectedArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

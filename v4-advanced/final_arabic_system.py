#!/usr/bin/env python3
"""
نظام الخط العربي النهائي
========================
- كل حرف يُرسم بشكل منفصل ثم يُربط
- أشكال واضحة ومقروءة
- تحسينات بصرية متقدمة
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple

# ==================== الإعدادات ====================
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== أشكال الحروف ====================
# كل حرف له مسار واضح - الإحداثيات نسبية (0-1)

LETTER_SHAPES = {
    # الألف - خط عمودي طويل
    'ا': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 30,
        'height_scale': 1.8,
        'connects': False,
        'entry_y': 0.5,
    },
    # الباء - قوس أفقي مع نقطة تحت
    'ب': {
        'path': [(0, 0.5), (0.25, 0.7), (0.5, 0.75), (0.75, 0.7), (1, 0.5)],
        'width': 75,
        'height_scale': 0.6,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.5, 1.3, 11)],
    },
    # التاء
    'ت': {
        'path': [(0, 0.5), (0.25, 0.7), (0.5, 0.75), (0.75, 0.7), (1, 0.5)],
        'width': 75,
        'height_scale': 0.6,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.4, -0.3, 9), (0.6, -0.3, 9)],
    },
    # الثاء
    'ث': {
        'path': [(0, 0.5), (0.25, 0.7), (0.5, 0.75), (0.75, 0.7), (1, 0.5)],
        'width': 75,
        'height_scale': 0.6,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.5, -0.5, 8), (0.35, -0.2, 8), (0.65, -0.2, 8)],
    },
    # الجيم - شكل مفتوح مع نقطة داخلية
    'ج': {
        'path': [(0, 0.3), (0.3, 0.5), (0.5, 0.8), (0.7, 0.6), (0.5, 0.3), (0.3, 0.2), (0, 0.3)],
        'width': 65,
        'height_scale': 1.0,
        'connects': True,
        'entry_y': 0.3,
        'dots': [(0.5, 0.55, 10)],
    },
    # الحاء
    'ح': {
        'path': [(0, 0.3), (0.3, 0.5), (0.5, 0.8), (0.7, 0.6), (0.5, 0.3), (0.3, 0.2), (0, 0.3)],
        'width': 70,
        'height_scale': 1.0,
        'connects': True,
        'entry_y': 0.3,
    },
    # الخاء
    'خ': {
        'path': [(0, 0.3), (0.3, 0.5), (0.5, 0.8), (0.7, 0.6), (0.5, 0.3), (0.3, 0.2), (0, 0.3)],
        'width': 70,
        'height_scale': 1.0,
        'connects': True,
        'entry_y': 0.3,
        'dots': [(0.5, -0.2, 10)],
    },
    # الدال - منحنى مائل
    'د': {
        'path': [(0, 0.3), (0.4, 0.2), (0.7, 0.4), (1, 0.6)],
        'width': 50,
        'height_scale': 0.7,
        'connects': False,
        'entry_y': 0.3,
    },
    # الذال
    'ذ': {
        'path': [(0, 0.3), (0.4, 0.2), (0.7, 0.4), (1, 0.6)],
        'width': 50,
        'height_scale': 0.7,
        'connects': False,
        'entry_y': 0.3,
        'dots': [(0.5, -0.3, 10)],
    },
    # الراء - منحنى نازل
    'ر': {
        'path': [(0, 0.2), (0.4, 0.4), (0.6, 0.8), (0.7, 1.2)],
        'width': 40,
        'height_scale': 1.0,
        'connects': False,
        'entry_y': 0.2,
    },
    # الزاي
    'ز': {
        'path': [(0, 0.2), (0.4, 0.4), (0.6, 0.8), (0.7, 1.2)],
        'width': 40,
        'height_scale': 1.0,
        'connects': False,
        'entry_y': 0.2,
        'dots': [(0.4, -0.3, 10)],
    },
    # السين - ثلاث أسنان
    'س': {
        'path': [(0, 0.5), (0.15, 0.2), (0.25, 0.5), (0.4, 0.2), (0.55, 0.5), (0.7, 0.2), (0.85, 0.5), (1, 0.5)],
        'width': 95,
        'height_scale': 0.7,
        'connects': True,
        'entry_y': 0.5,
    },
    # الشين
    'ش': {
        'path': [(0, 0.5), (0.15, 0.2), (0.25, 0.5), (0.4, 0.2), (0.55, 0.5), (0.7, 0.2), (0.85, 0.5), (1, 0.5)],
        'width': 95,
        'height_scale': 0.7,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.5, -0.4, 8), (0.35, -0.15, 8), (0.65, -0.15, 8)],
    },
    # الصاد
    'ص': {
        'path': [(0, 0.5), (0.2, 0.3), (0.5, 0.25), (0.8, 0.35), (0.9, 0.6), (1, 1.0)],
        'width': 85,
        'height_scale': 0.9,
        'connects': True,
        'entry_y': 0.5,
    },
    # الضاد
    'ض': {
        'path': [(0, 0.5), (0.2, 0.3), (0.5, 0.25), (0.8, 0.35), (0.9, 0.6), (1, 1.0)],
        'width': 85,
        'height_scale': 0.9,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.5, -0.2, 10)],
    },
    # الطاء
    'ط': {
        'path': [(0, 0.6), (0.25, 0.4), (0.5, 0.35), (0.75, 0.4), (1, 0.6)],
        'width': 65,
        'height_scale': 0.8,
        'connects': True,
        'entry_y': 0.6,
        'extra': [(0.5, 0.35), (0.5, -0.3)],  # العصا العمودية
    },
    # الظاء
    'ظ': {
        'path': [(0, 0.6), (0.25, 0.4), (0.5, 0.35), (0.75, 0.4), (1, 0.6)],
        'width': 65,
        'height_scale': 0.8,
        'connects': True,
        'entry_y': 0.6,
        'extra': [(0.5, 0.35), (0.5, -0.3)],
        'dots': [(0.7, -0.5, 10)],
    },
    # العين
    'ع': {
        'path': [(0, 0.3), (0.3, 0.5), (0.5, 0.8), (0.4, 1.0), (0.2, 0.8), (0, 0.5)],
        'width': 60,
        'height_scale': 1.0,
        'connects': True,
        'entry_y': 0.3,
    },
    # الغين
    'غ': {
        'path': [(0, 0.3), (0.3, 0.5), (0.5, 0.8), (0.4, 1.0), (0.2, 0.8), (0, 0.5)],
        'width': 60,
        'height_scale': 1.0,
        'connects': True,
        'entry_y': 0.3,
        'dots': [(0.4, -0.2, 10)],
    },
    # الفاء
    'ف': {
        'path': [(0, 0.5), (0.25, 0.25), (0.5, 0.2), (0.75, 0.3), (1, 0.5), (1.05, 0.9)],
        'width': 70,
        'height_scale': 0.8,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.5, -0.2, 10)],
    },
    # القاف
    'ق': {
        'path': [(0, 0.5), (0.25, 0.2), (0.5, 0.15), (0.75, 0.25), (1, 0.5), (1.05, 1.1)],
        'width': 70,
        'height_scale': 0.9,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.4, -0.25, 9), (0.6, -0.25, 9)],
    },
    # الكاف
    'ك': {
        'path': [(0, 0.7), (0.3, 0.5), (0.5, 0.25), (0.4, 0.1), (0.2, 0.25)],
        'width': 60,
        'height_scale': 0.9,
        'connects': True,
        'entry_y': 0.7,
    },
    # اللام - عصا طويلة مع ذيل
    'ل': {
        'path': [(0.5, 0), (0.5, 0.7), (0.7, 0.85), (1, 0.9)],
        'width': 40,
        'height_scale': 1.8,
        'connects': True,
        'entry_y': 0.7,
    },
    # الميم - دائرة مع ذيل
    'م': {
        'path': [(0, 0.5), (0.2, 0.3), (0.5, 0.25), (0.8, 0.3), (1, 0.5), (0.8, 0.7), (0.5, 0.75), (0.2, 0.7), (0, 0.5)],
        'width': 55,
        'height_scale': 0.8,
        'connects': True,
        'entry_y': 0.5,
        'extra': [(0.5, 0.75), (0.5, 1.1)],  # الذيل
    },
    # النون
    'ن': {
        'path': [(0, 0.5), (0.25, 0.7), (0.5, 0.75), (0.75, 0.7), (1, 0.5)],
        'width': 70,
        'height_scale': 0.6,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.5, 0.1, 11)],
    },
    # الهاء - شكل بيضاوي
    'ه': {
        'path': [(0, 0.5), (0.2, 0.3), (0.5, 0.25), (0.8, 0.3), (1, 0.5), (0.8, 0.7), (0.5, 0.75), (0.2, 0.7), (0, 0.5)],
        'width': 45,
        'height_scale': 0.7,
        'connects': True,
        'entry_y': 0.5,
    },
    # الواو
    'و': {
        'path': [(0, 0.3), (0.3, 0.5), (0.4, 0.7), (0.3, 0.85), (0.15, 0.7), (0.25, 0.5), (0.6, 1.0)],
        'width': 45,
        'height_scale': 1.0,
        'connects': False,
        'entry_y': 0.3,
    },
    # الياء
    'ي': {
        'path': [(0, 0.5), (0.25, 0.7), (0.5, 0.75), (0.75, 0.7), (1, 0.5), (1.05, 0.9)],
        'width': 70,
        'height_scale': 0.8,
        'connects': True,
        'entry_y': 0.5,
        'dots': [(0.4, 1.2, 9), (0.6, 1.2, 9)],
    },
    # الألف المقصورة
    'ى': {
        'path': [(0, 0.5), (0.3, 0.75), (0.7, 0.75), (1, 0.5)],
        'width': 65,
        'height_scale': 0.6,
        'connects': True,
        'entry_y': 0.5,
    },
    # التاء المربوطة
    'ة': {
        'path': [(0, 0.5), (0.2, 0.3), (0.5, 0.25), (0.8, 0.3), (1, 0.5), (0.8, 0.7), (0.5, 0.75), (0.2, 0.7), (0, 0.5)],
        'width': 40,
        'height_scale': 0.6,
        'connects': False,
        'entry_y': 0.5,
        'dots': [(0.45, -0.1, 7), (0.55, -0.1, 7)],
    },
    # الألف مع الهمزة
    'أ': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 30,
        'height_scale': 1.8,
        'connects': False,
        'entry_y': 0.5,
        'dots': [(0.5, -0.2, 9)],
    },
    'إ': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 30,
        'height_scale': 1.8,
        'connects': False,
        'entry_y': 0.5,
        'dots': [(0.5, 1.2, 9)],
    },
    'آ': {
        'path': [(0.5, 0), (0.5, 1)],
        'width': 30,
        'height_scale': 1.8,
        'connects': False,
        'entry_y': 0.5,
    },
}


# ==================== محرك الرسم ====================

class FinalRenderer:
    def __init__(self):
        self.bg = (250, 246, 238)
        self.ink = (10, 6, 3)
        self.pen_angle = math.radians(55)
    
    def smooth(self, pts: List[Tuple], n: int = 18) -> List[Tuple]:
        if len(pts) < 4:
            if len(pts) == 2:
                # إضافة نقاط وسيطة
                p1, p2 = pts
                mid = ((p1[0]+p2[0])/2, (p1[1]+p2[1])/2)
                return [p1, mid, p2]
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
            return 0.6 + p * 4
        elif p < 0.85:
            return 1.0 - (p - 0.1) * 0.1
        else:
            return 0.92 - (p - 0.85) * 4.5
    
    def width(self, dir: float, pres: float, base: float) -> int:
        af = abs(math.sin(dir - self.pen_angle))
        w = base * (0.35 + 0.65 * af) * pres
        return max(4, int(w))
    
    def stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base: float = 15) -> None:
        if len(pts) < 2:
            return
        
        sm = self.smooth(pts, 15) if len(pts) >= 3 else pts
        
        for i in range(len(sm) - 1):
            p1, p2 = sm[i], sm[i+1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            dir = math.atan2(dy, dx)
            
            prog = i / max(1, len(sm) - 1)
            pres = self.pressure(prog)
            w = self.width(dir, pres, base)
            
            draw.line([p1, p2], fill=self.ink, width=w)
            
            if w > 5:
                r = w // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink)
        
        # نهاية الخط
        if len(sm) > 1:
            p = sm[-1]
            r = 3
            draw.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=self.ink)
    
    def dot(self, draw: ImageDraw.Draw, x: float, y: float, s: float) -> None:
        r = s / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink)
    
    def connect_line(self, draw: ImageDraw.Draw, x1: float, y1: float, x2: float, y2: float, w: float = 8) -> None:
        draw.line([(x1, y1), (x2, y2)], fill=self.ink, width=int(w))
    
    def effects(self, img: Image.Image) -> Image.Image:
        blurred = img.filter(ImageFilter.GaussianBlur(0.7))
        return ImageEnhance.Contrast(blurred).enhance(1.2)


# ==================== نظام الكتابة النهائي ====================

class FinalArabicSystem:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/final_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.r = FinalRenderer()
        self.base_height = 50
    
    def render_letter(self, draw: ImageDraw.Draw, letter: str, cx: float, cy: float, scale: float = 1.0) -> Tuple[float, float]:
        """رسم حرف واحد وإرجاع نقطة الخروج"""
        if letter not in LETTER_SHAPES:
            return cx - 30, cy
        
        shape = LETTER_SHAPES[letter]
        width = shape['width'] * scale
        height = self.base_height * shape['height_scale'] * scale
        
        # تحويل المسار
        pts = []
        for px, py in shape['path']:
            x = cx - px * width
            y = cy + (py - 0.5) * height
            pts.append((x, y))
        
        # رسم المسار الرئيسي
        self.r.stroke(draw, pts, 14 * scale)
        
        # رسم المسار الإضافي (مثل عصا الطاء)
        if 'extra' in shape:
            extra_pts = []
            for px, py in shape['extra']:
                x = cx - px * width
                y = cy + (py - 0.5) * height
                extra_pts.append((x, y))
            self.r.stroke(draw, extra_pts, 12 * scale)
        
        # رسم النقاط
        if 'dots' in shape:
            for dx, dy, ds in shape['dots']:
                dot_x = cx - dx * width
                dot_y = cy + (dy - 0.5) * height
                self.r.dot(draw, dot_x, dot_y, ds * scale)
        
        # حساب نقطة الخروج
        exit_x = cx - width - 5 * scale
        exit_y = cy + (shape['entry_y'] - 0.5) * height
        
        return exit_x, exit_y
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة"""
        letters = [c for c in word if c in LETTER_SHAPES]
        n = len(letters)
        
        if n == 0:
            return Image.new('RGB', (200, 150), self.r.bg)
        
        # حساب العرض
        total_width = sum(LETTER_SHAPES[l]['width'] for l in letters) + (n - 1) * 10
        
        if canvas_size is None:
            canvas_size = (max(300, int(total_width) + 120), 200)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 60
        cy = canvas_size[1] // 2
        
        prev_exit_x, prev_exit_y = None, None
        prev_connects = False
        
        for i, letter in enumerate(letters):
            shape = LETTER_SHAPES[letter]
            curr_connects = shape['connects']
            
            # رسم خط الربط
            if prev_connects and letter not in NON_CONNECTING and prev_exit_x is not None:
                entry_y = cy + (shape['entry_y'] - 0.5) * self.base_height * shape['height_scale']
                self.r.connect_line(draw, prev_exit_x, prev_exit_y, cx, entry_y, 7)
            
            # رسم الحرف
            exit_x, exit_y = self.render_letter(draw, letter, cx, cy)
            
            prev_exit_x, prev_exit_y = exit_x, exit_y
            prev_connects = curr_connects and letter not in NON_CONNECTING
            cx = exit_x - 5
        
        return self.r.effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_width = 0
        for word in words:
            letters = [c for c in word if c in LETTER_SHAPES]
            total_width += sum(LETTER_SHAPES[l]['width'] for l in letters) + len(letters) * 8
            total_width += 55
        
        canvas_size = (max(900, int(total_width) + 120), 200)
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        cx = canvas_size[0] - 60
        cy = canvas_size[1] // 2
        scale = 0.9
        
        for word in words:
            letters = [c for c in word if c in LETTER_SHAPES]
            
            prev_exit_x, prev_exit_y = None, None
            prev_connects = False
            
            for letter in letters:
                shape = LETTER_SHAPES[letter]
                curr_connects = shape['connects']
                width = shape['width'] * scale
                height = self.base_height * shape['height_scale'] * scale
                
                # خط الربط
                if prev_connects and letter not in NON_CONNECTING and prev_exit_x is not None:
                    entry_y = cy + (shape['entry_y'] - 0.5) * height
                    self.r.connect_line(draw, prev_exit_x, prev_exit_y, cx, entry_y, 6)
                
                # رسم الحرف
                exit_x, exit_y = self.render_letter(draw, letter, cx, cy, scale)
                
                prev_exit_x, prev_exit_y = exit_x, exit_y
                prev_connects = curr_connects and letter not in NON_CONNECTING
                cx = exit_x - 4
            
            cx -= 45
        
        return self.r.effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي النهائي")
        print("="*60)
        
        # كلمات
        words = ['الله', 'محمد', 'بسم', 'سلام', 'نور', 'حب', 'كتاب', 'علم', 'قلم', 'رسول']
        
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
            'لا اله الا الله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.render_sentence(sentence)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        # شبكة الحروف
        self.create_letters_grid()
        
        print(f"\n✅ تم في: {self.output_dir}")
    
    def create_letters_grid(self) -> None:
        """إنشاء شبكة الحروف"""
        letters = list(LETTER_SHAPES.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        
        cell_w, cell_h = 100, 120
        img = Image.new('RGB', (cols * cell_w, rows * cell_h), self.r.bg)
        draw = ImageDraw.Draw(img)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell_w + cell_w // 2 + 20
            cy = row * cell_h + cell_h // 2
            
            self.render_letter(draw, letter, cx, cy, 0.8)
        
        img = self.r.effects(img)
        img.save(self.output_dir / "letters_grid.png")
        print("✅ شبكة الحروف")


def main():
    system = FinalArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

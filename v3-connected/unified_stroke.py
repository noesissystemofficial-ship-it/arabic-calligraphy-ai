#!/usr/bin/env python3
"""
نظام الخط العربي الموحد
======================
يرسم الكلمة كمسار واحد متصل - كما يفعل الخطاط الحقيقي
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple

# ==================== الحروف غير المتصلة ====================
NON_CONNECTING = {'ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة'}

# ==================== مسارات الحروف كنقاط نسبية ====================
# كل حرف له مسار يبدأ من اليمين وينتهي في نقطة الاتصال اليسرى
# الإحداثيات: (x, y) حيث x من 0 (يمين) إلى 1 (يسار)، y من -1 (أعلى) إلى 1 (أسفل)

LETTER_PATHS = {
    # الألف - خط عمودي
    'ا': {
        'path': [(0.5, -0.8), (0.5, 0.8)],
        'width': 30,
        'entry': (0.5, 0.8),  # نقطة الدخول من اليمين
        'exit': None,  # لا يتصل من اليسار
        'baseline': 0,
    },
    # الباء - قوس مع نقطة تحت
    'ب': {
        'path': [(0, 0), (0.3, 0.3), (0.7, 0.3), (1, 0)],
        'width': 80,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, 0.7, 10)],  # (x, y, size)
    },
    # التاء
    'ت': {
        'path': [(0, 0), (0.3, 0.3), (0.7, 0.3), (1, 0)],
        'width': 80,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.4, -0.5, 8), (0.6, -0.5, 8)],
    },
    # الثاء
    'ث': {
        'path': [(0, 0), (0.3, 0.3), (0.7, 0.3), (1, 0)],
        'width': 80,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, -0.7, 7), (0.35, -0.4, 7), (0.65, -0.4, 7)],
    },
    # الجيم
    'ج': {
        'path': [(0, -0.2), (0.3, 0.2), (0.6, 0.5), (0.4, 0.3), (0.2, -0.1), (0, -0.2)],
        'width': 70,
        'entry': (0, -0.2),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, 0.3, 9)],
    },
    # الحاء
    'ح': {
        'path': [(0, -0.2), (0.3, 0.2), (0.6, 0.5), (0.4, 0.3), (0.2, -0.1), (0, -0.2)],
        'width': 75,
        'entry': (0, -0.2),
        'exit': (1, 0),
        'baseline': 0,
    },
    # الخاء
    'خ': {
        'path': [(0, -0.2), (0.3, 0.2), (0.6, 0.5), (0.4, 0.3), (0.2, -0.1), (0, -0.2)],
        'width': 75,
        'entry': (0, -0.2),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, -0.6, 9)],
    },
    # الدال
    'د': {
        'path': [(0, -0.3), (0.3, 0), (0.6, 0.2), (1, 0.1)],
        'width': 50,
        'entry': (0, -0.3),
        'exit': None,
        'baseline': 0,
    },
    # الذال
    'ذ': {
        'path': [(0, -0.3), (0.3, 0), (0.6, 0.2), (1, 0.1)],
        'width': 50,
        'entry': (0, -0.3),
        'exit': None,
        'baseline': 0,
        'dots': [(0.3, -0.6, 9)],
    },
    # الراء
    'ر': {
        'path': [(0, -0.4), (0.3, 0), (0.5, 0.6)],
        'width': 40,
        'entry': (0, -0.4),
        'exit': None,
        'baseline': 0,
    },
    # الزاي
    'ز': {
        'path': [(0, -0.4), (0.3, 0), (0.5, 0.6)],
        'width': 40,
        'entry': (0, -0.4),
        'exit': None,
        'baseline': 0,
        'dots': [(0.2, -0.7, 9)],
    },
    # السين
    'س': {
        'path': [(0, 0), (0.15, -0.3), (0.25, 0), (0.4, -0.3), (0.55, 0), (0.7, -0.3), (0.85, 0), (1, 0)],
        'width': 100,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
    },
    # الشين
    'ش': {
        'path': [(0, 0), (0.15, -0.3), (0.25, 0), (0.4, -0.3), (0.55, 0), (0.7, -0.3), (0.85, 0), (1, 0)],
        'width': 100,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, -0.7, 7), (0.35, -0.5, 7), (0.65, -0.5, 7)],
    },
    # الصاد
    'ص': {
        'path': [(0, 0), (0.2, -0.2), (0.5, -0.25), (0.8, -0.2), (0.9, 0.1), (1, 0.5)],
        'width': 85,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
    },
    # الضاد
    'ض': {
        'path': [(0, 0), (0.2, -0.2), (0.5, -0.25), (0.8, -0.2), (0.9, 0.1), (1, 0.5)],
        'width': 85,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, -0.6, 9)],
    },
    # الطاء
    'ط': {
        'path': [(0, 0.2), (0.2, -0.1), (0.5, -0.2), (0.8, -0.1), (1, 0.2), (0.5, -0.7)],
        'width': 65,
        'entry': (0, 0.2),
        'exit': (1, 0.2),
        'baseline': 0,
    },
    # الظاء
    'ظ': {
        'path': [(0, 0.2), (0.2, -0.1), (0.5, -0.2), (0.8, -0.1), (1, 0.2), (0.5, -0.7)],
        'width': 65,
        'entry': (0, 0.2),
        'exit': (1, 0.2),
        'baseline': 0,
        'dots': [(0.7, -0.8, 9)],
    },
    # العين
    'ع': {
        'path': [(0, -0.4), (0.3, 0), (0.5, 0.4), (0.4, 0.6), (0.2, 0.4), (0, 0)],
        'width': 60,
        'entry': (0, -0.4),
        'exit': (1, 0),
        'baseline': 0,
    },
    # الغين
    'غ': {
        'path': [(0, -0.4), (0.3, 0), (0.5, 0.4), (0.4, 0.6), (0.2, 0.4), (0, 0)],
        'width': 60,
        'entry': (0, -0.4),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.3, -0.7, 9)],
    },
    # الفاء
    'ف': {
        'path': [(0, 0), (0.2, -0.3), (0.5, -0.35), (0.8, -0.3), (1, 0), (1.1, 0.5)],
        'width': 70,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, -0.7, 9)],
    },
    # القاف
    'ق': {
        'path': [(0, 0), (0.2, -0.4), (0.5, -0.45), (0.8, -0.4), (1, 0), (1.1, 0.7)],
        'width': 70,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.4, -0.75, 8), (0.6, -0.75, 8)],
    },
    # الكاف
    'ك': {
        'path': [(0, 0.4), (0.3, 0), (0.5, -0.3), (0.4, -0.5), (0.2, -0.3)],
        'width': 60,
        'entry': (0, 0.4),
        'exit': (1, 0),
        'baseline': 0,
    },
    # اللام
    'ل': {
        'path': [(0.5, -0.8), (0.5, 0), (0.7, 0.3), (1, 0.4)],
        'width': 40,
        'entry': (0, 0),
        'exit': (1, 0.4),
        'baseline': 0,
    },
    # الميم
    'م': {
        'path': [(0, 0), (0.3, -0.3), (0.7, -0.3), (1, 0), (0.7, 0.3), (0.3, 0.3), (0, 0), (0.5, 0.4)],
        'width': 55,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
    },
    # النون
    'ن': {
        'path': [(0, 0), (0.3, 0.3), (0.7, 0.3), (1, 0)],
        'width': 70,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.5, -0.4, 10)],
    },
    # الهاء
    'ه': {
        'path': [(0, 0), (0.3, -0.2), (0.7, -0.2), (1, 0), (0.7, 0.2), (0.3, 0.2), (0, 0)],
        'width': 45,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
    },
    # الواو
    'و': {
        'path': [(0, -0.3), (0.3, 0), (0.4, 0.3), (0.3, 0.5), (0.1, 0.3), (0.2, 0), (0.6, 0.6)],
        'width': 45,
        'entry': (0, -0.3),
        'exit': None,
        'baseline': 0,
    },
    # الياء
    'ي': {
        'path': [(0, 0), (0.3, 0.3), (0.7, 0.3), (1, 0), (1.1, 0.5)],
        'width': 70,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
        'dots': [(0.4, 0.7, 8), (0.6, 0.7, 8)],
    },
    # الألف المقصورة
    'ى': {
        'path': [(0, 0), (0.3, 0.4), (0.7, 0.4), (1, 0)],
        'width': 65,
        'entry': (0, 0),
        'exit': (1, 0),
        'baseline': 0,
    },
    # التاء المربوطة
    'ة': {
        'path': [(0, 0), (0.3, -0.2), (0.7, -0.2), (1, 0), (0.7, 0.2), (0.3, 0.2), (0, 0)],
        'width': 40,
        'entry': (0, 0),
        'exit': None,
        'baseline': 0,
        'dots': [(0.45, -0.5, 6), (0.55, -0.5, 6)],
    },
    # الهمزة
    'ء': {
        'path': [(0.3, -0.2), (0.7, 0.2)],
        'width': 25,
        'entry': (0.3, -0.2),
        'exit': None,
        'baseline': 0,
    },
    # الألف مع الهمزة فوق
    'أ': {
        'path': [(0.5, -0.8), (0.5, 0.8)],
        'width': 30,
        'entry': (0.5, 0.8),
        'exit': None,
        'baseline': 0,
        'dots': [(0.5, -1.0, 8)],
    },
    # الألف مع الهمزة تحت
    'إ': {
        'path': [(0.5, -0.8), (0.5, 0.8)],
        'width': 30,
        'entry': (0.5, 0.8),
        'exit': None,
        'baseline': 0,
        'dots': [(0.5, 1.0, 8)],
    },
    # الألف مع المدة
    'آ': {
        'path': [(0.5, -0.8), (0.5, 0.8)],
        'width': 30,
        'entry': (0.5, 0.8),
        'exit': None,
        'baseline': 0,
    },
}


# ==================== محرك الرسم ====================

class UnifiedRenderer:
    """محرك رسم موحد"""
    
    def __init__(self):
        self.bg = (252, 248, 240)
        self.ink = (15, 10, 5)
        self.pen_angle = math.radians(50)
    
    def smooth(self, pts: List[Tuple], n: int = 12) -> List[Tuple]:
        """تنعيم Catmull-Rom"""
        if len(pts) < 4:
            # إضافة نقاط وسيطة للمسارات القصيرة
            if len(pts) == 2:
                return pts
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
        if p < 0.08:
            return 0.5 + p * 5
        elif p < 0.8:
            return 0.9 - (p - 0.08) * 0.08
        else:
            return 0.85 - (p - 0.8) * 3.5
    
    def width(self, dir: float, pres: float, base: float) -> int:
        af = abs(math.sin(dir - self.pen_angle))
        w = base * (0.4 + 0.6 * af) * pres
        return max(3, int(w))
    
    def stroke(self, draw: ImageDraw.Draw, pts: List[Tuple], base: float = 12) -> None:
        if len(pts) < 2:
            return
        
        sm = self.smooth(pts, 10) if len(pts) >= 4 else pts
        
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
        blurred = img.filter(ImageFilter.GaussianBlur(0.5))
        return ImageEnhance.Contrast(blurred).enhance(1.15)


# ==================== نظام الكتابة الموحد ====================

class UnifiedArabicSystem:
    """نظام الكتابة العربية الموحد"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/unified_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.r = UnifiedRenderer()
        self.scale_y = 50  # مقياس Y
    
    def build_word_path(self, word: str) -> Tuple[List[Tuple], List[Tuple], int]:
        """بناء مسار الكلمة كاملة"""
        all_points = []
        all_dots = []
        
        x_offset = 0
        letters = list(word)
        
        for i, letter in enumerate(letters):
            if letter == ' ' or letter not in LETTER_PATHS:
                x_offset += 40
                continue
            
            lp = LETTER_PATHS[letter]
            path = lp['path']
            width = lp['width']
            
            # تحويل النقاط
            for px, py in path:
                ax = x_offset + px * width
                ay = py * self.scale_y
                all_points.append((ax, ay))
            
            # إضافة النقاط
            if 'dots' in lp:
                for dx, dy, ds in lp['dots']:
                    all_dots.append((x_offset + dx * width, dy * self.scale_y, ds))
            
            # التحقق من الاتصال
            connects = letter not in NON_CONNECTING
            next_exists = i < len(letters) - 1 and letters[i+1] != ' '
            
            if connects and next_exists:
                # إضافة نقطة اتصال
                if lp['exit']:
                    ex, ey = lp['exit']
                    all_points.append((x_offset + ex * width, ey * self.scale_y))
            
            x_offset += width + 8
        
        return all_points, all_dots, x_offset
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """رسم كلمة"""
        points, dots, total_width = self.build_word_path(word)
        
        if canvas_size is None:
            canvas_size = (max(300, total_width + 100), 200)
        
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        # تحويل النقاط إلى إحداثيات الصورة (عكس الاتجاه للعربية)
        cx = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        actual_points = [(cx - p[0], cy + p[1]) for p in points]
        
        # رسم المسار
        if len(actual_points) >= 2:
            self.r.stroke(draw, actual_points, 12)
        
        # رسم النقاط
        for dx, dy, ds in dots:
            self.r.dot(draw, cx - dx, cy + dy, ds)
        
        return self.r.effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_width = 0
        for word in words:
            _, _, w = self.build_word_path(word)
            total_width += w + 50
        
        canvas_size = (max(800, total_width + 100), 200)
        img = Image.new('RGB', canvas_size, self.r.bg)
        draw = ImageDraw.Draw(img)
        
        x_start = canvas_size[0] - 50
        cy = canvas_size[1] // 2
        
        for word in words:
            points, dots, word_width = self.build_word_path(word)
            
            actual_points = [(x_start - p[0], cy + p[1]) for p in points]
            
            if len(actual_points) >= 2:
                self.r.stroke(draw, actual_points, 10)
            
            for dx, dy, ds in dots:
                self.r.dot(draw, x_start - dx, cy + dy, ds * 0.9)
            
            x_start -= word_width + 50
        
        return self.r.effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي الموحد")
        print("="*60)
        
        # كلمات
        words = ['بسم', 'الله', 'محمد', 'سلام', 'نور', 'حب', 'كتاب', 'علم']
        
        for word in words:
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # جمل
        sentences = [
            'بسم الله',
            'السلام عليكم',
            'محمد رسول الله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.render_sentence(sentence)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        print(f"\n✅ تم في: {self.output_dir}")


def main():
    system = UnifiedArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

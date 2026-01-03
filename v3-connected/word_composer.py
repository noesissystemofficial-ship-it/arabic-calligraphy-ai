#!/usr/bin/env python3
"""
نظام تركيب الكلمات العربية المتقدم
==================================
يحل مشكلة تداخل الحروف ويربطها بشكل صحيح
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
import json
import re
from typing import List, Dict, Tuple, Optional

# ==================== تعريفات الحروف المحسّنة ====================

# معاملات كل حرف: العرض، الارتفاع، هل يتصل من اليمين، هل يتصل من اليسار
LETTER_METRICS = {
    'ا': {'width': 30, 'height': 120, 'connect_right': False, 'connect_left': False, 'baseline_offset': 0},
    'ب': {'width': 100, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ت': {'width': 100, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ث': {'width': 100, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ج': {'width': 80, 'height': 70, 'connect_right': True, 'connect_left': True, 'baseline_offset': 20},
    'ح': {'width': 100, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 10},
    'خ': {'width': 100, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 10},
    'د': {'width': 50, 'height': 50, 'connect_right': False, 'connect_left': True, 'baseline_offset': 0},
    'ذ': {'width': 50, 'height': 50, 'connect_right': False, 'connect_left': True, 'baseline_offset': 0},
    'ر': {'width': 40, 'height': 60, 'connect_right': False, 'connect_left': True, 'baseline_offset': 20},
    'ز': {'width': 40, 'height': 60, 'connect_right': False, 'connect_left': True, 'baseline_offset': 20},
    'س': {'width': 120, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ش': {'width': 120, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ص': {'width': 100, 'height': 50, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ض': {'width': 100, 'height': 50, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ط': {'width': 70, 'height': 80, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ظ': {'width': 70, 'height': 80, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ع': {'width': 70, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 10},
    'غ': {'width': 70, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 10},
    'ف': {'width': 80, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ق': {'width': 80, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ك': {'width': 70, 'height': 70, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ل': {'width': 40, 'height': 120, 'connect_right': True, 'connect_left': True, 'baseline_offset': -30},
    'م': {'width': 60, 'height': 60, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ن': {'width': 80, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ه': {'width': 50, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'و': {'width': 50, 'height': 60, 'connect_right': False, 'connect_left': True, 'baseline_offset': 10},
    'ي': {'width': 80, 'height': 50, 'connect_right': True, 'connect_left': True, 'baseline_offset': 10},
    'ى': {'width': 80, 'height': 40, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0},
    'ة': {'width': 50, 'height': 40, 'connect_right': False, 'connect_left': True, 'baseline_offset': 0},
    'ء': {'width': 30, 'height': 30, 'connect_right': False, 'connect_left': False, 'baseline_offset': -20},
    'أ': {'width': 30, 'height': 120, 'connect_right': False, 'connect_left': False, 'baseline_offset': 0},
    'إ': {'width': 30, 'height': 120, 'connect_right': False, 'connect_left': False, 'baseline_offset': 0},
    'آ': {'width': 30, 'height': 120, 'connect_right': False, 'connect_left': False, 'baseline_offset': 0},
    'ؤ': {'width': 50, 'height': 60, 'connect_right': False, 'connect_left': True, 'baseline_offset': 10},
    'ئ': {'width': 80, 'height': 50, 'connect_right': True, 'connect_left': True, 'baseline_offset': 10},
}

# قوالب الحروف المبسطة (نقاط نسبية)
LETTER_TEMPLATES = {
    'ا': [(0, -0.5), (0, 0.5)],
    'ل': [(0, -0.5), (-0.2, 0), (0, 0.3), (0.3, 0.5)],
    'م': [(0.3, 0), (0, -0.3), (-0.3, 0), (0, 0.3), (0.3, 0), (0.5, 0.2)],
    'ح': [(0.4, -0.2), (0, 0), (-0.3, 0.3), (-0.4, 0.2), (-0.2, -0.1), (0.2, -0.2)],
    'د': [(0.3, -0.3), (0, 0), (-0.3, 0.2)],
    'ع': [(0.2, -0.3), (-0.1, -0.1), (-0.3, 0.2), (-0.2, 0.4), (0.1, 0.2), (0.3, -0.1)],
    'س': [(0.5, 0), (0.3, -0.3), (0.2, 0), (0, -0.3), (-0.1, 0), (-0.3, -0.3), (-0.4, 0), (-0.5, 0.3)],
    'ر': [(0.2, -0.3), (0, 0), (-0.2, 0.4)],
    'و': [(0.2, -0.3), (0, -0.2), (-0.2, 0), (-0.1, 0.3), (0.1, 0.2), (0.2, -0.1), (-0.3, 0.4)],
    'ه': [(0.2, 0), (0, -0.2), (-0.2, 0), (0, 0.2), (0.2, 0)],
    'ب': [(0.4, 0), (0.2, 0.15), (0, 0.2), (-0.2, 0.15), (-0.4, 0), (-0.5, 0.3)],
    'ت': [(0.4, 0), (0.2, 0.15), (0, 0.2), (-0.2, 0.15), (-0.4, 0), (-0.5, 0.3)],
    'ن': [(0.3, 0), (0.15, 0.2), (0, 0.25), (-0.15, 0.2), (-0.3, 0), (-0.4, 0.25)],
    'ي': [(0.3, 0), (0.15, 0.15), (0, 0.2), (-0.15, 0.15), (-0.3, 0), (-0.4, 0.3)],
    'ى': [(0.3, 0), (0.1, 0.2), (-0.1, 0.25), (-0.3, 0.1), (-0.4, 0.3)],
    'ف': [(0.3, 0), (0.1, -0.3), (-0.1, -0.3), (-0.3, 0), (-0.4, 0.3)],
    'ق': [(0.3, 0), (0.1, -0.3), (-0.1, -0.3), (-0.3, 0), (-0.4, 0.4)],
    'ك': [(0.3, 0.3), (0.1, 0), (-0.1, -0.3), (0, -0.4), (0.2, -0.2)],
    'ج': [(0.3, -0.2), (0, 0.1), (-0.2, 0.3), (-0.3, 0.2), (-0.1, -0.1), (0.2, -0.2)],
    'خ': [(0.3, -0.2), (0, 0.1), (-0.2, 0.3), (-0.3, 0.2), (-0.1, -0.1), (0.2, -0.2)],
}

# النقاط لكل حرف
LETTER_DOTS = {
    'ب': [{'x': 0, 'y': 0.5, 'size': 8}],
    'ت': [{'x': -0.1, 'y': -0.4, 'size': 6}, {'x': 0.1, 'y': -0.4, 'size': 6}],
    'ث': [{'x': 0, 'y': -0.5, 'size': 6}, {'x': -0.12, 'y': -0.35, 'size': 6}, {'x': 0.12, 'y': -0.35, 'size': 6}],
    'ج': [{'x': 0, 'y': 0.15, 'size': 7}],
    'خ': [{'x': 0, 'y': -0.5, 'size': 7}],
    'ذ': [{'x': 0.1, 'y': -0.5, 'size': 7}],
    'ز': [{'x': 0.1, 'y': -0.5, 'size': 7}],
    'ش': [{'x': 0, 'y': -0.6, 'size': 6}, {'x': -0.15, 'y': -0.45, 'size': 6}, {'x': 0.15, 'y': -0.45, 'size': 6}],
    'ض': [{'x': 0.1, 'y': -0.5, 'size': 7}],
    'ظ': [{'x': 0.15, 'y': -0.6, 'size': 7}],
    'غ': [{'x': 0, 'y': -0.5, 'size': 7}],
    'ف': [{'x': 0, 'y': -0.5, 'size': 7}],
    'ق': [{'x': -0.1, 'y': -0.5, 'size': 6}, {'x': 0.1, 'y': -0.5, 'size': 6}],
    'ن': [{'x': 0, 'y': -0.4, 'size': 8}],
    'ي': [{'x': -0.1, 'y': 0.5, 'size': 6}, {'x': 0.1, 'y': 0.5, 'size': 6}],
}


# ==================== محرك الرسم ====================

class CalligraphyRenderer:
    """محرك رسم الخط العربي"""
    
    def __init__(self):
        self.bg_color = (252, 248, 240)
        self.ink_color = (15, 15, 15)
        self.pen_angle = math.radians(45)
        
    def catmull_rom(self, points: List[Tuple[float, float]], segments: int = 10) -> List[Tuple[float, float]]:
        """تنعيم المنحنى"""
        if len(points) < 4:
            return points
        
        result = []
        extended = [points[0]] + list(points) + [points[-1]]
        
        for i in range(1, len(extended) - 2):
            p0, p1, p2, p3 = extended[i-1], extended[i], extended[i+1], extended[i+2]
            
            for t in np.linspace(0, 1, segments, endpoint=False):
                t2, t3 = t * t, t * t * t
                x = 0.5 * (2*p1[0] + (-p0[0] + p2[0])*t + (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0])*t2 + (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0])*t3)
                y = 0.5 * (2*p1[1] + (-p0[1] + p2[1])*t + (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1])*t2 + (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1])*t3)
                result.append((x, y))
        
        result.append(extended[-2])
        return result
    
    def get_pressure(self, progress: float) -> float:
        """منحنى الضغط"""
        if progress < 0.15:
            return 0.6 + progress * 2.5
        elif progress < 0.75:
            return 0.95 - (progress - 0.15) * 0.1
        else:
            return 0.85 - (progress - 0.75) * 2.5
    
    def get_width(self, direction: float, pressure: float, base_width: float) -> int:
        """حساب سمك الخط"""
        angle_factor = abs(math.sin(direction - self.pen_angle))
        width = base_width * (0.5 + 0.5 * angle_factor) * pressure
        return max(2, int(width))
    
    def draw_stroke(self, draw: ImageDraw.Draw, points: List[Tuple[float, float]], 
                   base_width: float = 8) -> None:
        """رسم ضربة"""
        if len(points) < 2:
            return
        
        smoothed = self.catmull_rom(points, 8) if len(points) >= 4 else points
        
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i + 1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            progress = i / max(1, len(smoothed) - 1)
            pressure = self.get_pressure(progress)
            width = self.get_width(direction, pressure, base_width)
            
            draw.line([p1, p2], fill=self.ink_color, width=width)
            
            if width > 3:
                r = width // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink_color)
    
    def draw_dot(self, draw: ImageDraw.Draw, x: float, y: float, size: float) -> None:
        """رسم نقطة"""
        r = size / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink_color)
    
    def draw_connection(self, draw: ImageDraw.Draw, x1: float, y1: float, 
                       x2: float, y2: float, width: float = 5) -> None:
        """رسم خط ربط بين حرفين"""
        draw.line([(x1, y1), (x2, y2)], fill=self.ink_color, width=int(width))


# ==================== مركّب الكلمات ====================

class WordComposer:
    """مركّب الكلمات العربية"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/composed_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.renderer = CalligraphyRenderer()
        
    def get_letter_metrics(self, letter: str) -> dict:
        """الحصول على أبعاد الحرف"""
        return LETTER_METRICS.get(letter, {'width': 50, 'height': 50, 'connect_right': True, 'connect_left': True, 'baseline_offset': 0})
    
    def get_letter_template(self, letter: str) -> List[Tuple[float, float]]:
        """الحصول على قالب الحرف"""
        # البحث عن الحرف الأساسي (بدون تشكيل)
        base_letter = letter
        if letter in ['أ', 'إ', 'آ']:
            base_letter = 'ا'
        elif letter == 'ؤ':
            base_letter = 'و'
        elif letter == 'ئ':
            base_letter = 'ي'
        elif letter == 'ة':
            base_letter = 'ه'
        
        return LETTER_TEMPLATES.get(base_letter, [(0, 0)])
    
    def compose_word(self, word: str, canvas_size: Tuple[int, int] = None) -> Image.Image:
        """تركيب كلمة كاملة"""
        # حساب العرض الكلي
        total_width = sum(self.get_letter_metrics(c).get('width', 50) for c in word if c != ' ')
        total_width += len(word) * 10  # مسافات
        
        if canvas_size is None:
            canvas_size = (max(400, total_width + 100), 300)
        
        img = Image.new('RGB', canvas_size, self.renderer.bg_color)
        draw = ImageDraw.Draw(img)
        
        baseline_y = canvas_size[1] // 2
        x = canvas_size[0] - 50  # نبدأ من اليمين
        
        prev_letter = None
        prev_x = None
        
        for i, letter in enumerate(word):
            if letter == ' ':
                x -= 40
                prev_letter = None
                continue
            
            metrics = self.get_letter_metrics(letter)
            template = self.get_letter_template(letter)
            
            w = metrics['width']
            h = metrics['height']
            offset_y = metrics['baseline_offset']
            
            # مركز الحرف
            cx = x - w // 2
            cy = baseline_y + offset_y
            
            # تحويل القالب إلى نقاط فعلية
            points = [(cx + p[0] * w, cy + p[1] * h) for p in template]
            
            # رسم خط الربط من الحرف السابق
            if prev_letter and prev_x:
                prev_metrics = self.get_letter_metrics(prev_letter)
                if prev_metrics['connect_left'] and metrics['connect_right']:
                    # رسم خط ربط
                    connect_y = baseline_y
                    self.renderer.draw_connection(draw, prev_x - prev_metrics['width']//2, connect_y, cx + w//2, connect_y, 5)
            
            # رسم الحرف
            self.renderer.draw_stroke(draw, points, base_width=8)
            
            # رسم النقاط
            if letter in LETTER_DOTS:
                for dot in LETTER_DOTS[letter]:
                    dx = cx + dot['x'] * w
                    dy = cy + dot['y'] * h
                    self.renderer.draw_dot(draw, dx, dy, dot['size'])
            
            # حفظ للحرف التالي
            prev_letter = letter
            prev_x = cx
            
            # تحريك للحرف التالي
            x -= w + 15
        
        return img
    
    def compose_sentence(self, sentence: str) -> Image.Image:
        """تركيب جملة كاملة"""
        words = sentence.split()
        
        # حساب العرض الكلي
        total_width = 0
        for word in words:
            total_width += sum(self.get_letter_metrics(c).get('width', 50) for c in word)
            total_width += len(word) * 15 + 50  # مسافات بين الحروف والكلمات
        
        canvas_size = (max(800, total_width + 100), 300)
        img = Image.new('RGB', canvas_size, self.renderer.bg_color)
        draw = ImageDraw.Draw(img)
        
        baseline_y = canvas_size[1] // 2
        x = canvas_size[0] - 50
        
        for word in words:
            for letter in word:
                metrics = self.get_letter_metrics(letter)
                template = self.get_letter_template(letter)
                
                w = metrics['width']
                h = metrics['height']
                offset_y = metrics['baseline_offset']
                
                cx = x - w // 2
                cy = baseline_y + offset_y
                
                points = [(cx + p[0] * w, cy + p[1] * h) for p in template]
                self.renderer.draw_stroke(draw, points, base_width=7)
                
                if letter in LETTER_DOTS:
                    for dot in LETTER_DOTS[letter]:
                        dx = cx + dot['x'] * w
                        dy = cy + dot['y'] * h
                        self.renderer.draw_dot(draw, dx, dy, dot['size'])
                
                x -= w + 12
            
            x -= 40  # مسافة بين الكلمات
        
        return img
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 إنشاء عرض الكلمات المركبة")
        print("="*60)
        
        # 1. كلمات تجريبية
        words = ['بسم', 'الله', 'محمد', 'سلام', 'كتاب', 'نور', 'حب']
        
        for word in words:
            img = self.compose_word(word)
            path = self.output_dir / f"word_{word}.png"
            img.save(path)
            print(f"✅ كلمة '{word}': {path}")
        
        # 2. جمل
        sentences = [
            'بسم الله',
            'السلام عليكم',
            'الحمد لله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.compose_sentence(sentence)
            path = self.output_dir / f"sentence_{i+1}.png"
            img.save(path)
            print(f"✅ جملة: '{sentence}'")
        
        # 3. شبكة الحروف
        letters = list(LETTER_TEMPLATES.keys())
        cols = 6
        rows = (len(letters) + cols - 1) // cols
        cell_size = 100
        
        grid = Image.new('RGB', (cell_size * cols, cell_size * rows), self.renderer.bg_color)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell_size + cell_size // 2
            cy = row * cell_size + cell_size // 2
            
            template = LETTER_TEMPLATES[letter]
            metrics = LETTER_METRICS.get(letter, {'width': 60, 'height': 60})
            w, h = metrics['width'] * 0.7, metrics['height'] * 0.7
            
            points = [(cx + p[0] * w, cy + p[1] * h) for p in template]
            
            draw = ImageDraw.Draw(grid)
            self.renderer.draw_stroke(draw, points, base_width=6)
            
            if letter in LETTER_DOTS:
                for dot in LETTER_DOTS[letter]:
                    dx = cx + dot['x'] * w
                    dy = cy + dot['y'] * h
                    self.renderer.draw_dot(draw, dx, dy, dot['size'] * 0.8)
        
        grid.save(self.output_dir / "all_letters_grid.png")
        print(f"✅ شبكة الحروف: {self.output_dir / 'all_letters_grid.png'}")
        
        print("\n" + "="*60)
        print(f"✅ تم إنشاء العرض في: {self.output_dir}")
        print("="*60)


# ==================== التشغيل ====================

def main():
    print("="*70)
    print("🤖 نظام تركيب الكلمات العربية المتقدم")
    print("="*70)
    
    composer = WordComposer()
    composer.create_showcase()


if __name__ == "__main__":
    main()

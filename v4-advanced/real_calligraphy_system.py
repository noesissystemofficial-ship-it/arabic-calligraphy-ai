#!/usr/bin/env python3
"""
نظام الخط العربي الحقيقي - يستخدم مسارات SVG من Calliar
=======================================================
هذا النظام يتعلم من بيانات خطاطين حقيقيين!
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
import json
import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

# ==================== محلل مسارات SVG ====================

class SVGPathParser:
    """تحليل مسارات SVG إلى نقاط"""
    
    def __init__(self):
        self.commands = re.compile(r'([MmLlHhVvCcSsQqTtAaZz])')
        self.numbers = re.compile(r'[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?')
    
    def parse(self, path_string: str) -> List[Tuple[float, float]]:
        """تحويل مسار SVG إلى قائمة نقاط"""
        if not path_string:
            return []
        
        points = []
        current_x, current_y = 0, 0
        
        # تقسيم المسار إلى أوامر
        tokens = self.commands.split(path_string)
        tokens = [t.strip() for t in tokens if t.strip()]
        
        i = 0
        while i < len(tokens):
            cmd = tokens[i] if tokens[i].isalpha() else None
            
            if cmd:
                i += 1
                if i >= len(tokens):
                    break
                args_str = tokens[i]
            else:
                args_str = tokens[i]
                cmd = 'L'  # افتراضي
            
            args = [float(x) for x in self.numbers.findall(args_str)]
            
            if cmd == 'M':  # Move to (absolute)
                if len(args) >= 2:
                    current_x, current_y = args[0], args[1]
                    points.append((current_x, current_y))
                    # باقي الأزواج تعامل كـ L
                    for j in range(2, len(args) - 1, 2):
                        current_x, current_y = args[j], args[j+1]
                        points.append((current_x, current_y))
            
            elif cmd == 'm':  # Move to (relative)
                if len(args) >= 2:
                    current_x += args[0]
                    current_y += args[1]
                    points.append((current_x, current_y))
            
            elif cmd == 'L':  # Line to (absolute)
                for j in range(0, len(args) - 1, 2):
                    current_x, current_y = args[j], args[j+1]
                    points.append((current_x, current_y))
            
            elif cmd == 'l':  # Line to (relative)
                for j in range(0, len(args) - 1, 2):
                    current_x += args[j]
                    current_y += args[j+1]
                    points.append((current_x, current_y))
            
            elif cmd == 'H':  # Horizontal line (absolute)
                for x in args:
                    current_x = x
                    points.append((current_x, current_y))
            
            elif cmd == 'h':  # Horizontal line (relative)
                for dx in args:
                    current_x += dx
                    points.append((current_x, current_y))
            
            elif cmd == 'V':  # Vertical line (absolute)
                for y in args:
                    current_y = y
                    points.append((current_x, current_y))
            
            elif cmd == 'v':  # Vertical line (relative)
                for dy in args:
                    current_y += dy
                    points.append((current_x, current_y))
            
            elif cmd == 'C':  # Cubic Bezier (absolute)
                for j in range(0, len(args) - 5, 6):
                    # نقاط التحكم
                    cp1 = (args[j], args[j+1])
                    cp2 = (args[j+2], args[j+3])
                    end = (args[j+4], args[j+5])
                    
                    # توليد نقاط على المنحنى
                    bezier_points = self._cubic_bezier(
                        (current_x, current_y), cp1, cp2, end, 10
                    )
                    points.extend(bezier_points)
                    current_x, current_y = end
            
            elif cmd == 'c':  # Cubic Bezier (relative)
                for j in range(0, len(args) - 5, 6):
                    cp1 = (current_x + args[j], current_y + args[j+1])
                    cp2 = (current_x + args[j+2], current_y + args[j+3])
                    end = (current_x + args[j+4], current_y + args[j+5])
                    
                    bezier_points = self._cubic_bezier(
                        (current_x, current_y), cp1, cp2, end, 10
                    )
                    points.extend(bezier_points)
                    current_x, current_y = end
            
            elif cmd in ['Z', 'z']:  # Close path
                if points:
                    points.append(points[0])
            
            i += 1
        
        return points
    
    def _cubic_bezier(self, p0: Tuple, p1: Tuple, p2: Tuple, p3: Tuple, 
                     segments: int) -> List[Tuple[float, float]]:
        """حساب نقاط على منحنى Bezier التكعيبي"""
        points = []
        for i in range(segments + 1):
            t = i / segments
            t2 = t * t
            t3 = t2 * t
            mt = 1 - t
            mt2 = mt * mt
            mt3 = mt2 * mt
            
            x = mt3 * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t3 * p3[0]
            y = mt3 * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t3 * p3[1]
            points.append((x, y))
        
        return points


# ==================== محرك الرسم الاحترافي ====================

class ProfessionalRenderer:
    """محرك رسم احترافي مع تأثيرات الخط العربي"""
    
    def __init__(self, canvas_size=(600, 400)):
        self.canvas_size = canvas_size
        self.bg_color = (252, 248, 240)  # لون ورق عتيق
        self.ink_color = (15, 15, 15)
        self.pen_angle = math.radians(45)
        self.parser = SVGPathParser()
        
    def normalize_points(self, points: List[Tuple[float, float]], 
                        target_height: float = 150,
                        center: Tuple[float, float] = None) -> List[Tuple[float, float]]:
        """تطبيع النقاط لتناسب الحجم المطلوب"""
        if not points:
            return []
        
        # حساب الحدود
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        width = max_x - min_x
        height = max_y - min_y
        
        if height == 0:
            height = 1
        if width == 0:
            width = 1
        
        # حساب مقياس التحجيم
        scale = target_height / height
        
        # المركز المستهدف
        if center is None:
            center = (self.canvas_size[0] / 2, self.canvas_size[1] / 2)
        
        # تطبيع النقاط
        normalized = []
        for x, y in points:
            nx = (x - min_x - width/2) * scale + center[0]
            ny = (y - min_y - height/2) * scale + center[1]
            normalized.append((nx, ny))
        
        return normalized
    
    def catmull_rom_smooth(self, points: List[Tuple[float, float]], 
                          segments: int = 8) -> List[Tuple[float, float]]:
        """تنعيم بـ Catmull-Rom"""
        if len(points) < 4:
            return points
        
        result = []
        extended = [points[0]] + list(points) + [points[-1]]
        
        for i in range(1, len(extended) - 2):
            p0, p1, p2, p3 = extended[i-1], extended[i], extended[i+1], extended[i+2]
            
            for t in np.linspace(0, 1, segments, endpoint=False):
                t2, t3 = t * t, t * t * t
                x = 0.5 * (2*p1[0] + (-p0[0] + p2[0])*t + 
                          (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0])*t2 +
                          (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0])*t3)
                y = 0.5 * (2*p1[1] + (-p0[1] + p2[1])*t +
                          (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1])*t2 +
                          (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1])*t3)
                result.append((x, y))
        
        result.append(extended[-2])
        return result
    
    def get_pressure(self, progress: float) -> float:
        """منحنى ضغط طبيعي"""
        if progress < 0.1:
            return 0.5 + progress * 4
        elif progress < 0.8:
            return 0.9 - (progress - 0.1) * 0.15
        else:
            return 0.8 - (progress - 0.8) * 3
    
    def get_width(self, direction: float, pressure: float, base_width: float) -> int:
        """حساب سمك الخط بناءً على الاتجاه والضغط"""
        angle_factor = abs(math.sin(direction - self.pen_angle))
        width = base_width * (0.5 + 0.5 * angle_factor) * pressure
        return max(2, int(width))
    
    def render_stroke(self, draw: ImageDraw.Draw, points: List[Tuple[float, float]],
                     base_width: float = 8) -> None:
        """رسم ضربة بتأثير القلم العربي"""
        if len(points) < 2:
            return
        
        # تنعيم
        smoothed = self.catmull_rom_smooth(points, 6) if len(points) >= 4 else points
        
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i + 1]
            
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            progress = i / max(1, len(smoothed) - 1)
            pressure = self.get_pressure(progress)
            width = self.get_width(direction, pressure, base_width)
            
            draw.line([p1, p2], fill=self.ink_color, width=width)
            
            # دوائر للتنعيم
            if width > 3:
                r = width // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink_color)
    
    def render_dot(self, draw: ImageDraw.Draw, x: float, y: float, size: float = 12) -> None:
        """رسم نقطة"""
        r = size / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink_color)
    
    def apply_ink_effect(self, img: Image.Image) -> Image.Image:
        """تطبيق تأثير انتشار الحبر"""
        # تمويه خفيف
        blurred = img.filter(ImageFilter.GaussianBlur(0.5))
        
        # تحسين التباين
        enhancer = ImageEnhance.Contrast(blurred)
        enhanced = enhancer.enhance(1.2)
        
        return enhanced
    
    def render_from_svg(self, svg_path: str, target_height: float = 150,
                       center: Tuple[float, float] = None) -> Image.Image:
        """رسم من مسار SVG"""
        img = Image.new('RGB', self.canvas_size, self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # تحليل المسار
        points = self.parser.parse(svg_path)
        
        if not points:
            return img
        
        # تطبيع
        normalized = self.normalize_points(points, target_height, center)
        
        # رسم
        self.render_stroke(draw, normalized, base_width=10)
        
        # تأثيرات
        img = self.apply_ink_effect(img)
        
        return img


# ==================== نظام التعلم من البيانات الحقيقية ====================

class RealCalligraphyLearner:
    """نظام يتعلم من مسارات الخطاطين الحقيقيين"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/real_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.renderer = ProfessionalRenderer()
        self.parser = SVGPathParser()
        
        # تحميل مسارات الحروف
        self.letter_paths = self._load_letter_paths()
        
        # المعرفة المتعلمة
        self.learned_templates = {}
        
    def _load_letter_paths(self) -> Dict[str, List[str]]:
        """تحميل مسارات الحروف من الملف"""
        path = Path("/home/ubuntu/arabic-learner-bot/letter_svg_paths.json")
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def learn_letter(self, letter: str) -> bool:
        """تعلم حرف من البيانات الحقيقية"""
        if letter not in self.letter_paths:
            print(f"❌ لا توجد بيانات للحرف '{letter}'")
            return False
        
        paths = self.letter_paths[letter]
        print(f"🎓 تعلم الحرف '{letter}' من {len(paths)} عينة حقيقية")
        
        # تحليل جميع المسارات
        all_points = []
        for svg_path in paths:
            points = self.parser.parse(svg_path)
            if points:
                all_points.append(points)
        
        if not all_points:
            return False
        
        # اختيار أفضل عينة (الأطول عادةً أكثر تفصيلاً)
        best_path = max(all_points, key=len)
        
        # حفظ القالب المتعلم
        self.learned_templates[letter] = {
            'points': best_path,
            'samples_count': len(paths),
        }
        
        # رسم الحرف المتعلم
        img = self.renderer.render_from_svg(paths[0], target_height=180)
        img.save(self.output_dir / f"learned_{letter}.png")
        
        print(f"   ✅ تم تعلم الحرف '{letter}' ({len(best_path)} نقطة)")
        return True
    
    def learn_all_available(self) -> None:
        """تعلم جميع الحروف المتاحة"""
        print("\n" + "="*60)
        print("🎓 بدء التعلم من بيانات Calliar الحقيقية")
        print("="*60)
        
        arabic_letters = ['ا', 'ل', 'م', 'ح', 'ع', 'س', 'ر', 'د', 'و', 'ه', 'ى', 'ں', 'ٮ']
        
        for letter in arabic_letters:
            if letter in self.letter_paths:
                self.learn_letter(letter)
        
        print(f"\n✅ تم تعلم {len(self.learned_templates)} حرف")
    
    def render_letter(self, letter: str, center: Tuple[float, float] = None,
                     scale: float = 1.0) -> Optional[Image.Image]:
        """رسم حرف متعلم"""
        if letter not in self.letter_paths:
            return None
        
        # استخدام أول مسار متاح
        svg_path = self.letter_paths[letter][0]
        
        return self.renderer.render_from_svg(
            svg_path, 
            target_height=150 * scale,
            center=center
        )
    
    def render_word(self, word: str) -> Image.Image:
        """رسم كلمة"""
        canvas_width = 100 + len(word) * 80
        img = Image.new('RGB', (canvas_width, 300), self.renderer.bg_color)
        
        x = canvas_width - 80
        
        for letter in word:
            if letter == ' ':
                x -= 50
                continue
            
            if letter in self.letter_paths:
                letter_img = self.render_letter(letter, center=(200, 150), scale=0.8)
                if letter_img:
                    # استخراج الحرف ولصقه
                    # تبسيط: رسم مباشر على الصورة الرئيسية
                    svg_path = self.letter_paths[letter][0]
                    points = self.parser.parse(svg_path)
                    if points:
                        normalized = self.renderer.normalize_points(points, 120, (x, 150))
                        draw = ImageDraw.Draw(img)
                        self.renderer.render_stroke(draw, normalized, base_width=8)
            
            x -= 70
        
        return img
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 إنشاء العرض الشامل")
        print("="*60)
        
        # 1. شبكة الحروف المتعلمة
        available_letters = [l for l in self.letter_paths.keys() if len(l) == 1 and ord(l) > 1500]
        
        cols = 5
        rows = (len(available_letters) + cols - 1) // cols
        cell_size = 150
        
        grid = Image.new('RGB', (cell_size * cols, cell_size * rows), self.renderer.bg_color)
        
        for i, letter in enumerate(available_letters):
            row, col = i // cols, i % cols
            center = (col * cell_size + cell_size // 2, row * cell_size + cell_size // 2)
            
            if letter in self.letter_paths:
                svg_path = self.letter_paths[letter][0]
                points = self.parser.parse(svg_path)
                if points:
                    normalized = self.renderer.normalize_points(points, 100, center)
                    draw = ImageDraw.Draw(grid)
                    self.renderer.render_stroke(draw, normalized, base_width=7)
        
        grid.save(self.output_dir / "all_real_letters.png")
        print(f"✅ شبكة الحروف: {self.output_dir / 'all_real_letters.png'}")
        
        # 2. عينات فردية بجودة عالية
        for letter in ['ا', 'ل', 'م', 'ح', 'س']:
            if letter in self.letter_paths:
                img = Image.new('RGB', (400, 400), self.renderer.bg_color)
                svg_path = self.letter_paths[letter][0]
                points = self.parser.parse(svg_path)
                if points:
                    normalized = self.renderer.normalize_points(points, 250, (200, 200))
                    draw = ImageDraw.Draw(img)
                    self.renderer.render_stroke(draw, normalized, base_width=12)
                    img = self.renderer.apply_ink_effect(img)
                    img.save(self.output_dir / f"hq_{letter}.png")
                    print(f"✅ حرف عالي الجودة: {letter}")
        
        # 3. كلمات تجريبية
        test_words = ['الحمد', 'سلام', 'محمد']
        for word in test_words:
            img = self.render_word(word)
            img = self.renderer.apply_ink_effect(img)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ كلمة: {word}")
        
        print("\n" + "="*60)
        print(f"✅ تم إنشاء العرض في: {self.output_dir}")
        print("="*60)


# ==================== التشغيل ====================

def main():
    print("="*70)
    print("🤖 نظام الخط العربي الحقيقي")
    print("   يتعلم من مسارات خطاطين حقيقيين (Calliar Dataset)")
    print("="*70)
    
    learner = RealCalligraphyLearner()
    
    # تعلم الحروف المتاحة
    learner.learn_all_available()
    
    # إنشاء العرض
    learner.create_showcase()


if __name__ == "__main__":
    main()

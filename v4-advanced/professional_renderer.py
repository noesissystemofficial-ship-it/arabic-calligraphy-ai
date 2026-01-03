#!/usr/bin/env python3
"""
محرك الرسم الاحترافي للخط العربي
يتضمن: Bezier Curves متقدمة + تأثيرات الحبر + محاكاة القلم
الهدف: جودة تنافس Nano Banana Pro
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
# scipy not needed - using pure numpy
import json

class ProfessionalBezierEngine:
    """محرك Bezier الاحترافي"""
    
    @staticmethod
    def quadratic_bezier(p0, p1, p2, t):
        """منحنى Bezier تربيعي"""
        mt = 1 - t
        return (
            mt*mt*p0[0] + 2*mt*t*p1[0] + t*t*p2[0],
            mt*mt*p0[1] + 2*mt*t*p1[1] + t*t*p2[1]
        )
    
    @staticmethod
    def cubic_bezier(p0, p1, p2, p3, t):
        """منحنى Bezier تكعيبي"""
        mt = 1 - t
        mt2 = mt * mt
        mt3 = mt2 * mt
        t2 = t * t
        t3 = t2 * t
        
        return (
            mt3*p0[0] + 3*mt2*t*p1[0] + 3*mt*t2*p2[0] + t3*p3[0],
            mt3*p0[1] + 3*mt2*t*p1[1] + 3*mt*t2*p2[1] + t3*p3[1]
        )
    
    @staticmethod
    def catmull_rom_spline(points, num_points_per_segment=20):
        """منحنى Catmull-Rom للتنعيم الطبيعي"""
        if len(points) < 4:
            return points
            
        result = []
        
        # إضافة نقاط وهمية
        extended = [points[0]] + list(points) + [points[-1]]
        
        for i in range(1, len(extended) - 2):
            p0, p1, p2, p3 = extended[i-1], extended[i], extended[i+1], extended[i+2]
            
            for t in np.linspace(0, 1, num_points_per_segment, endpoint=False):
                t2 = t * t
                t3 = t2 * t
                
                x = 0.5 * (
                    2*p1[0] +
                    (-p0[0] + p2[0]) * t +
                    (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2 +
                    (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3
                )
                
                y = 0.5 * (
                    2*p1[1] +
                    (-p0[1] + p2[1]) * t +
                    (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2 +
                    (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3
                )
                
                result.append((x, y))
                
        result.append(extended[-2])
        return result


class CalligraphyPenSimulator:
    """محاكي قلم الخط العربي"""
    
    def __init__(self, base_width=4, angle=45):
        self.base_width = base_width
        self.pen_angle = math.radians(angle)  # زاوية القلم
        self.pressure_sensitivity = 0.6
        
    def calculate_width(self, direction, pressure=1.0):
        """حساب سمك الخط بناءً على اتجاه الحركة وزاوية القلم"""
        # الفرق بين اتجاه الحركة وزاوية القلم
        angle_diff = abs(direction - self.pen_angle)
        
        # السمك يتغير بناءً على الزاوية
        # أقصى سمك عندما تكون الحركة عمودية على القلم
        width_factor = abs(math.sin(angle_diff))
        
        # تأثير الضغط
        pressure_factor = 0.5 + pressure * self.pressure_sensitivity
        
        return max(1, int(self.base_width * width_factor * pressure_factor))
    
    def simulate_pressure_curve(self, num_points):
        """محاكاة منحنى الضغط الطبيعي"""
        pressures = []
        for i in range(num_points):
            t = i / max(1, num_points - 1)
            
            # منحنى ضغط طبيعي: بداية متوسطة، ذروة في الثلث الأول، تناقص تدريجي
            if t < 0.15:
                pressure = 0.7 + t * 2  # زيادة سريعة
            elif t < 0.4:
                pressure = 1.0 - (t - 0.15) * 0.4  # تناقص بطيء
            elif t < 0.85:
                pressure = 0.9 - (t - 0.4) * 0.3  # تناقص متوسط
            else:
                pressure = 0.75 - (t - 0.85) * 3  # تناقص سريع في النهاية
                
            pressures.append(max(0.2, min(1.0, pressure)))
            
        return pressures


class InkEffectEngine:
    """محرك تأثيرات الحبر"""
    
    @staticmethod
    def add_ink_spread(image, amount=0.5):
        """إضافة انتشار الحبر"""
        # تنعيم خفيف
        blurred = image.filter(ImageFilter.GaussianBlur(radius=amount))
        
        # دمج مع الأصل
        return Image.blend(image, blurred, 0.3)
    
    @staticmethod
    def add_texture(image, intensity=0.1):
        """إضافة نسيج الورق"""
        width, height = image.size
        
        # إنشاء نسيج عشوائي
        noise = np.random.normal(0, 25 * intensity, (height, width, 3))
        noise = noise.astype(np.int16)
        
        # تحويل الصورة إلى مصفوفة
        img_array = np.array(image, dtype=np.int16)
        
        # إضافة النسيج
        result = np.clip(img_array + noise, 0, 255).astype(np.uint8)
        
        return Image.fromarray(result)
    
    @staticmethod
    def enhance_contrast(image, factor=1.2):
        """تحسين التباين"""
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(factor)
    
    @staticmethod
    def add_edge_softening(image):
        """تنعيم الحواف"""
        # تطبيق فلتر متوسط
        return image.filter(ImageFilter.MedianFilter(size=3))


class ProfessionalCalligraphyRenderer:
    """محرك الرسم الاحترافي الرئيسي"""
    
    def __init__(self, canvas_size=(1000, 500)):
        self.canvas_size = canvas_size
        self.bezier = ProfessionalBezierEngine()
        self.pen = CalligraphyPenSimulator(base_width=5, angle=45)
        self.ink = InkEffectEngine()
        
        # ألوان الحبر
        self.ink_colors = {
            'black': (10, 10, 10),
            'dark_brown': (40, 25, 15),
            'sepia': (70, 45, 25),
            'blue_black': (15, 15, 30)
        }
        
        self.current_color = self.ink_colors['black']
        self.background_color = (252, 250, 245)  # لون ورق عتيق
        
    def load_calliar_data(self, data_path="/home/ubuntu/calliar-dataset"):
        """تحميل بيانات Calliar"""
        npz_path = Path(data_path) / "calliar_dataset" / "dataset.npz"
        if npz_path.exists():
            data = np.load(npz_path, allow_pickle=True)
            return data['train']
        return None
        
    def convert_deltas_to_strokes(self, deltas, scale=1.0, offset=None):
        """تحويل الفروقات إلى ضربات"""
        if offset is None:
            offset = (self.canvas_size[0] // 2, self.canvas_size[1] // 2)
            
        strokes = []
        current_stroke = []
        x, y = offset
        
        for delta in deltas:
            dx, dy, pen_state = delta
            
            if dx == 0 and dy == 0 and pen_state == 0:
                continue
            if dx == 1 and dy == 1 and pen_state == 1:
                if current_stroke:
                    strokes.append(current_stroke)
                    current_stroke = []
                continue
                
            x += dx * scale
            y += dy * scale
            current_stroke.append((x, y))
            
            if pen_state == 1:
                if current_stroke:
                    strokes.append(current_stroke)
                    current_stroke = []
                    
        if current_stroke:
            strokes.append(current_stroke)
            
        return strokes
    
    def render_stroke(self, draw, points, color=None):
        """رسم ضربة واحدة بجودة عالية"""
        if len(points) < 2:
            return
            
        if color is None:
            color = self.current_color
            
        # تنعيم النقاط
        if len(points) >= 4:
            smoothed = self.bezier.catmull_rom_spline(points, num_points_per_segment=15)
        else:
            smoothed = points
            
        # حساب الضغط لكل نقطة
        pressures = self.pen.simulate_pressure_curve(len(smoothed))
        
        # رسم كل قطعة
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i + 1]
            
            # حساب اتجاه الحركة
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            # حساب السمك
            width = self.pen.calculate_width(direction, pressures[i])
            
            # رسم الخط
            draw.line([p1, p2], fill=color, width=width)
            
            # إضافة نقاط دائرية للتنعيم
            if width > 2:
                radius = width // 2
                draw.ellipse(
                    [p1[0] - radius, p1[1] - radius, p1[0] + radius, p1[1] + radius],
                    fill=color
                )
    
    def render_sample(self, sample_data, output_path=None, scale=0.6, apply_effects=True):
        """رسم عينة كاملة"""
        # إنشاء الصورة
        img = Image.new('RGB', self.canvas_size, self.background_color)
        draw = ImageDraw.Draw(img)
        
        # تحويل البيانات إلى ضربات
        strokes = self.convert_deltas_to_strokes(sample_data, scale=scale)
        
        # رسم كل ضربة
        for stroke in strokes:
            self.render_stroke(draw, stroke)
            
        # تطبيق التأثيرات
        if apply_effects:
            img = self.ink.add_ink_spread(img, amount=0.3)
            img = self.ink.add_texture(img, intensity=0.05)
            img = self.ink.enhance_contrast(img, factor=1.1)
            
        if output_path:
            img.save(output_path, quality=95)
            
        return img
    
    def render_grid(self, samples, num_display=9, output_path=None):
        """رسم شبكة من العينات"""
        cols = int(math.sqrt(num_display))
        rows = (num_display + cols - 1) // cols
        
        cell_w, cell_h = self.canvas_size
        grid = Image.new('RGB', (cell_w * cols, cell_h * rows), self.background_color)
        
        step = max(1, len(samples) // num_display)
        
        for i in range(num_display):
            idx = i * step
            if idx >= len(samples):
                break
                
            row, col = i // cols, i % cols
            
            # إنشاء صورة مؤقتة
            temp_renderer = ProfessionalCalligraphyRenderer(self.canvas_size)
            sample_img = temp_renderer.render_sample(samples[idx], scale=0.5, apply_effects=True)
            
            grid.paste(sample_img, (col * cell_w, row * cell_h))
            
        if output_path:
            grid.save(output_path, quality=95)
            print(f"✅ تم حفظ الشبكة: {output_path}")
            
        return grid
    
    def render_with_variations(self, sample_data, output_path=None):
        """رسم عينة بتنويعات مختلفة"""
        variations = []
        
        # تنويعات الألوان
        for color_name, color in self.ink_colors.items():
            self.current_color = color
            img = self.render_sample(sample_data, scale=0.5)
            variations.append((color_name, img))
            
        # إنشاء صورة مجمعة
        cols = 2
        rows = 2
        combined = Image.new('RGB', (self.canvas_size[0] * cols, self.canvas_size[1] * rows), 'white')
        
        for i, (name, img) in enumerate(variations):
            row, col = i // cols, i % cols
            combined.paste(img, (col * self.canvas_size[0], row * self.canvas_size[1]))
            
        if output_path:
            combined.save(output_path, quality=95)
            
        return combined


class ArabicWordComposer:
    """مؤلف الكلمات العربية"""
    
    def __init__(self, renderer):
        self.renderer = renderer
        self.letter_data = {}
        self.load_letter_data()
        
    def load_letter_data(self):
        """تحميل بيانات الحروف"""
        annotations_path = Path("/home/ubuntu/calliar-dataset/media/calliar_images/annotations")
        
        if not annotations_path.exists():
            return
            
        for json_file in annotations_path.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        for char, path_str in item.items():
                            if char not in self.letter_data:
                                self.letter_data[char] = []
                            points = self._parse_svg_path(path_str)
                            if points:
                                self.letter_data[char].append(points)
            except:
                pass
                
        print(f"✅ تم تحميل {len(self.letter_data)} حرف")
        
    def _parse_svg_path(self, path_str):
        """تحليل مسار SVG"""
        import re
        points = []
        
        m_match = re.search(r'M([\d.-]+),([\d.-]+)', path_str)
        if m_match:
            x, y = float(m_match.group(1)), float(m_match.group(2))
            points.append((x, y))
            
        current = points[0] if points else (0, 0)
        
        c_pattern = r'c([\d.-]+),([\d.-]+)\s+([\d.-]+),([\d.-]+)\s+([\d.-]+),([\d.-]+)'
        for match in re.finditer(c_pattern, path_str):
            dx, dy = float(match.group(5)), float(match.group(6))
            new_point = (current[0] + dx, current[1] + dy)
            points.append(new_point)
            current = new_point
            
        return points
    
    def render_letter(self, letter, size=(300, 300)):
        """رسم حرف واحد"""
        if letter not in self.letter_data or not self.letter_data[letter]:
            return None
            
        points = self.letter_data[letter][0]
        if len(points) < 2:
            return None
            
        # تطبيع النقاط
        min_x = min(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_x = max(p[0] for p in points)
        max_y = max(p[1] for p in points)
        
        range_x = max(1, max_x - min_x)
        range_y = max(1, max_y - min_y)
        
        scale = min((size[0] - 60) / range_x, (size[1] - 60) / range_y)
        
        normalized = [
            ((p[0] - min_x) * scale + 30, (p[1] - min_y) * scale + 30)
            for p in points
        ]
        
        # رسم
        img = Image.new('RGB', size, self.renderer.background_color)
        draw = ImageDraw.Draw(img)
        
        self.renderer.render_stroke(draw, normalized)
        
        # تطبيق التأثيرات
        img = self.renderer.ink.add_ink_spread(img, amount=0.3)
        img = self.renderer.ink.enhance_contrast(img, factor=1.1)
        
        return img


def main():
    """الدالة الرئيسية"""
    print("=" * 60)
    print("🎨 محرك الرسم الاحترافي للخط العربي")
    print("=" * 60)
    
    output_dir = Path("/home/ubuntu/arabic-learner-bot/outputs_professional")
    output_dir.mkdir(exist_ok=True)
    
    # تهيئة المحرك
    renderer = ProfessionalCalligraphyRenderer(canvas_size=(1000, 500))
    
    # تحميل البيانات
    print("\n📚 تحميل البيانات...")
    samples = renderer.load_calliar_data()
    
    if samples is None:
        print("❌ فشل تحميل البيانات")
        return
        
    print(f"✅ تم تحميل {len(samples)} عينة")
    
    # رسم شبكة العينات
    print("\n🖌️ رسم شبكة العينات الاحترافية...")
    renderer.render_grid(samples, num_display=9, output_path=output_dir / "professional_grid.png")
    
    # رسم عينات فردية بجودة عالية
    print("\n✍️ رسم عينات فردية...")
    for i in range(6):
        idx = i * 150
        renderer.render_sample(
            samples[idx],
            output_path=output_dir / f"professional_sample_{i}.png",
            scale=0.7,
            apply_effects=True
        )
        
    # رسم عينة بتنويعات الألوان
    print("\n🎨 رسم تنويعات الألوان...")
    renderer.render_with_variations(
        samples[100],
        output_path=output_dir / "color_variations.png"
    )
    
    # تهيئة مؤلف الكلمات
    print("\n📝 تهيئة مؤلف الكلمات...")
    composer = ArabicWordComposer(renderer)
    
    # رسم الحروف المتاحة
    available = list(composer.letter_data.keys())
    print(f"  الحروف المتاحة: {available[:15]}...")
    
    for letter in available[:12]:
        if letter.strip():
            img = composer.render_letter(letter, (300, 300))
            if img:
                img.save(output_dir / f"pro_letter_{letter}.png", quality=95)
                
    print("\n✅ اكتمل التوليد الاحترافي!")
    print(f"📁 المخرجات في: {output_dir}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
نظام متقدم لتوليد الخط العربي
يستخدم بيانات Calliar الحقيقية مع تقنيات Bezier Curves
الهدف: التفوق على Nano Banana Pro بتكلفة صفر
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import json
import os
from pathlib import Path
import math

class ArabicCalligraphyEngine:
    """محرك الخط العربي المتقدم"""
    
    def __init__(self, data_path="/home/ubuntu/calliar-dataset"):
        self.data_path = Path(data_path)
        self.strokes_data = None
        self.learned_patterns = {}
        self.canvas_size = (800, 400)
        self.stroke_width = 3
        self.load_data()
        
    def load_data(self):
        """تحميل بيانات Calliar"""
        npz_path = self.data_path / "calliar_dataset" / "dataset.npz"
        if npz_path.exists():
            data = np.load(npz_path, allow_pickle=True)
            self.strokes_data = {
                'train': data['train'],
                'valid': data['valid'],
                'test': data['test']
            }
            print(f"✅ تم تحميل {len(self.strokes_data['train'])} عينة تدريب")
        else:
            print("❌ ملف البيانات غير موجود")
            
    def convert_deltas_to_points(self, deltas, scale=1.0, offset=(400, 200)):
        """تحويل الفروقات إلى نقاط مطلقة"""
        points = []
        strokes = []
        current_stroke = []
        
        x, y = offset
        
        for delta in deltas:
            dx, dy, pen_state = delta
            
            # تخطي النقاط الخاصة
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
            
            if pen_state == 1:  # رفع القلم
                if current_stroke:
                    strokes.append(current_stroke)
                    current_stroke = []
                    
        if current_stroke:
            strokes.append(current_stroke)
            
        return strokes
    
    def bezier_curve(self, points, num_points=50):
        """إنشاء منحنى Bezier من نقاط التحكم"""
        if len(points) < 2:
            return points
            
        n = len(points) - 1
        curve_points = []
        
        for t in np.linspace(0, 1, num_points):
            x, y = 0, 0
            for i, (px, py) in enumerate(points):
                # معامل Bernstein
                coeff = math.comb(n, i) * (t ** i) * ((1 - t) ** (n - i))
                x += coeff * px
                y += coeff * py
            curve_points.append((x, y))
            
        return curve_points
    
    def smooth_stroke(self, stroke, smoothness=3):
        """تنعيم الضربة باستخدام Bezier"""
        if len(stroke) < 4:
            return stroke
            
        smoothed = []
        # تقسيم الضربة إلى مقاطع
        segment_size = max(3, len(stroke) // smoothness)
        
        for i in range(0, len(stroke) - 2, segment_size - 1):
            segment = stroke[i:i + segment_size]
            if len(segment) >= 3:
                bezier_points = self.bezier_curve(segment, num_points=20)
                smoothed.extend(bezier_points)
                
        return smoothed if smoothed else stroke
    
    def draw_stroke_with_pressure(self, draw, stroke, base_width=3, color=(0, 0, 0)):
        """رسم ضربة مع محاكاة ضغط القلم"""
        if len(stroke) < 2:
            return
            
        for i in range(len(stroke) - 1):
            x1, y1 = stroke[i]
            x2, y2 = stroke[i + 1]
            
            # محاكاة تغير سمك الخط
            progress = i / len(stroke)
            # سمك أكبر في البداية والنهاية
            pressure = 1.0 + 0.5 * math.sin(progress * math.pi)
            width = int(base_width * pressure)
            
            draw.line([(x1, y1), (x2, y2)], fill=color, width=max(1, width))
    
    def render_sample(self, sample_idx, output_path=None, scale=0.5):
        """رسم عينة من البيانات"""
        if self.strokes_data is None:
            return None
            
        sample = self.strokes_data['train'][sample_idx]
        strokes = self.convert_deltas_to_points(sample, scale=scale)
        
        # إنشاء الصورة
        img = Image.new('RGB', self.canvas_size, 'white')
        draw = ImageDraw.Draw(img)
        
        # رسم كل ضربة
        for stroke in strokes:
            if len(stroke) > 1:
                smoothed = self.smooth_stroke(stroke)
                self.draw_stroke_with_pressure(draw, smoothed, base_width=self.stroke_width)
        
        if output_path:
            img.save(output_path)
            print(f"✅ تم حفظ الصورة: {output_path}")
            
        return img
    
    def render_multiple_samples(self, num_samples=9, output_path=None):
        """رسم عدة عينات في شبكة"""
        cols = int(math.sqrt(num_samples))
        rows = (num_samples + cols - 1) // cols
        
        cell_width = self.canvas_size[0]
        cell_height = self.canvas_size[1]
        
        grid_img = Image.new('RGB', (cell_width * cols, cell_height * rows), 'white')
        
        for i in range(num_samples):
            row = i // cols
            col = i % cols
            
            sample_img = self.render_sample(i * 10, scale=0.4)  # كل 10 عينات
            if sample_img:
                # تعديل الموقع
                x_offset = col * cell_width
                y_offset = row * cell_height
                grid_img.paste(sample_img, (x_offset, y_offset))
        
        if output_path:
            grid_img.save(output_path)
            print(f"✅ تم حفظ الشبكة: {output_path}")
            
        return grid_img
    
    def analyze_stroke_patterns(self):
        """تحليل أنماط الضربات"""
        if self.strokes_data is None:
            return {}
            
        stats = {
            'total_samples': len(self.strokes_data['train']),
            'avg_points': 0,
            'avg_strokes': 0,
            'stroke_lengths': [],
            'direction_changes': []
        }
        
        total_points = 0
        total_strokes = 0
        
        for sample in self.strokes_data['train'][:500]:  # تحليل 500 عينة
            total_points += len(sample)
            strokes = self.convert_deltas_to_points(sample)
            total_strokes += len(strokes)
            
            for stroke in strokes:
                stats['stroke_lengths'].append(len(stroke))
                
        stats['avg_points'] = total_points / min(500, len(self.strokes_data['train']))
        stats['avg_strokes'] = total_strokes / min(500, len(self.strokes_data['train']))
        
        return stats


class ArabicWordGenerator:
    """مولد الكلمات العربية"""
    
    def __init__(self, engine):
        self.engine = engine
        self.letter_patterns = {}
        self.load_letter_patterns()
        
    def load_letter_patterns(self):
        """تحميل أنماط الحروف من ملفات JSON"""
        annotations_path = self.engine.data_path / "media" / "calliar_images" / "annotations"
        
        if annotations_path.exists():
            for json_file in annotations_path.glob("*.json"):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        for item in data:
                            for char, path in item.items():
                                if char not in self.letter_patterns:
                                    self.letter_patterns[char] = []
                                self.letter_patterns[char].append(path)
                except Exception as e:
                    pass
                    
            print(f"✅ تم تحميل {len(self.letter_patterns)} حرف من الأنماط")
            
    def parse_svg_path(self, path_str):
        """تحليل مسار SVG إلى نقاط"""
        points = []
        
        # تحليل بسيط لمسارات M و c
        import re
        
        # البحث عن M (moveto)
        m_match = re.search(r'M([\d.]+),([\d.]+)', path_str)
        if m_match:
            x, y = float(m_match.group(1)), float(m_match.group(2))
            points.append((x, y))
            
        # البحث عن c (curveto) - منحنيات Bezier
        c_matches = re.findall(r'c([\d.-]+),([\d.-]+)\s+([\d.-]+),([\d.-]+)\s+([\d.-]+),([\d.-]+)', path_str)
        
        current_x, current_y = points[0] if points else (0, 0)
        
        for match in c_matches:
            # نقاط التحكم النسبية
            dx1, dy1 = float(match[0]), float(match[1])
            dx2, dy2 = float(match[2]), float(match[3])
            dx, dy = float(match[4]), float(match[5])
            
            # تحويل إلى مطلق
            end_x = current_x + dx
            end_y = current_y + dy
            
            points.append((end_x, end_y))
            current_x, current_y = end_x, end_y
            
        return points
    
    def render_letter(self, letter, output_path=None, size=(200, 200)):
        """رسم حرف واحد"""
        if letter not in self.letter_patterns or not self.letter_patterns[letter]:
            print(f"⚠️ الحرف '{letter}' غير موجود في الأنماط")
            return None
            
        path_str = self.letter_patterns[letter][0]
        points = self.parse_svg_path(path_str)
        
        if not points:
            return None
            
        # إنشاء الصورة
        img = Image.new('RGB', size, 'white')
        draw = ImageDraw.Draw(img)
        
        # تطبيع النقاط
        if points:
            min_x = min(p[0] for p in points)
            min_y = min(p[1] for p in points)
            max_x = max(p[0] for p in points)
            max_y = max(p[1] for p in points)
            
            scale_x = (size[0] - 40) / max(1, max_x - min_x)
            scale_y = (size[1] - 40) / max(1, max_y - min_y)
            scale = min(scale_x, scale_y)
            
            normalized = [
                ((p[0] - min_x) * scale + 20, (p[1] - min_y) * scale + 20)
                for p in points
            ]
            
            # رسم المنحنى
            if len(normalized) > 1:
                smoothed = self.engine.smooth_stroke(normalized)
                self.engine.draw_stroke_with_pressure(draw, smoothed, base_width=4)
        
        if output_path:
            img.save(output_path)
            
        return img


def main():
    """الدالة الرئيسية"""
    print("=" * 50)
    print("🎨 نظام الخط العربي المتقدم")
    print("=" * 50)
    
    # إنشاء مجلد المخرجات
    output_dir = Path("/home/ubuntu/arabic-learner-bot/outputs_advanced")
    output_dir.mkdir(exist_ok=True)
    
    # تهيئة المحرك
    engine = ArabicCalligraphyEngine()
    
    # تحليل البيانات
    print("\n📊 تحليل أنماط الضربات...")
    stats = engine.analyze_stroke_patterns()
    print(f"  - عدد العينات: {stats['total_samples']}")
    print(f"  - متوسط النقاط: {stats['avg_points']:.1f}")
    print(f"  - متوسط الضربات: {stats['avg_strokes']:.1f}")
    
    # رسم عينات متعددة
    print("\n🖌️ رسم عينات من البيانات...")
    engine.render_multiple_samples(9, output_dir / "samples_grid.png")
    
    # رسم عينات فردية
    for i in range(5):
        engine.render_sample(i * 50, output_dir / f"sample_{i}.png", scale=0.5)
    
    # تهيئة مولد الكلمات
    print("\n📝 تهيئة مولد الكلمات...")
    word_gen = ArabicWordGenerator(engine)
    
    # رسم حروف من الأنماط
    print("\n✍️ رسم الحروف المتاحة...")
    available_letters = list(word_gen.letter_patterns.keys())[:10]
    print(f"  الحروف المتاحة: {available_letters}")
    
    for letter in available_letters:
        if letter.strip():
            word_gen.render_letter(letter, output_dir / f"letter_{letter}.png")
    
    print("\n✅ اكتمل التوليد!")
    print(f"📁 المخرجات في: {output_dir}")


if __name__ == "__main__":
    main()

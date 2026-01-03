#!/usr/bin/env python3
"""
نظام التعلم التدريجي للخط العربي
الهدف: التفوق على Nano Banana Pro
التقنيات: Bezier Curves + Stroke Analysis + Pattern Learning
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import json
import os
from pathlib import Path
import math
from collections import defaultdict

class StrokeAnalyzer:
    """محلل الضربات - يتعلم أنماط الضربات من البيانات"""
    
    def __init__(self):
        self.stroke_patterns = defaultdict(list)
        self.stroke_statistics = {}
        
    def analyze_stroke(self, points):
        """تحليل ضربة واحدة"""
        if len(points) < 2:
            return None
            
        # حساب الطول الكلي
        total_length = 0
        for i in range(len(points) - 1):
            dx = points[i+1][0] - points[i][0]
            dy = points[i+1][1] - points[i][1]
            total_length += math.sqrt(dx*dx + dy*dy)
            
        # حساب الاتجاه السائد
        start = points[0]
        end = points[-1]
        direction = math.atan2(end[1] - start[1], end[0] - start[0])
        
        # حساب الانحناء
        curvature = self._calculate_curvature(points)
        
        return {
            'length': total_length,
            'direction': direction,
            'curvature': curvature,
            'num_points': len(points)
        }
        
    def _calculate_curvature(self, points):
        """حساب انحناء الضربة"""
        if len(points) < 3:
            return 0
            
        total_angle_change = 0
        for i in range(1, len(points) - 1):
            # حساب الزاوية عند كل نقطة
            v1 = (points[i][0] - points[i-1][0], points[i][1] - points[i-1][1])
            v2 = (points[i+1][0] - points[i][0], points[i+1][1] - points[i][1])
            
            # حساب الزاوية بين المتجهين
            dot = v1[0]*v2[0] + v1[1]*v2[1]
            mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
            mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
            
            if mag1 > 0 and mag2 > 0:
                cos_angle = max(-1, min(1, dot / (mag1 * mag2)))
                angle = math.acos(cos_angle)
                total_angle_change += angle
                
        return total_angle_change / (len(points) - 2)


class AdvancedBezierRenderer:
    """محرك رسم متقدم باستخدام Bezier Curves"""
    
    def __init__(self):
        self.smoothness = 0.3  # معامل النعومة
        
    def catmull_rom_to_bezier(self, p0, p1, p2, p3):
        """تحويل Catmull-Rom إلى Bezier للحصول على منحنيات أنعم"""
        # نقاط التحكم لـ Bezier
        c1 = (
            p1[0] + (p2[0] - p0[0]) / 6,
            p1[1] + (p2[1] - p0[1]) / 6
        )
        c2 = (
            p2[0] - (p3[0] - p1[0]) / 6,
            p2[1] - (p3[1] - p1[1]) / 6
        )
        return c1, c2
        
    def cubic_bezier(self, p0, p1, p2, p3, num_points=20):
        """رسم منحنى Bezier تكعيبي"""
        points = []
        for t in np.linspace(0, 1, num_points):
            t2 = t * t
            t3 = t2 * t
            mt = 1 - t
            mt2 = mt * mt
            mt3 = mt2 * mt
            
            x = mt3*p0[0] + 3*mt2*t*p1[0] + 3*mt*t2*p2[0] + t3*p3[0]
            y = mt3*p0[1] + 3*mt2*t*p1[1] + 3*mt*t2*p2[1] + t3*p3[1]
            points.append((x, y))
            
        return points
        
    def smooth_stroke(self, points):
        """تنعيم ضربة كاملة"""
        if len(points) < 4:
            return points
            
        smoothed = []
        
        # إضافة نقاط وهمية في البداية والنهاية
        extended = [points[0]] + list(points) + [points[-1]]
        
        for i in range(1, len(extended) - 2):
            p0, p1, p2, p3 = extended[i-1], extended[i], extended[i+1], extended[i+2]
            c1, c2 = self.catmull_rom_to_bezier(p0, p1, p2, p3)
            bezier_points = self.cubic_bezier(p1, c1, c2, p2, num_points=10)
            smoothed.extend(bezier_points)
            
        return smoothed


class CalligraphyStyler:
    """مصمم أنماط الخط - يضيف الطابع الفني"""
    
    def __init__(self):
        self.base_width = 3
        self.pressure_variation = 0.5
        
    def calculate_stroke_width(self, progress, velocity=1.0):
        """حساب سمك الخط بناءً على الموقع والسرعة"""
        # محاكاة ضغط القلم
        # سمك أكبر في البداية، أقل في المنتصف، متوسط في النهاية
        pressure = 1.0
        
        if progress < 0.2:
            # بداية الضربة - ضغط متزايد
            pressure = 0.8 + progress * 2
        elif progress < 0.8:
            # منتصف الضربة - ضغط متناقص قليلاً
            pressure = 1.2 - (progress - 0.2) * 0.3
        else:
            # نهاية الضربة - ضغط متناقص
            pressure = 1.0 - (progress - 0.8) * 2
            
        # تأثير السرعة
        speed_factor = 1.0 / max(0.5, velocity)
        
        width = self.base_width * pressure * speed_factor
        return max(1, int(width))
        
    def add_ink_effect(self, image):
        """إضافة تأثير الحبر"""
        # تنعيم خفيف
        smoothed = image.filter(ImageFilter.GaussianBlur(radius=0.5))
        return smoothed


class ProgressiveLearner:
    """نظام التعلم التدريجي الرئيسي"""
    
    def __init__(self, data_path="/home/ubuntu/calliar-dataset"):
        self.data_path = Path(data_path)
        self.analyzer = StrokeAnalyzer()
        self.renderer = AdvancedBezierRenderer()
        self.styler = CalligraphyStyler()
        
        self.strokes_data = None
        self.learned_letters = {}
        self.canvas_size = (800, 400)
        
        self.load_data()
        
    def load_data(self):
        """تحميل البيانات"""
        npz_path = self.data_path / "calliar_dataset" / "dataset.npz"
        if npz_path.exists():
            data = np.load(npz_path, allow_pickle=True)
            self.strokes_data = data['train']
            print(f"✅ تم تحميل {len(self.strokes_data)} عينة")
            
    def convert_to_absolute(self, deltas, scale=1.0, offset=(400, 200)):
        """تحويل الفروقات إلى إحداثيات مطلقة"""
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
            
            if pen_state == 1:
                if current_stroke:
                    strokes.append(current_stroke)
                    current_stroke = []
                    
        if current_stroke:
            strokes.append(current_stroke)
            
        return strokes
        
    def render_with_style(self, strokes, output_path=None):
        """رسم الضربات بأسلوب فني"""
        img = Image.new('RGB', self.canvas_size, 'white')
        draw = ImageDraw.Draw(img)
        
        for stroke in strokes:
            if len(stroke) < 2:
                continue
                
            # تنعيم الضربة
            smoothed = self.renderer.smooth_stroke(stroke)
            
            # رسم مع تغير السمك
            for i in range(len(smoothed) - 1):
                progress = i / len(smoothed)
                
                # حساب السرعة (المسافة بين النقاط)
                dx = smoothed[i+1][0] - smoothed[i][0]
                dy = smoothed[i+1][1] - smoothed[i][1]
                velocity = math.sqrt(dx*dx + dy*dy) / 10
                
                width = self.styler.calculate_stroke_width(progress, velocity)
                
                # رسم الخط
                draw.line(
                    [smoothed[i], smoothed[i+1]],
                    fill=(0, 0, 0),
                    width=width
                )
                
        # إضافة تأثير الحبر
        img = self.styler.add_ink_effect(img)
        
        if output_path:
            img.save(output_path)
            
        return img
        
    def render_sample(self, idx, output_path=None, scale=0.5):
        """رسم عينة واحدة"""
        if self.strokes_data is None:
            return None
            
        sample = self.strokes_data[idx]
        strokes = self.convert_to_absolute(sample, scale=scale)
        return self.render_with_style(strokes, output_path)
        
    def render_grid(self, num_samples=9, output_path=None, spacing=50):
        """رسم شبكة من العينات"""
        cols = int(math.sqrt(num_samples))
        rows = (num_samples + cols - 1) // cols
        
        cell_w, cell_h = self.canvas_size
        grid = Image.new('RGB', (cell_w * cols, cell_h * rows), 'white')
        
        for i in range(num_samples):
            row, col = i // cols, i % cols
            
            # اختيار عينات متنوعة
            sample_idx = i * (len(self.strokes_data) // num_samples)
            sample_img = self.render_sample(sample_idx, scale=0.4)
            
            if sample_img:
                grid.paste(sample_img, (col * cell_w, row * cell_h))
                
        if output_path:
            grid.save(output_path)
            print(f"✅ تم حفظ الشبكة: {output_path}")
            
        return grid
        
    def learn_from_samples(self, num_samples=100):
        """التعلم من العينات"""
        print(f"\n📚 التعلم من {num_samples} عينة...")
        
        all_stroke_stats = []
        
        for i in range(min(num_samples, len(self.strokes_data))):
            sample = self.strokes_data[i]
            strokes = self.convert_to_absolute(sample, scale=1.0, offset=(0, 0))
            
            for stroke in strokes:
                stats = self.analyzer.analyze_stroke(stroke)
                if stats:
                    all_stroke_stats.append(stats)
                    
        # حساب الإحصائيات الكلية
        if all_stroke_stats:
            avg_length = np.mean([s['length'] for s in all_stroke_stats])
            avg_curvature = np.mean([s['curvature'] for s in all_stroke_stats])
            avg_points = np.mean([s['num_points'] for s in all_stroke_stats])
            
            print(f"  📊 متوسط طول الضربة: {avg_length:.1f}")
            print(f"  📊 متوسط الانحناء: {avg_curvature:.3f}")
            print(f"  📊 متوسط عدد النقاط: {avg_points:.1f}")
            
        return all_stroke_stats


class ArabicTextRenderer:
    """مولد النصوص العربية"""
    
    def __init__(self, learner):
        self.learner = learner
        self.letter_samples = {}
        self.load_letter_samples()
        
    def load_letter_samples(self):
        """تحميل عينات الحروف من ملفات JSON"""
        annotations_path = self.learner.data_path / "media" / "calliar_images" / "annotations"
        
        if not annotations_path.exists():
            return
            
        for json_file in annotations_path.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        for char, path_str in item.items():
                            if char not in self.letter_samples:
                                self.letter_samples[char] = []
                            self.letter_samples[char].append(self._parse_svg_path(path_str))
            except:
                pass
                
        print(f"✅ تم تحميل {len(self.letter_samples)} حرف")
        
    def _parse_svg_path(self, path_str):
        """تحليل مسار SVG"""
        import re
        points = []
        
        # البحث عن M (moveto)
        m_match = re.search(r'M([\d.-]+),([\d.-]+)', path_str)
        if m_match:
            x, y = float(m_match.group(1)), float(m_match.group(2))
            points.append((x, y))
            
        # البحث عن c (curveto)
        current = points[0] if points else (0, 0)
        
        # تحليل أوامر c
        c_pattern = r'c([\d.-]+),([\d.-]+)\s+([\d.-]+),([\d.-]+)\s+([\d.-]+),([\d.-]+)'
        for match in re.finditer(c_pattern, path_str):
            dx, dy = float(match.group(5)), float(match.group(6))
            new_point = (current[0] + dx, current[1] + dy)
            points.append(new_point)
            current = new_point
            
        return points
        
    def render_letter(self, letter, size=(200, 200)):
        """رسم حرف واحد"""
        if letter not in self.letter_samples or not self.letter_samples[letter]:
            return None
            
        points = self.letter_samples[letter][0]
        if not points or len(points) < 2:
            return None
            
        # تطبيع النقاط
        min_x = min(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_x = max(p[0] for p in points)
        max_y = max(p[1] for p in points)
        
        range_x = max(1, max_x - min_x)
        range_y = max(1, max_y - min_y)
        
        scale = min((size[0] - 40) / range_x, (size[1] - 40) / range_y)
        
        normalized = [
            ((p[0] - min_x) * scale + 20, (p[1] - min_y) * scale + 20)
            for p in points
        ]
        
        # رسم
        img = Image.new('RGB', size, 'white')
        draw = ImageDraw.Draw(img)
        
        smoothed = self.learner.renderer.smooth_stroke(normalized)
        
        for i in range(len(smoothed) - 1):
            progress = i / len(smoothed)
            width = self.learner.styler.calculate_stroke_width(progress)
            draw.line([smoothed[i], smoothed[i+1]], fill=(0, 0, 0), width=width)
            
        return self.learner.styler.add_ink_effect(img)
        
    def render_word(self, word, letter_size=(150, 150)):
        """رسم كلمة كاملة"""
        letters = list(word)
        letter_images = []
        
        for letter in letters:
            img = self.render_letter(letter, letter_size)
            if img:
                letter_images.append(img)
                
        if not letter_images:
            return None
            
        # دمج الصور (من اليمين لليسار)
        total_width = sum(img.width for img in letter_images)
        max_height = max(img.height for img in letter_images)
        
        combined = Image.new('RGB', (total_width, max_height), 'white')
        
        x_offset = total_width
        for img in letter_images:
            x_offset -= img.width
            combined.paste(img, (x_offset, 0))
            
        return combined


def main():
    """الدالة الرئيسية"""
    print("=" * 60)
    print("🎨 نظام التعلم التدريجي للخط العربي المتقدم")
    print("=" * 60)
    
    output_dir = Path("/home/ubuntu/arabic-learner-bot/outputs_progressive")
    output_dir.mkdir(exist_ok=True)
    
    # تهيئة النظام
    learner = ProgressiveLearner()
    
    # التعلم من العينات
    learner.learn_from_samples(200)
    
    # رسم شبكة العينات
    print("\n🖌️ رسم شبكة العينات...")
    learner.render_grid(9, output_dir / "progressive_grid.png")
    
    # رسم عينات فردية بجودة عالية
    print("\n✍️ رسم عينات فردية...")
    for i in range(6):
        idx = i * 100
        learner.render_sample(idx, output_dir / f"high_quality_{i}.png", scale=0.6)
        
    # تهيئة مولد النصوص
    print("\n📝 تهيئة مولد النصوص...")
    text_renderer = ArabicTextRenderer(learner)
    
    # رسم الحروف المتاحة
    available = list(text_renderer.letter_samples.keys())
    print(f"  الحروف المتاحة: {available[:15]}...")
    
    for letter in available[:10]:
        if letter.strip():
            img = text_renderer.render_letter(letter, (200, 200))
            if img:
                img.save(output_dir / f"letter_{letter}.png")
                
    print("\n✅ اكتمل التوليد!")
    print(f"📁 المخرجات في: {output_dir}")


if __name__ == "__main__":
    main()

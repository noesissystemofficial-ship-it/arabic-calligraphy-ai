#!/usr/bin/env python3
"""
🎓 نظام تعلم الحروف العربية من بيانات Calliar الحقيقية
======================================================
يتعلم من ضربات الخطاطين الحقيقية ويرسم مثلهم
"""

import json
import os
from pathlib import Path
from PIL import Image, ImageDraw
import math
from collections import defaultdict

# المسارات
CALLIAR_PATH = Path("/home/ubuntu/Calliar/calliar_dataset/extracted/dataset/train")
OUTPUT_DIR = Path("/home/ubuntu/arabic-learner-bot/outputs_calliar")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class CalliarLearner:
    """يتعلم من بيانات Calliar الحقيقية"""
    
    def __init__(self):
        self.letter_strokes = defaultdict(list)  # ضربات كل حرف
        self.canvas_size = 400
        self.stroke_width = 3
        self.bg_color = (255, 255, 255)
        self.ink_color = (20, 20, 40)
    
    def load_all_data(self):
        """تحميل كل البيانات وتجميع ضربات كل حرف"""
        print("📚 جاري تحميل بيانات Calliar...")
        
        json_files = list(CALLIAR_PATH.glob("*.json"))
        print(f"   وجدت {len(json_files)} ملف")
        
        for json_file in json_files[:100]:  # نأخذ 100 ملف للبداية
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # كل ملف هو قائمة من الضربات
                for stroke_dict in data:
                    for letter, points in stroke_dict.items():
                        if points and len(points) > 2:
                            self.letter_strokes[letter].append(points)
            except Exception as e:
                pass
        
        print(f"✅ تم تحميل {len(self.letter_strokes)} حرف مختلف")
        for letter, strokes in sorted(self.letter_strokes.items()):
            print(f"   {letter}: {len(strokes)} ضربة")
    
    def normalize_points(self, points):
        """تطبيع النقاط لتناسب اللوحة"""
        if not points:
            return []
        
        # إيجاد الحدود
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        width = max_x - min_x if max_x > min_x else 1
        height = max_y - min_y if max_y > min_y else 1
        
        # تحديد نسبة التكبير
        margin = 50
        available = self.canvas_size - 2 * margin
        scale = min(available / width, available / height)
        
        # تطبيع
        normalized = []
        for x, y in points:
            nx = margin + (x - min_x) * scale
            ny = margin + (y - min_y) * scale
            normalized.append((nx, ny))
        
        return normalized
    
    def draw_stroke(self, draw, points, width=None):
        """رسم ضربة واحدة بسمك متغير"""
        if len(points) < 2:
            return
        
        width = width or self.stroke_width
        
        # رسم خطوط متصلة
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            
            # حساب سمك متغير (محاكاة ضغط القلم)
            progress = i / len(points)
            # سمك أكبر في البداية والنهاية
            thickness = width * (1 + 0.3 * math.sin(progress * math.pi))
            
            draw.line([(x1, y1), (x2, y2)], fill=self.ink_color, width=int(thickness))
    
    def draw_letter_from_data(self, letter):
        """رسم حرف من البيانات المُتعلَّمة"""
        if letter not in self.letter_strokes:
            print(f"❌ الحرف '{letter}' غير موجود في البيانات")
            return None
        
        # اختيار أفضل ضربة (الأطول عادة أفضل)
        strokes = self.letter_strokes[letter]
        best_stroke = max(strokes, key=len)
        
        # إنشاء اللوحة
        img = Image.new('RGB', (self.canvas_size, self.canvas_size), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # تطبيع ورسم
        normalized = self.normalize_points(best_stroke)
        self.draw_stroke(draw, normalized)
        
        # حفظ
        path = OUTPUT_DIR / f"learned_{letter}.png"
        img.save(path)
        print(f"✅ {letter}: {path}")
        return path
    
    def draw_all_learned_letters(self):
        """رسم كل الحروف المُتعلَّمة"""
        print("\n🎨 رسم الحروف المُتعلَّمة:")
        print("=" * 50)
        
        for letter in sorted(self.letter_strokes.keys()):
            self.draw_letter_from_data(letter)
    
    def create_letter_grid(self):
        """إنشاء شبكة تعرض كل الحروف"""
        letters = sorted(self.letter_strokes.keys())
        if not letters:
            return
        
        # حساب أبعاد الشبكة
        cols = 6
        rows = (len(letters) + cols - 1) // cols
        cell_size = 150
        
        grid = Image.new('RGB', (cols * cell_size, rows * cell_size), self.bg_color)
        
        for i, letter in enumerate(letters):
            row = i // cols
            col = i % cols
            
            # رسم الحرف في خلية صغيرة
            strokes = self.letter_strokes[letter]
            if strokes:
                best_stroke = max(strokes, key=len)
                
                # تطبيع للخلية الصغيرة
                cell_img = Image.new('RGB', (cell_size, cell_size), self.bg_color)
                cell_draw = ImageDraw.Draw(cell_img)
                
                # تطبيع خاص للخلية
                old_size = self.canvas_size
                self.canvas_size = cell_size
                normalized = self.normalize_points(best_stroke)
                self.canvas_size = old_size
                
                self.draw_stroke(cell_draw, normalized, width=2)
                
                # لصق في الشبكة
                grid.paste(cell_img, (col * cell_size, row * cell_size))
        
        path = OUTPUT_DIR / "all_letters_grid.png"
        grid.save(path)
        print(f"\n📊 شبكة الحروف: {path}")
        return path
    
    def draw_word(self, word):
        """رسم كلمة كاملة"""
        print(f"\n📝 رسم كلمة: {word}")
        
        # حجم أكبر للكلمات
        word_width = 800
        word_height = 300
        
        img = Image.new('RGB', (word_width, word_height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # حساب موقع كل حرف (من اليمين لليسار)
        letter_width = word_width // (len(word) + 1)
        x_offset = word_width - letter_width
        
        for letter in word:
            if letter == ' ':
                x_offset -= letter_width // 2
                continue
            
            if letter in self.letter_strokes:
                strokes = self.letter_strokes[letter]
                best_stroke = max(strokes, key=len)
                
                # تطبيع للحرف
                points = best_stroke
                if points:
                    xs = [p[0] for p in points]
                    ys = [p[1] for p in points]
                    
                    min_x, max_x = min(xs), max(xs)
                    min_y, max_y = min(ys), max(ys)
                    
                    width = max_x - min_x if max_x > min_x else 1
                    height = max_y - min_y if max_y > min_y else 1
                    
                    # تكبير ليناسب الخلية
                    scale = min(letter_width * 0.8 / width, word_height * 0.6 / height)
                    
                    normalized = []
                    for x, y in points:
                        nx = x_offset - (x - min_x) * scale
                        ny = word_height * 0.2 + (y - min_y) * scale
                        normalized.append((nx, ny))
                    
                    self.draw_stroke(draw, normalized)
            
            x_offset -= letter_width
        
        path = OUTPUT_DIR / f"word_{word.replace(' ', '_')}.png"
        img.save(path)
        print(f"✅ {path}")
        return path


def main():
    print("=" * 60)
    print("🎓 نظام تعلم الحروف العربية من Calliar")
    print("=" * 60)
    
    learner = CalliarLearner()
    
    # 1. تحميل البيانات
    learner.load_all_data()
    
    # 2. رسم كل الحروف
    learner.draw_all_learned_letters()
    
    # 3. إنشاء شبكة الحروف
    learner.create_letter_grid()
    
    # 4. رسم بعض الكلمات
    words = ["الله", "محمد", "نور"]
    for word in words:
        learner.draw_word(word)
    
    print("\n" + "=" * 60)
    print(f"📁 المجلد: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
🎓 نظام التعلم التدريجي للحروف العربية
======================================
المنهج: تعلم حرف واحد، تحليل الخطأ، تصحيح، تعميم

المرحلة 1: حرف الألف (ا)
"""

import os
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
import json

# مجلدات العمل
BASE_DIR = Path("/home/ubuntu/arabic-learner-bot")
OUTPUT_DIR = BASE_DIR / "outputs"
LEARNED_DIR = BASE_DIR / "learned"  # الحروف المُتقنة
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LEARNED_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class LetterSpec:
    """مواصفات الحرف الصحيحة"""
    name: str
    char: str
    # النسب الصحيحة
    width_ratio: float  # نسبة العرض للارتفاع
    # نقاط المسار (نسبية 0-1)
    path_points: List[Tuple[float, float]]
    # سمك الخط (نسبي)
    stroke_width_ratio: float
    # هل له نقاط؟
    dots: List[Tuple[float, float, str]]  # (x, y, position)
    # ملاحظات للرسم
    notes: str


class ArabicLetterLearner:
    """
    نظام تعلم الحروف العربية
    يتعلم حرفاً حرفاً بمنهج تصحيح الأخطاء
    """
    
    def __init__(self, canvas_size: int = 400):
        self.canvas_size = canvas_size
        self.learned_letters = {}  # الحروف المُتقنة
        self.current_letter = None
        self.error_log = []  # سجل الأخطاء للتعلم
        
        # تحميل الحروف المُتقنة سابقاً
        self._load_learned_letters()
        
        # مواصفات الحروف الصحيحة (المرجع)
        self.letter_specs = {}
        self._define_letter_specs()
    
    def _define_letter_specs(self):
        """تعريف مواصفات الحروف الصحيحة"""
        
        # ===== حرف الألف (ا) =====
        # الألف: خط عمودي مستقيم، بسيط، أساس كل الحروف
        self.letter_specs['ا'] = LetterSpec(
            name='ألف',
            char='ا',
            width_ratio=0.15,  # ضيق جداً (عمودي)
            path_points=[
                (0.5, 0.1),   # البداية من الأعلى
                (0.5, 0.9),   # النهاية في الأسفل
            ],
            stroke_width_ratio=0.08,  # سمك معتدل
            dots=[],  # لا نقاط
            notes="خط عمودي مستقيم من الأعلى للأسفل، بدون انحناء"
        )
        
        # ===== حرف الباء (ب) =====
        self.letter_specs['ب'] = LetterSpec(
            name='باء',
            char='ب',
            width_ratio=1.0,  # عريض
            path_points=[
                (0.9, 0.3),   # البداية من اليمين (سن)
                (0.9, 0.5),   # نزول السن
                (0.9, 0.5),   # بداية الطاسة
                (0.5, 0.7),   # قاع الطاسة
                (0.1, 0.5),   # نهاية الطاسة يسار
            ],
            stroke_width_ratio=0.06,
            dots=[(0.5, 0.85, 'تحت')],  # نقطة واحدة تحت
            notes="طاسة مع سن في اليمين، نقطة واحدة تحت"
        )
        
        # ===== حرف التاء (ت) =====
        self.letter_specs['ت'] = LetterSpec(
            name='تاء',
            char='ت',
            width_ratio=1.0,
            path_points=[
                (0.9, 0.3),
                (0.9, 0.5),
                (0.9, 0.5),
                (0.5, 0.7),
                (0.1, 0.5),
            ],
            stroke_width_ratio=0.06,
            dots=[(0.4, 0.15, 'فوق'), (0.6, 0.15, 'فوق')],  # نقطتان فوق
            notes="مثل الباء لكن بنقطتين فوق"
        )
        
        # ===== حرف الثاء (ث) =====
        self.letter_specs['ث'] = LetterSpec(
            name='ثاء',
            char='ث',
            width_ratio=1.0,
            path_points=[
                (0.9, 0.3),
                (0.9, 0.5),
                (0.9, 0.5),
                (0.5, 0.7),
                (0.1, 0.5),
            ],
            stroke_width_ratio=0.06,
            dots=[(0.35, 0.15, 'فوق'), (0.5, 0.08, 'فوق'), (0.65, 0.15, 'فوق')],
            notes="مثل الباء لكن بثلاث نقاط فوق"
        )
        
        # ===== حرف النون (ن) =====
        self.letter_specs['ن'] = LetterSpec(
            name='نون',
            char='ن',
            width_ratio=0.8,
            path_points=[
                (0.9, 0.4),   # بداية الطاسة يمين
                (0.5, 0.7),   # قاع الطاسة
                (0.1, 0.4),   # نهاية الطاسة يسار
            ],
            stroke_width_ratio=0.06,
            dots=[(0.5, 0.25, 'فوق')],  # نقطة فوق
            notes="طاسة مفتوحة مع نقطة فوق"
        )
        
        # ===== حرف الميم (م) =====
        self.letter_specs['م'] = LetterSpec(
            name='ميم',
            char='م',
            width_ratio=0.6,
            path_points=[
                (0.7, 0.3),   # بداية الدائرة
                (0.9, 0.5),   # يمين الدائرة
                (0.7, 0.7),   # أسفل الدائرة
                (0.5, 0.5),   # يسار الدائرة
                (0.7, 0.3),   # إغلاق الدائرة
                (0.3, 0.9),   # الذيل
            ],
            stroke_width_ratio=0.06,
            dots=[],
            notes="دائرة صغيرة مع ذيل ينزل"
        )
        
        # ===== حرف اللام (ل) =====
        self.letter_specs['ل'] = LetterSpec(
            name='لام',
            char='ل',
            width_ratio=0.4,
            path_points=[
                (0.6, 0.1),   # قمة اللام
                (0.6, 0.6),   # نزول عمودي
                (0.3, 0.8),   # انحناء يسار
                (0.1, 0.7),   # نهاية
            ],
            stroke_width_ratio=0.07,
            dots=[],
            notes="خط عمودي طويل مع انحناء في الأسفل لليسار"
        )
        
        # ===== حرف الهاء (ه) =====
        self.letter_specs['ه'] = LetterSpec(
            name='هاء',
            char='ه',
            width_ratio=0.5,
            path_points=[
                (0.7, 0.3),
                (0.9, 0.5),
                (0.7, 0.7),
                (0.3, 0.7),
                (0.1, 0.5),
                (0.3, 0.3),
                (0.7, 0.3),
            ],
            stroke_width_ratio=0.05,
            dots=[],
            notes="شكل بيضاوي مغلق"
        )
        
        # ===== حرف الواو (و) =====
        self.letter_specs['و'] = LetterSpec(
            name='واو',
            char='و',
            width_ratio=0.5,
            path_points=[
                (0.6, 0.2),   # رأس الواو
                (0.8, 0.35),
                (0.6, 0.5),
                (0.4, 0.35),
                (0.6, 0.2),   # إغلاق الرأس
                (0.5, 0.5),   # بداية الذيل
                (0.3, 0.9),   # نهاية الذيل
            ],
            stroke_width_ratio=0.06,
            dots=[],
            notes="رأس دائري صغير مع ذيل ينزل"
        )
        
        # ===== حرف الياء (ي) =====
        self.letter_specs['ي'] = LetterSpec(
            name='ياء',
            char='ي',
            width_ratio=0.9,
            path_points=[
                (0.9, 0.3),
                (0.5, 0.5),
                (0.1, 0.3),
                (0.3, 0.7),
                (0.5, 0.9),
            ],
            stroke_width_ratio=0.06,
            dots=[(0.4, 0.75, 'تحت'), (0.6, 0.75, 'تحت')],
            notes="طاسة مع ذيل ونقطتين تحت"
        )
    
    def _load_learned_letters(self):
        """تحميل الحروف المُتقنة"""
        learned_file = LEARNED_DIR / "learned_letters.json"
        if learned_file.exists():
            with open(learned_file, 'r', encoding='utf-8') as f:
                self.learned_letters = json.load(f)
    
    def _save_learned_letters(self):
        """حفظ الحروف المُتقنة"""
        learned_file = LEARNED_DIR / "learned_letters.json"
        with open(learned_file, 'w', encoding='utf-8') as f:
            json.dump(self.learned_letters, f, ensure_ascii=False, indent=2)
    
    def draw_letter(self, char: str, attempt: int = 1) -> Tuple[str, dict]:
        """
        رسم حرف وإرجاع الصورة مع تقرير
        """
        if char not in self.letter_specs:
            return None, {"error": f"الحرف '{char}' غير معرّف بعد"}
        
        spec = self.letter_specs[char]
        
        # إنشاء الصورة
        size = self.canvas_size
        img = Image.new('RGB', (size, size), (255, 255, 250))
        draw = ImageDraw.Draw(img)
        
        # حساب الأبعاد
        margin = size * 0.15
        available_width = size - 2 * margin
        available_height = size - 2 * margin
        
        letter_width = available_height * spec.width_ratio
        letter_height = available_height
        
        # موقع الحرف (وسط الصورة)
        start_x = (size - letter_width) / 2
        start_y = margin
        
        # تحويل النقاط النسبية لنقاط فعلية
        actual_points = []
        for px, py in spec.path_points:
            ax = start_x + px * letter_width
            ay = start_y + py * letter_height
            actual_points.append((ax, ay))
        
        # سمك الخط
        stroke_width = max(3, int(size * spec.stroke_width_ratio))
        
        # رسم المسار
        if len(actual_points) >= 2:
            # رسم خطوط متصلة
            for i in range(len(actual_points) - 1):
                p1 = actual_points[i]
                p2 = actual_points[i + 1]
                draw.line([p1, p2], fill=(20, 20, 30), width=stroke_width)
            
            # تنعيم النهايات
            for point in actual_points:
                r = stroke_width // 2
                draw.ellipse([point[0]-r, point[1]-r, point[0]+r, point[1]+r], 
                           fill=(20, 20, 30))
        
        # رسم النقاط
        dot_radius = max(4, int(size * 0.025))
        for dx, dy, pos in spec.dots:
            dot_x = start_x + dx * letter_width
            dot_y = start_y + dy * letter_height
            
            # رسم النقطة كمعين صغير
            points = [
                (dot_x, dot_y - dot_radius),
                (dot_x + dot_radius * 0.7, dot_y),
                (dot_x, dot_y + dot_radius),
                (dot_x - dot_radius * 0.7, dot_y)
            ]
            draw.polygon(points, fill=(20, 20, 30))
        
        # إضافة معلومات
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        except:
            font = ImageFont.load_default()
        
        draw.text((10, size - 25), f"Attempt: {attempt} | Letter: {spec.name}", 
                 fill=(100, 100, 100), font=font)
        
        # حفظ الصورة
        import time
        filename = f"letter_{char}_{attempt}_{int(time.time())}.png"
        filepath = OUTPUT_DIR / filename
        img.save(filepath)
        
        # تقرير
        report = {
            "char": char,
            "name": spec.name,
            "attempt": attempt,
            "filepath": str(filepath),
            "specs_used": {
                "width_ratio": spec.width_ratio,
                "stroke_width": stroke_width,
                "points_count": len(spec.path_points),
                "dots_count": len(spec.dots)
            }
        }
        
        return str(filepath), report
    
    def analyze_and_improve(self, char: str, feedback: str) -> dict:
        """
        تحليل الخطأ وتحسين المواصفات
        
        Args:
            char: الحرف
            feedback: الملاحظات (مثل: "سميك جداً"، "قصير"، "منحني كثيراً")
        """
        if char not in self.letter_specs:
            return {"error": "الحرف غير موجود"}
        
        spec = self.letter_specs[char]
        changes = []
        
        feedback = feedback.lower()
        
        # تحليل الملاحظات وتطبيق التحسينات
        if "سميك" in feedback or "عريض" in feedback:
            old_val = spec.stroke_width_ratio
            spec.stroke_width_ratio *= 0.7
            changes.append(f"تقليل السمك من {old_val:.3f} إلى {spec.stroke_width_ratio:.3f}")
        
        if "رفيع" in feedback or "رقيق" in feedback:
            old_val = spec.stroke_width_ratio
            spec.stroke_width_ratio *= 1.3
            changes.append(f"زيادة السمك من {old_val:.3f} إلى {spec.stroke_width_ratio:.3f}")
        
        if "قصير" in feedback:
            # تمديد النقاط عمودياً
            new_points = []
            for px, py in spec.path_points:
                new_py = py * 0.9 + 0.05  # تمديد
                new_points.append((px, new_py))
            spec.path_points = new_points
            changes.append("تمديد الحرف عمودياً")
        
        if "طويل" in feedback:
            new_points = []
            for px, py in spec.path_points:
                new_py = py * 1.1 - 0.05
                new_points.append((px, max(0.05, min(0.95, new_py))))
            spec.path_points = new_points
            changes.append("تقصير الحرف عمودياً")
        
        if "ضيق" in feedback:
            old_val = spec.width_ratio
            spec.width_ratio *= 1.3
            changes.append(f"توسيع الحرف من {old_val:.2f} إلى {spec.width_ratio:.2f}")
        
        if "واسع" in feedback or "عريض" in feedback and "خط" not in feedback:
            old_val = spec.width_ratio
            spec.width_ratio *= 0.8
            changes.append(f"تضييق الحرف من {old_val:.2f} إلى {spec.width_ratio:.2f}")
        
        if "مائل" in feedback:
            # تصحيح الميل
            new_points = []
            for px, py in spec.path_points:
                # توحيد الإحداثي الأفقي للنقاط العمودية
                new_points.append((0.5, py))
            spec.path_points = new_points
            changes.append("تصحيح الميل - جعل الحرف عمودياً")
        
        # تحديث المواصفات
        self.letter_specs[char] = spec
        
        return {
            "char": char,
            "changes": changes,
            "new_specs": {
                "width_ratio": spec.width_ratio,
                "stroke_width_ratio": spec.stroke_width_ratio,
                "points_count": len(spec.path_points)
            }
        }
    
    def mark_as_learned(self, char: str):
        """تسجيل الحرف كمُتقن"""
        if char in self.letter_specs:
            spec = self.letter_specs[char]
            self.learned_letters[char] = {
                "name": spec.name,
                "width_ratio": spec.width_ratio,
                "stroke_width_ratio": spec.stroke_width_ratio,
                "path_points": spec.path_points,
                "dots": spec.dots
            }
            self._save_learned_letters()
            return True
        return False
    
    def draw_word(self, word: str) -> Tuple[str, dict]:
        """
        رسم كلمة كاملة
        """
        if not word:
            return None, {"error": "الكلمة فارغة"}
        
        # حساب عرض الكلمة
        total_width = 0
        letter_widths = []
        
        for char in word:
            if char in self.letter_specs:
                w = self.letter_specs[char].width_ratio
            else:
                w = 0.5  # افتراضي
            letter_widths.append(w)
            total_width += w
        
        # إضافة مسافات بين الحروف
        spacing = 0.1
        total_width += spacing * (len(word) - 1)
        
        # حجم الصورة
        height = self.canvas_size
        width = int(height * total_width * 1.2)
        width = max(width, self.canvas_size)
        
        img = Image.new('RGB', (width, height), (255, 255, 250))
        draw = ImageDraw.Draw(img)
        
        # رسم الحروف من اليمين لليسار
        margin = height * 0.15
        letter_height = height - 2 * margin
        
        x_pos = width - margin  # نبدأ من اليمين
        
        for i, char in enumerate(word):
            if char not in self.letter_specs:
                x_pos -= letter_height * 0.5
                continue
            
            spec = self.letter_specs[char]
            letter_width = letter_height * spec.width_ratio
            
            # رسم الحرف
            x_pos -= letter_width
            
            # تحويل النقاط
            actual_points = []
            for px, py in spec.path_points:
                ax = x_pos + px * letter_width
                ay = margin + py * letter_height
                actual_points.append((ax, ay))
            
            stroke_width = max(3, int(height * spec.stroke_width_ratio))
            
            # رسم المسار
            if len(actual_points) >= 2:
                for j in range(len(actual_points) - 1):
                    p1 = actual_points[j]
                    p2 = actual_points[j + 1]
                    draw.line([p1, p2], fill=(20, 20, 30), width=stroke_width)
                
                for point in actual_points:
                    r = stroke_width // 2
                    draw.ellipse([point[0]-r, point[1]-r, point[0]+r, point[1]+r], 
                               fill=(20, 20, 30))
            
            # رسم النقاط
            dot_radius = max(4, int(height * 0.025))
            for dx, dy, pos in spec.dots:
                dot_x = x_pos + dx * letter_width
                dot_y = margin + dy * letter_height
                points = [
                    (dot_x, dot_y - dot_radius),
                    (dot_x + dot_radius * 0.7, dot_y),
                    (dot_x, dot_y + dot_radius),
                    (dot_x - dot_radius * 0.7, dot_y)
                ]
                draw.polygon(points, fill=(20, 20, 30))
            
            x_pos -= letter_height * spacing
        
        # حفظ الصورة
        import time
        filename = f"word_{word}_{int(time.time())}.png"
        filepath = OUTPUT_DIR / filename
        img.save(filepath)
        
        return str(filepath), {"word": word, "filepath": str(filepath)}
    
    def get_status(self) -> dict:
        """الحصول على حالة التعلم"""
        return {
            "total_letters_defined": len(self.letter_specs),
            "letters_learned": len(self.learned_letters),
            "defined_letters": list(self.letter_specs.keys()),
            "learned_letters": list(self.learned_letters.keys()),
            "remaining": [c for c in self.letter_specs.keys() if c not in self.learned_letters]
        }


def test_learner():
    """اختبار نظام التعلم"""
    print("=" * 60)
    print("🎓 نظام التعلم التدريجي للحروف العربية")
    print("=" * 60)
    
    learner = ArabicLetterLearner(canvas_size=400)
    
    # حالة النظام
    status = learner.get_status()
    print(f"\n📊 الحالة:")
    print(f"   الحروف المُعرَّفة: {status['total_letters_defined']}")
    print(f"   الحروف المُتقنة: {status['letters_learned']}")
    
    # اختبار رسم حرف الألف
    print("\n--- اختبار حرف الألف ---")
    filepath, report = learner.draw_letter('ا', attempt=1)
    print(f"✅ تم رسم الحرف: {filepath}")
    print(f"   المواصفات: {report['specs_used']}")
    
    # اختبار رسم حرف الباء
    print("\n--- اختبار حرف الباء ---")
    filepath, report = learner.draw_letter('ب', attempt=1)
    print(f"✅ تم رسم الحرف: {filepath}")
    
    # اختبار رسم حرف النون
    print("\n--- اختبار حرف النون ---")
    filepath, report = learner.draw_letter('ن', attempt=1)
    print(f"✅ تم رسم الحرف: {filepath}")
    
    # اختبار رسم كلمة
    print("\n--- اختبار كلمة 'الله' ---")
    filepath, report = learner.draw_word('الله')
    print(f"✅ تم رسم الكلمة: {filepath}")
    
    # اختبار كلمة أخرى
    print("\n--- اختبار كلمة 'نون' ---")
    filepath, report = learner.draw_word('نون')
    print(f"✅ تم رسم الكلمة: {filepath}")
    
    print(f"\n{'=' * 60}")
    print(f"📁 المجلد: {OUTPUT_DIR}")
    
    return learner


if __name__ == "__main__":
    test_learner()

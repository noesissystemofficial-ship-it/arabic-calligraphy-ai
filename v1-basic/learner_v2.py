#!/usr/bin/env python3
"""
🎓 نظام التعلم التدريجي للحروف العربية - الإصدار 2
===================================================
التصحيحات:
1. تقليل سمك الخط
2. استخدام منحنيات بيزيه للحروف المنحنية
3. مسارات صحيحة للحروف
4. نقاط أفضل
"""

import os
import math
from pathlib import Path
from PIL import Image, ImageDraw
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
import json

BASE_DIR = Path("/home/ubuntu/arabic-learner-bot")
OUTPUT_DIR = BASE_DIR / "outputs_v2"
LEARNED_DIR = BASE_DIR / "learned"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LEARNED_DIR.mkdir(parents=True, exist_ok=True)


def bezier_curve(p0, p1, p2, p3, steps=20):
    """حساب منحنى بيزيه التكعيبي"""
    points = []
    for t in [i / steps for i in range(steps + 1)]:
        x = (1-t)**3 * p0[0] + 3*(1-t)**2*t * p1[0] + 3*(1-t)*t**2 * p2[0] + t**3 * p3[0]
        y = (1-t)**3 * p0[1] + 3*(1-t)**2*t * p1[1] + 3*(1-t)*t**2 * p2[1] + t**3 * p3[1]
        points.append((x, y))
    return points


def quadratic_bezier(p0, p1, p2, steps=15):
    """حساب منحنى بيزيه التربيعي"""
    points = []
    for t in [i / steps for i in range(steps + 1)]:
        x = (1-t)**2 * p0[0] + 2*(1-t)*t * p1[0] + t**2 * p2[0]
        y = (1-t)**2 * p0[1] + 2*(1-t)*t * p1[1] + t**2 * p2[1]
        points.append((x, y))
    return points


class ArabicLetterLearnerV2:
    """نظام تعلم محسّن"""
    
    def __init__(self, canvas_size: int = 400):
        self.canvas_size = canvas_size
        self.stroke_width = 4  # سمك أقل
        self.letter_color = (30, 30, 40)
        self.bg_color = (255, 255, 250)
        self.learned_letters = {}
    
    def draw_alef(self, draw, x, y, height):
        """
        رسم حرف الألف (ا)
        خط عمودي مستقيم بسيط
        """
        width = height * 0.08  # ضيق جداً
        
        # خط عمودي من الأعلى للأسفل
        top = (x + width/2, y)
        bottom = (x + width/2, y + height)
        
        # رسم الخط مع سمك متغير (أسمك في الأعلى)
        for i in range(20):
            t = i / 20
            py = y + t * height
            # السمك يتناقص قليلاً نحو الأسفل
            sw = self.stroke_width * (1.2 - t * 0.4)
            draw.ellipse([x + width/2 - sw/2, py - sw/2, 
                         x + width/2 + sw/2, py + sw/2], 
                        fill=self.letter_color)
        
        return width
    
    def draw_ba(self, draw, x, y, height):
        """
        رسم حرف الباء (ب)
        طاسة مع سن في اليمين ونقطة تحت
        """
        width = height * 0.8
        
        # السن (الجزء العمودي في اليمين)
        sen_x = x + width - width * 0.1
        sen_top = y + height * 0.3
        sen_bottom = y + height * 0.55
        
        for i in range(10):
            t = i / 10
            py = sen_top + t * (sen_bottom - sen_top)
            sw = self.stroke_width * (1 - t * 0.3)
            draw.ellipse([sen_x - sw/2, py - sw/2, sen_x + sw/2, py + sw/2], 
                        fill=self.letter_color)
        
        # الطاسة (منحنى من اليمين لليسار)
        p0 = (sen_x, sen_bottom)
        p1 = (x + width * 0.7, y + height * 0.75)
        p2 = (x + width * 0.3, y + height * 0.75)
        p3 = (x + width * 0.05, y + height * 0.5)
        
        curve_points = bezier_curve(p0, p1, p2, p3, steps=25)
        for i, pt in enumerate(curve_points):
            sw = self.stroke_width
            draw.ellipse([pt[0] - sw/2, pt[1] - sw/2, pt[0] + sw/2, pt[1] + sw/2], 
                        fill=self.letter_color)
        
        # النقطة تحت
        dot_x = x + width * 0.5
        dot_y = y + height * 0.88
        dot_r = self.stroke_width * 1.2
        draw.ellipse([dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r], 
                    fill=self.letter_color)
        
        return width
    
    def draw_ta(self, draw, x, y, height):
        """
        رسم حرف التاء (ت)
        مثل الباء لكن بنقطتين فوق
        """
        width = self.draw_ba_shape(draw, x, y, height)
        
        # نقطتان فوق
        dot_r = self.stroke_width * 1.0
        dot_y = y + height * 0.15
        
        draw.ellipse([x + width * 0.4 - dot_r, dot_y - dot_r, 
                     x + width * 0.4 + dot_r, dot_y + dot_r], 
                    fill=self.letter_color)
        draw.ellipse([x + width * 0.6 - dot_r, dot_y - dot_r, 
                     x + width * 0.6 + dot_r, dot_y + dot_r], 
                    fill=self.letter_color)
        
        return width
    
    def draw_ba_shape(self, draw, x, y, height):
        """رسم شكل الباء بدون نقطة"""
        width = height * 0.8
        
        sen_x = x + width - width * 0.1
        sen_top = y + height * 0.3
        sen_bottom = y + height * 0.55
        
        for i in range(10):
            t = i / 10
            py = sen_top + t * (sen_bottom - sen_top)
            sw = self.stroke_width * (1 - t * 0.3)
            draw.ellipse([sen_x - sw/2, py - sw/2, sen_x + sw/2, py + sw/2], 
                        fill=self.letter_color)
        
        p0 = (sen_x, sen_bottom)
        p1 = (x + width * 0.7, y + height * 0.75)
        p2 = (x + width * 0.3, y + height * 0.75)
        p3 = (x + width * 0.05, y + height * 0.5)
        
        curve_points = bezier_curve(p0, p1, p2, p3, steps=25)
        for pt in curve_points:
            sw = self.stroke_width
            draw.ellipse([pt[0] - sw/2, pt[1] - sw/2, pt[0] + sw/2, pt[1] + sw/2], 
                        fill=self.letter_color)
        
        return width
    
    def draw_noon(self, draw, x, y, height):
        """
        رسم حرف النون (ن)
        طاسة مفتوحة مع نقطة فوق
        """
        width = height * 0.7
        
        # الطاسة
        p0 = (x + width * 0.95, y + height * 0.45)
        p1 = (x + width * 0.7, y + height * 0.7)
        p2 = (x + width * 0.3, y + height * 0.7)
        p3 = (x + width * 0.05, y + height * 0.45)
        
        curve_points = bezier_curve(p0, p1, p2, p3, steps=25)
        for pt in curve_points:
            sw = self.stroke_width
            draw.ellipse([pt[0] - sw/2, pt[1] - sw/2, pt[0] + sw/2, pt[1] + sw/2], 
                        fill=self.letter_color)
        
        # النقطة فوق
        dot_x = x + width * 0.5
        dot_y = y + height * 0.25
        dot_r = self.stroke_width * 1.2
        draw.ellipse([dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r], 
                    fill=self.letter_color)
        
        return width
    
    def draw_lam(self, draw, x, y, height):
        """
        رسم حرف اللام (ل)
        خط عمودي طويل مع انحناء في الأسفل
        """
        width = height * 0.35
        
        # الجزء العمودي
        top_x = x + width * 0.7
        for i in range(15):
            t = i / 15
            py = y + height * 0.1 + t * height * 0.5
            sw = self.stroke_width * (1.1 - t * 0.2)
            draw.ellipse([top_x - sw/2, py - sw/2, top_x + sw/2, py + sw/2], 
                        fill=self.letter_color)
        
        # الانحناء في الأسفل
        p0 = (top_x, y + height * 0.6)
        p1 = (top_x - width * 0.2, y + height * 0.75)
        p2 = (x + width * 0.2, y + height * 0.7)
        
        curve_points = quadratic_bezier(p0, p1, p2, steps=15)
        for pt in curve_points:
            sw = self.stroke_width * 0.9
            draw.ellipse([pt[0] - sw/2, pt[1] - sw/2, pt[0] + sw/2, pt[1] + sw/2], 
                        fill=self.letter_color)
        
        return width
    
    def draw_ha(self, draw, x, y, height):
        """
        رسم حرف الهاء (ه)
        شكل بيضاوي مغلق
        """
        width = height * 0.4
        
        cx = x + width / 2
        cy = y + height * 0.5
        rx = width * 0.4
        ry = height * 0.25
        
        # رسم الشكل البيضاوي
        for angle in range(0, 360, 5):
            rad = math.radians(angle)
            px = cx + rx * math.cos(rad)
            py = cy + ry * math.sin(rad)
            sw = self.stroke_width * 0.9
            draw.ellipse([px - sw/2, py - sw/2, px + sw/2, py + sw/2], 
                        fill=self.letter_color)
        
        return width
    
    def draw_meem(self, draw, x, y, height):
        """
        رسم حرف الميم (م)
        دائرة صغيرة مع ذيل
        """
        width = height * 0.45
        
        # الدائرة
        cx = x + width * 0.6
        cy = y + height * 0.4
        r = height * 0.15
        
        for angle in range(0, 360, 8):
            rad = math.radians(angle)
            px = cx + r * math.cos(rad)
            py = cy + r * math.sin(rad)
            sw = self.stroke_width * 0.9
            draw.ellipse([px - sw/2, py - sw/2, px + sw/2, py + sw/2], 
                        fill=self.letter_color)
        
        # الذيل
        p0 = (cx - r * 0.5, cy + r * 0.8)
        p1 = (x + width * 0.3, y + height * 0.7)
        p2 = (x + width * 0.2, y + height * 0.85)
        
        curve_points = quadratic_bezier(p0, p1, p2, steps=12)
        for pt in curve_points:
            sw = self.stroke_width * 0.8
            draw.ellipse([pt[0] - sw/2, pt[1] - sw/2, pt[0] + sw/2, pt[1] + sw/2], 
                        fill=self.letter_color)
        
        return width
    
    def draw_letter(self, char: str, attempt: int = 1) -> Tuple[str, dict]:
        """رسم حرف"""
        size = self.canvas_size
        img = Image.new('RGB', (size, size), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        margin = size * 0.2
        height = size - 2 * margin
        x = margin
        y = margin
        
        # اختيار دالة الرسم
        draw_funcs = {
            'ا': self.draw_alef,
            'ب': self.draw_ba,
            'ت': self.draw_ta,
            'ن': self.draw_noon,
            'ل': self.draw_lam,
            'ه': self.draw_ha,
            'م': self.draw_meem,
        }
        
        if char in draw_funcs:
            width = draw_funcs[char](draw, x, y, height)
        else:
            return None, {"error": f"الحرف '{char}' غير معرّف"}
        
        # حفظ
        import time
        filename = f"letter_{char}_{attempt}_{int(time.time())}.png"
        filepath = OUTPUT_DIR / filename
        img.save(filepath)
        
        return str(filepath), {"char": char, "attempt": attempt}
    
    def draw_word(self, word: str) -> Tuple[str, dict]:
        """رسم كلمة"""
        # حساب العرض
        letter_heights = self.canvas_size * 0.6
        spacing = letter_heights * 0.05
        
        # تقدير العرض
        width_ratios = {
            'ا': 0.08, 'ب': 0.8, 'ت': 0.8, 'ث': 0.8,
            'ن': 0.7, 'ل': 0.35, 'ه': 0.4, 'م': 0.45,
            'و': 0.4, 'ي': 0.8
        }
        
        total_width = sum(width_ratios.get(c, 0.5) * letter_heights for c in word)
        total_width += spacing * (len(word) - 1)
        
        # حجم الصورة
        img_width = int(total_width + self.canvas_size * 0.4)
        img_height = self.canvas_size
        
        img = Image.new('RGB', (img_width, img_height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        margin_y = img_height * 0.2
        height = img_height - 2 * margin_y
        
        # رسم من اليمين لليسار
        x = img_width - img_width * 0.15
        y = margin_y
        
        draw_funcs = {
            'ا': self.draw_alef,
            'ب': self.draw_ba,
            'ت': self.draw_ta,
            'ن': self.draw_noon,
            'ل': self.draw_lam,
            'ه': self.draw_ha,
            'م': self.draw_meem,
        }
        
        for char in word:
            if char in draw_funcs:
                ratio = width_ratios.get(char, 0.5)
                letter_width = height * ratio
                x -= letter_width
                draw_funcs[char](draw, x, y, height)
                x -= spacing
        
        # حفظ
        import time
        filename = f"word_{word}_{int(time.time())}.png"
        filepath = OUTPUT_DIR / filename
        img.save(filepath)
        
        return str(filepath), {"word": word}


def test_v2():
    """اختبار الإصدار المحسّن"""
    print("=" * 60)
    print("🎓 نظام التعلم - الإصدار 2 (محسّن)")
    print("=" * 60)
    
    learner = ArabicLetterLearnerV2(canvas_size=400)
    
    # اختبار الحروف
    letters = ['ا', 'ب', 'ن', 'ل', 'م', 'ه']
    
    for char in letters:
        print(f"\n--- حرف {char} ---")
        filepath, report = learner.draw_letter(char, attempt=2)
        if filepath:
            print(f"✅ {filepath}")
    
    # اختبار كلمات
    words = ['الله', 'نون', 'لمن', 'اب']
    
    for word in words:
        print(f"\n--- كلمة '{word}' ---")
        filepath, report = learner.draw_word(word)
        if filepath:
            print(f"✅ {filepath}")
    
    print(f"\n{'=' * 60}")
    print(f"📁 المجلد: {OUTPUT_DIR}")


if __name__ == "__main__":
    test_v2()

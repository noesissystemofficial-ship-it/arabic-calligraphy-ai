#!/usr/bin/env python3
"""
🎓 نظام تعلم الحروف العربية - البداية من الصفر
==============================================
المبدأ: البساطة أولاً، ثم التحسين التدريجي
"""

from PIL import Image, ImageDraw
from pathlib import Path
import math

OUTPUT_DIR = Path("/home/ubuntu/arabic-learner-bot/outputs_simple")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class SimpleArabicDrawer:
    """رسام بسيط للحروف العربية"""
    
    def __init__(self):
        self.canvas_size = 200  # صورة صغيرة
        self.margin = 40  # هامش كافي
        self.stroke = 3  # خط رفيع
        self.color = (0, 0, 0)  # أسود
        self.bg = (255, 255, 255)  # أبيض
    
    def new_canvas(self):
        """إنشاء لوحة جديدة"""
        img = Image.new('RGB', (self.canvas_size, self.canvas_size), self.bg)
        draw = ImageDraw.Draw(img)
        return img, draw
    
    def draw_alef(self):
        """
        حرف الألف (ا)
        أبسط حرف: خط عمودي مستقيم
        """
        img, draw = self.new_canvas()
        
        # حساب الموقع
        center_x = self.canvas_size // 2
        top_y = self.margin
        bottom_y = self.canvas_size - self.margin
        
        # رسم خط عمودي بسيط
        draw.line(
            [(center_x, top_y), (center_x, bottom_y)],
            fill=self.color,
            width=self.stroke
        )
        
        # حفظ
        path = OUTPUT_DIR / "alef_simple.png"
        img.save(path)
        print(f"✅ الألف: {path}")
        return path
    
    def draw_ba(self):
        """
        حرف الباء (ب)
        طاسة (قوس) + نقطة تحت
        """
        img, draw = self.new_canvas()
        
        # أبعاد الطاسة
        left = self.margin
        right = self.canvas_size - self.margin
        top = self.canvas_size // 2 - 20
        bottom = self.canvas_size // 2 + 20
        
        # رسم الطاسة (قوس)
        draw.arc(
            [left, top, right, bottom + 40],
            start=0, end=180,
            fill=self.color,
            width=self.stroke
        )
        
        # سن صغير في اليمين
        sen_x = right - 10
        sen_top = top - 20
        draw.line(
            [(sen_x, sen_top), (sen_x, top + 10)],
            fill=self.color,
            width=self.stroke
        )
        
        # نقطة تحت
        dot_x = self.canvas_size // 2
        dot_y = bottom + 30
        dot_r = 4
        draw.ellipse(
            [dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r],
            fill=self.color
        )
        
        path = OUTPUT_DIR / "ba_simple.png"
        img.save(path)
        print(f"✅ الباء: {path}")
        return path
    
    def draw_noon(self):
        """
        حرف النون (ن)
        طاسة (قوس) + نقطة فوق
        """
        img, draw = self.new_canvas()
        
        # أبعاد الطاسة
        left = self.margin
        right = self.canvas_size - self.margin
        top = self.canvas_size // 2 - 10
        bottom = self.canvas_size // 2 + 30
        
        # رسم الطاسة
        draw.arc(
            [left, top, right, bottom + 30],
            start=0, end=180,
            fill=self.color,
            width=self.stroke
        )
        
        # نقطة فوق
        dot_x = self.canvas_size // 2
        dot_y = top - 15
        dot_r = 4
        draw.ellipse(
            [dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r],
            fill=self.color
        )
        
        path = OUTPUT_DIR / "noon_simple.png"
        img.save(path)
        print(f"✅ النون: {path}")
        return path
    
    def draw_lam(self):
        """
        حرف اللام (ل)
        خط عمودي طويل + انحناء في الأسفل
        """
        img, draw = self.new_canvas()
        
        # الخط العمودي
        x = self.canvas_size // 2 + 20
        top = self.margin
        mid = self.canvas_size // 2 + 20
        
        draw.line(
            [(x, top), (x, mid)],
            fill=self.color,
            width=self.stroke
        )
        
        # الانحناء في الأسفل
        draw.arc(
            [x - 40, mid - 20, x + 20, mid + 40],
            start=270, end=360,
            fill=self.color,
            width=self.stroke
        )
        
        path = OUTPUT_DIR / "lam_simple.png"
        img.save(path)
        print(f"✅ اللام: {path}")
        return path
    
    def draw_meem(self):
        """
        حرف الميم (م)
        دائرة صغيرة + ذيل
        """
        img, draw = self.new_canvas()
        
        # الدائرة
        cx = self.canvas_size // 2 + 20
        cy = self.canvas_size // 2 - 10
        r = 20
        
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=self.color,
            width=self.stroke
        )
        
        # الذيل
        tail_start = (cx - r + 5, cy + r - 5)
        tail_end = (cx - r - 20, cy + r + 30)
        draw.line(
            [tail_start, tail_end],
            fill=self.color,
            width=self.stroke
        )
        
        path = OUTPUT_DIR / "meem_simple.png"
        img.save(path)
        print(f"✅ الميم: {path}")
        return path
    
    def draw_ha(self):
        """
        حرف الهاء (ه)
        شكل بيضاوي
        """
        img, draw = self.new_canvas()
        
        cx = self.canvas_size // 2
        cy = self.canvas_size // 2
        rx = 30
        ry = 20
        
        draw.ellipse(
            [cx - rx, cy - ry, cx + rx, cy + ry],
            outline=self.color,
            width=self.stroke
        )
        
        path = OUTPUT_DIR / "ha_simple.png"
        img.save(path)
        print(f"✅ الهاء: {path}")
        return path
    
    def draw_all(self):
        """رسم كل الحروف"""
        print("=" * 50)
        print("🎓 رسم الحروف العربية - البداية البسيطة")
        print("=" * 50)
        
        self.draw_alef()
        self.draw_ba()
        self.draw_noon()
        self.draw_lam()
        self.draw_meem()
        self.draw_ha()
        
        print("=" * 50)
        print(f"📁 المجلد: {OUTPUT_DIR}")


if __name__ == "__main__":
    drawer = SimpleArabicDrawer()
    drawer.draw_all()

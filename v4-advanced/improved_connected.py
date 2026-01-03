#!/usr/bin/env python3
"""
نظام الخط العربي المحسّن - كلمات واضحة ومقروءة
==============================================
- مسارات محسّنة لكل كلمة
- حروف مميزة وواضحة
- ربط طبيعي
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
from typing import List, Tuple, Optional

# ==================== الإعدادات ====================
BG = (250, 246, 238)
INK = (15, 10, 5)

# ==================== الكلمات الخاصة المحسّنة ====================

def draw_allah(draw, cx, cy, scale=1.0):
    """رسم لفظ الجلالة - الله"""
    s = scale
    
    # الألف - خط عمودي طويل على اليمين
    alif_pts = [
        (cx, cy - 60*s),
        (cx, cy + 20*s),
    ]
    stroke(draw, alif_pts, 16*s)
    
    # اللام الأولى - خط عمودي طويل
    lam1_pts = [
        (cx - 35*s, cy - 55*s),
        (cx - 35*s, cy + 15*s),
    ]
    stroke(draw, lam1_pts, 14*s)
    
    # اللام الثانية - خط عمودي طويل
    lam2_pts = [
        (cx - 65*s, cy - 55*s),
        (cx - 65*s, cy + 15*s),
    ]
    stroke(draw, lam2_pts, 14*s)
    
    # خط الربط الأفقي بين اللامين
    connect_pts = [
        (cx - 5*s, cy + 15*s),
        (cx - 95*s, cy + 15*s),
    ]
    stroke(draw, connect_pts, 10*s)
    
    # الهاء - دائرة/بيضة على اليسار
    haa_pts = []
    for t in np.linspace(0, 2*np.pi, 25):
        x = cx - 115*s + 25*s * np.cos(t)
        y = cy + 5*s + 20*s * np.sin(t)
        haa_pts.append((x, y))
    stroke(draw, haa_pts, 12*s)


def draw_muhammad(draw, cx, cy, scale=1.0):
    """رسم اسم محمد - مسار متصل"""
    s = scale
    
    # مسار متصل واحد لكلمة محمد
    # نبدأ من الميم الأولى على اليمين
    full_path = [
        # الميم الأولى - قوس علوي
        (cx + 5*s, cy - 5*s),
        (cx - 10*s, cy - 15*s),
        (cx - 25*s, cy - 5*s),
        (cx - 20*s, cy + 10*s),
        (cx - 5*s, cy + 5*s),
        # خط الربط للحاء
        (cx - 30*s, cy + 5*s),
        # الحاء - شكل مفتوح
        (cx - 45*s, cy - 5*s),
        (cx - 60*s, cy + 15*s),
        (cx - 80*s, cy + 20*s),
        (cx - 95*s, cy + 5*s),
        (cx - 85*s, cy - 15*s),
        (cx - 65*s, cy - 10*s),
        # خط الربط للميم الثانية
        (cx - 100*s, cy + 5*s),
        # الميم الثانية - قوس
        (cx - 115*s, cy - 5*s),
        (cx - 130*s, cy - 15*s),
        (cx - 145*s, cy - 5*s),
        (cx - 140*s, cy + 10*s),
        (cx - 125*s, cy + 5*s),
        # خط الربط للدال
        (cx - 155*s, cy + 5*s),
        # الدال - منحنى مائل
        (cx - 170*s, cy - 10*s),
        (cx - 190*s, cy + 5*s),
        (cx - 205*s, cy + 25*s),
    ]
    stroke(draw, full_path, 13*s)
    
    # ذيل الميم الأولى
    stroke(draw, [(cx - 15*s, cy + 10*s), (cx - 15*s, cy + 35*s)], 9*s)
    
    # ذيل الميم الثانية
    stroke(draw, [(cx - 135*s, cy + 10*s), (cx - 135*s, cy + 35*s)], 9*s)


def draw_bism(draw, cx, cy, scale=1.0):
    """رسم كلمة بسم"""
    s = scale
    
    # الباء - قوس أفقي
    baa_pts = [
        (cx, cy),
        (cx - 25*s, cy + 15*s),
        (cx - 50*s, cy + 18*s),
        (cx - 70*s, cy + 10*s),
    ]
    stroke(draw, baa_pts, 12*s)
    # نقطة الباء
    dot(draw, cx - 35*s, cy + 40*s, 12*s)
    
    # السين - ثلاث أسنان
    sin_pts = [
        (cx - 75*s, cy + 5*s),
        (cx - 85*s, cy - 20*s),
        (cx - 95*s, cy + 5*s),
        (cx - 105*s, cy - 20*s),
        (cx - 115*s, cy + 5*s),
        (cx - 125*s, cy - 20*s),
        (cx - 140*s, cy + 5*s),
    ]
    stroke(draw, sin_pts, 11*s)
    
    # الميم - دائرة مع ذيل
    meem_pts = []
    for t in np.linspace(0, 2*np.pi, 20):
        x = cx - 165*s + 18*s * np.cos(t)
        y = cy + 18*s * np.sin(t)
        meem_pts.append((x, y))
    stroke(draw, meem_pts, 10*s)
    # ذيل الميم
    stroke(draw, [(cx - 165*s, cy + 18*s), (cx - 165*s, cy + 45*s)], 9*s)


def draw_rasool(draw, cx, cy, scale=1.0):
    """رسم كلمة رسول"""
    s = scale
    
    # الراء - منحنى نازل
    raa_pts = [
        (cx, cy - 10*s),
        (cx - 15*s, cy + 5*s),
        (cx - 25*s, cy + 25*s),
        (cx - 30*s, cy + 50*s),
    ]
    stroke(draw, raa_pts, 12*s)
    
    # السين - ثلاث أسنان
    sin_pts = [
        (cx - 50*s, cy),
        (cx - 60*s, cy - 25*s),
        (cx - 70*s, cy),
        (cx - 80*s, cy - 25*s),
        (cx - 90*s, cy),
        (cx - 100*s, cy - 25*s),
        (cx - 115*s, cy),
    ]
    stroke(draw, sin_pts, 11*s)
    
    # الواو - شكل دائري مع ذيل
    waw_pts = [
        (cx - 130*s, cy - 10*s),
        (cx - 140*s, cy + 5*s),
        (cx - 150*s, cy + 15*s),
        (cx - 145*s, cy + 25*s),
        (cx - 135*s, cy + 15*s),
        (cx - 140*s, cy + 5*s),
    ]
    stroke(draw, waw_pts, 10*s)
    # ذيل الواو
    stroke(draw, [(cx - 145*s, cy + 25*s), (cx - 160*s, cy + 50*s)], 9*s)
    
    # اللام - خط عمودي طويل
    lam_pts = [
        (cx - 180*s, cy - 50*s),
        (cx - 180*s, cy + 10*s),
        (cx - 200*s, cy + 15*s),
    ]
    stroke(draw, lam_pts, 13*s)


# ==================== دوال الرسم الأساسية ====================

def smooth(pts: List[Tuple], n: int = 12) -> List[Tuple]:
    if len(pts) < 3:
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


def stroke(draw: ImageDraw.Draw, pts: List[Tuple], base_w: float = 14) -> None:
    if len(pts) < 2:
        return
    
    sm = smooth(pts) if len(pts) >= 3 else pts
    pen_angle = math.radians(55)
    
    for i in range(len(sm) - 1):
        p1, p2 = sm[i], sm[i+1]
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        dir_angle = math.atan2(dy, dx)
        
        af = abs(math.sin(dir_angle - pen_angle))
        prog = i / max(1, len(sm) - 1)
        
        if prog < 0.1:
            pres = 0.7 + prog * 3
        elif prog > 0.85:
            pres = 1.0 - (prog - 0.85) * 3
        else:
            pres = 1.0
        
        w = int(base_w * (0.4 + 0.6 * af) * pres)
        w = max(3, w)
        
        draw.line([p1, p2], fill=INK, width=w)
        
        if w > 4:
            r = w // 2
            draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=INK)


def dot(draw: ImageDraw.Draw, x: float, y: float, s: float) -> None:
    r = s / 2
    draw.ellipse([x-r, y-r, x+r, y+r], fill=INK)


def effects(img: Image.Image) -> Image.Image:
    blurred = img.filter(ImageFilter.GaussianBlur(0.5))
    return ImageEnhance.Contrast(blurred).enhance(1.1)


# ==================== النظام الرئيسي ====================

class ImprovedArabicSystem:
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/improved_connected_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def render_word(self, word: str) -> Image.Image:
        """رسم كلمة"""
        if word == 'الله':
            img = Image.new('RGB', (300, 180), BG)
            draw = ImageDraw.Draw(img)
            draw_allah(draw, 200, 90, 1.0)
            return effects(img)
        
        elif word == 'محمد':
            img = Image.new('RGB', (320, 160), BG)
            draw = ImageDraw.Draw(img)
            draw_muhammad(draw, 260, 70, 1.0)
            return effects(img)
        
        elif word == 'بسم':
            img = Image.new('RGB', (280, 150), BG)
            draw = ImageDraw.Draw(img)
            draw_bism(draw, 220, 60, 1.0)
            return effects(img)
        
        elif word == 'رسول':
            img = Image.new('RGB', (320, 160), BG)
            draw = ImageDraw.Draw(img)
            draw_rasool(draw, 270, 80, 1.0)
            return effects(img)
        
        else:
            # كلمة عادية
            return self.render_generic_word(word)
    
    def render_generic_word(self, word: str) -> Image.Image:
        """رسم كلمة عادية"""
        img = Image.new('RGB', (300, 150), BG)
        draw = ImageDraw.Draw(img)
        
        # رسم بسيط للكلمات غير المعرّفة
        cx, cy = 250, 75
        for i, char in enumerate(word):
            # رسم دائرة لكل حرف
            r = 15
            draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=INK, width=3)
            cx -= 40
        
        return effects(img)
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        
        # حساب العرض
        total_w = len(words) * 250 + 100
        img = Image.new('RGB', (total_w, 200), BG)
        draw = ImageDraw.Draw(img)
        
        cx = total_w - 80
        cy = 100
        scale = 0.85
        
        for word in words:
            if word == 'الله':
                draw_allah(draw, cx, cy, scale)
                cx -= 200
            elif word == 'محمد':
                draw_muhammad(draw, cx, cy, scale)
                cx -= 250
            elif word == 'بسم':
                draw_bism(draw, cx, cy, scale)
                cx -= 220
            elif word == 'رسول':
                draw_rasool(draw, cx, cy, scale)
                cx -= 250
            else:
                # كلمة عادية - رسم بسيط
                for char in word:
                    r = 12
                    draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=INK, width=2)
                    cx -= 30
                cx -= 30
        
        return effects(img)
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي المحسّن")
        print("="*60)
        
        # الكلمات الخاصة
        special_words = ['الله', 'محمد', 'بسم', 'رسول']
        for word in special_words:
            img = self.render_word(word)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ {word}")
        
        # الجمل
        sentences = [
            'بسم الله',
            'محمد رسول الله',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.render_sentence(sentence)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        print(f"\n✅ تم في: {self.output_dir}")


def main():
    system = ImprovedArabicSystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

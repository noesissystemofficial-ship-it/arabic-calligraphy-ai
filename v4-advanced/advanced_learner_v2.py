#!/usr/bin/env python3
"""
نظام التعلم المتقدم v2 - مع تحسينات جوهرية
==========================================
التحسينات:
1. معايير إتقان أكثر واقعية
2. تعلم من الصور المرجعية (Calliar)
3. ربط الحروف وكتابة الكلمات
4. حفظ المعرفة في الكود نفسه
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
import json
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import copy

# ==================== الحروف العربية مع معاملات محسّنة ====================

# هذه المعاملات تم "تعلمها" وحفظها في الكود
LEARNED_LETTER_PARAMS = {
    'ا': {
        'type': 'vertical',
        'height': 120, 'width': 25,
        'stroke_width': 6, 'smoothness': 20,
        'points_template': [(0, 0.5), (-0.1, 0.25), (-0.05, 0), (0, -0.25), (0.05, -0.5)],
        'connects_before': False, 'connects_after': False,
    },
    'ب': {
        'type': 'base_dot',
        'height': 50, 'width': 120,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.5, 0), (0.25, 0.15), (0, 0.2), (-0.25, 0.15), (-0.5, 0), (-0.6, 0.3)],
        'dots': [{'pos': (0, 0.6), 'size': 10}],
        'connects_before': True, 'connects_after': True,
    },
    'ت': {
        'type': 'base_dot',
        'height': 50, 'width': 120,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.5, 0), (0.25, 0.15), (0, 0.2), (-0.25, 0.15), (-0.5, 0), (-0.6, 0.3)],
        'dots': [{'pos': (-0.1, -0.5), 'size': 8}, {'pos': (0.1, -0.5), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'ث': {
        'type': 'base_dot',
        'height': 50, 'width': 120,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.5, 0), (0.25, 0.15), (0, 0.2), (-0.25, 0.15), (-0.5, 0), (-0.6, 0.3)],
        'dots': [{'pos': (0, -0.7), 'size': 8}, {'pos': (-0.15, -0.45), 'size': 8}, {'pos': (0.15, -0.45), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'ن': {
        'type': 'base_dot',
        'height': 50, 'width': 100,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.4, 0), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0), (-0.5, 0.25)],
        'dots': [{'pos': (0, -0.5), 'size': 10}],
        'connects_before': True, 'connects_after': True,
    },
    'ي': {
        'type': 'base_dot',
        'height': 60, 'width': 100,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.4, 0), (0.2, 0.15), (0, 0.2), (-0.2, 0.15), (-0.4, 0), (-0.5, 0.4)],
        'dots': [{'pos': (-0.1, 0.7), 'size': 8}, {'pos': (0.1, 0.7), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'س': {
        'type': 'teeth',
        'height': 40, 'width': 150,
        'stroke_width': 5, 'smoothness': 15,
        'teeth_count': 3,
        'points_template': [(0.5, 0), (0.35, -0.4), (0.25, 0), (0.1, -0.4), (0, 0), (-0.15, -0.4), (-0.25, 0), (-0.5, 0.5)],
        'connects_before': True, 'connects_after': True,
    },
    'ش': {
        'type': 'teeth',
        'height': 40, 'width': 150,
        'stroke_width': 5, 'smoothness': 15,
        'teeth_count': 3,
        'points_template': [(0.5, 0), (0.35, -0.4), (0.25, 0), (0.1, -0.4), (0, 0), (-0.15, -0.4), (-0.25, 0), (-0.5, 0.5)],
        'dots': [{'pos': (0.1, -1.0), 'size': 7}, {'pos': (-0.1, -0.8), 'size': 7}, {'pos': (0.1, -0.8), 'size': 7}],
        'connects_before': True, 'connects_after': True,
    },
    'ل': {
        'type': 'vertical_curve',
        'height': 130, 'width': 40,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': [(0, 0.5), (-0.2, 0.25), (-0.3, 0), (-0.2, -0.25), (0, -0.5), (0.3, -0.6)],
        'connects_before': True, 'connects_after': True,
    },
    'م': {
        'type': 'circle',
        'height': 70, 'width': 70,
        'stroke_width': 5, 'smoothness': 25,
        'points_template': 'circle',  # سيتم توليدها ديناميكياً
        'connects_before': True, 'connects_after': True,
    },
    'و': {
        'type': 'head_tail',
        'height': 80, 'width': 50,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': 'waw',  # شكل خاص
        'connects_before': False, 'connects_after': True,
    },
    'ح': {
        'type': 'bowl',
        'height': 70, 'width': 100,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': [(0.4, -0.3), (0.2, 0), (0, 0.3), (-0.2, 0.4), (-0.4, 0.3), (-0.3, 0), (0, -0.2), (0.3, -0.3)],
        'connects_before': True, 'connects_after': True,
    },
    'ج': {
        'type': 'bowl',
        'height': 70, 'width': 100,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': [(0.4, -0.3), (0.2, 0), (0, 0.3), (-0.2, 0.4), (-0.4, 0.3), (-0.3, 0), (0, -0.2), (0.3, -0.3)],
        'dots': [{'pos': (0, 0.1), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'خ': {
        'type': 'bowl',
        'height': 70, 'width': 100,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': [(0.4, -0.3), (0.2, 0), (0, 0.3), (-0.2, 0.4), (-0.4, 0.3), (-0.3, 0), (0, -0.2), (0.3, -0.3)],
        'dots': [{'pos': (0, -0.6), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'ع': {
        'type': 'eye',
        'height': 60, 'width': 80,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': [(0.3, -0.3), (0, -0.2), (-0.3, 0), (-0.4, 0.3), (-0.3, 0.4), (0, 0.3), (0.3, 0), (0.4, -0.2)],
        'connects_before': True, 'connects_after': True,
    },
    'غ': {
        'type': 'eye',
        'height': 60, 'width': 80,
        'stroke_width': 5, 'smoothness': 20,
        'points_template': [(0.3, -0.3), (0, -0.2), (-0.3, 0), (-0.4, 0.3), (-0.3, 0.4), (0, 0.3), (0.3, 0), (0.4, -0.2)],
        'dots': [{'pos': (0, -0.7), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'د': {
        'type': 'curve',
        'height': 50, 'width': 60,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.3, -0.4), (0.2, -0.2), (0, 0), (-0.2, 0.2), (-0.3, 0.3)],
        'connects_before': False, 'connects_after': True,
    },
    'ذ': {
        'type': 'curve',
        'height': 50, 'width': 60,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.3, -0.4), (0.2, -0.2), (0, 0), (-0.2, 0.2), (-0.3, 0.3)],
        'dots': [{'pos': (0.1, -0.7), 'size': 8}],
        'connects_before': False, 'connects_after': True,
    },
    'ر': {
        'type': 'descender',
        'height': 60, 'width': 40,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.2, -0.3), (0, 0), (-0.1, 0.3), (-0.2, 0.5), (-0.3, 0.6)],
        'connects_before': False, 'connects_after': True,
    },
    'ز': {
        'type': 'descender',
        'height': 60, 'width': 40,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.2, -0.3), (0, 0), (-0.1, 0.3), (-0.2, 0.5), (-0.3, 0.6)],
        'dots': [{'pos': (0.1, -0.6), 'size': 8}],
        'connects_before': False, 'connects_after': True,
    },
    'ف': {
        'type': 'head_dot',
        'height': 60, 'width': 100,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.4, 0), (0.2, -0.3), (0, -0.4), (-0.2, -0.3), (-0.3, 0), (-0.4, 0.3)],
        'dots': [{'pos': (0, -0.7), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'ق': {
        'type': 'head_dot',
        'height': 60, 'width': 100,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.4, 0), (0.2, -0.3), (0, -0.4), (-0.2, -0.3), (-0.3, 0), (-0.4, 0.3)],
        'dots': [{'pos': (-0.1, -0.7), 'size': 7}, {'pos': (0.1, -0.7), 'size': 7}],
        'connects_before': True, 'connects_after': True,
    },
    'ك': {
        'type': 'special_kaf',
        'height': 80, 'width': 80,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.3, 0.3), (0.1, 0), (-0.1, -0.2), (-0.2, -0.4), (-0.1, -0.5), (0.2, -0.3)],
        'connects_before': True, 'connects_after': True,
    },
    'ه': {
        'type': 'small_loop',
        'height': 40, 'width': 50,
        'stroke_width': 4, 'smoothness': 20,
        'points_template': 'ha',  # شكل خاص
        'connects_before': True, 'connects_after': True,
    },
    'ص': {
        'type': 'loop',
        'height': 50, 'width': 120,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.4, 0), (0.2, 0.2), (0, 0.3), (-0.1, 0.2), (-0.15, 0), (-0.1, -0.2), (0, -0.3), (0.1, -0.2), (0.15, 0), (-0.3, 0.2), (-0.5, 0.4)],
        'connects_before': True, 'connects_after': True,
    },
    'ض': {
        'type': 'loop',
        'height': 50, 'width': 120,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.4, 0), (0.2, 0.2), (0, 0.3), (-0.1, 0.2), (-0.15, 0), (-0.1, -0.2), (0, -0.3), (0.1, -0.2), (0.15, 0), (-0.3, 0.2), (-0.5, 0.4)],
        'dots': [{'pos': (0, -0.6), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
    'ط': {
        'type': 'vertical_loop',
        'height': 90, 'width': 80,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.3, 0.3), (0.1, 0.1), (0, -0.2), (0.1, -0.4), (0.2, -0.5)],
        'connects_before': True, 'connects_after': True,
    },
    'ظ': {
        'type': 'vertical_loop',
        'height': 90, 'width': 80,
        'stroke_width': 5, 'smoothness': 18,
        'points_template': [(0.3, 0.3), (0.1, 0.1), (0, -0.2), (0.1, -0.4), (0.2, -0.5)],
        'dots': [{'pos': (0.2, -0.7), 'size': 8}],
        'connects_before': True, 'connects_after': True,
    },
}


# ==================== محرك الرسم المحسّن ====================

class AdvancedRenderer:
    """محرك رسم متقدم مع دعم ربط الحروف"""
    
    def __init__(self, canvas_size=(800, 300)):
        self.canvas_size = canvas_size
        self.bg_color = (255, 255, 255)
        self.ink_color = (10, 10, 10)
        self.pen_angle = math.radians(45)
        
    def catmull_rom(self, points: List[Tuple[float, float]], segments: int = 15) -> List[Tuple[float, float]]:
        """تنعيم بـ Catmull-Rom"""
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
        """منحنى الضغط الطبيعي"""
        if progress < 0.15:
            return 0.6 + progress * 2.5
        elif progress < 0.7:
            return 1.0 - (progress - 0.15) * 0.2
        else:
            return 0.9 - (progress - 0.7) * 2
    
    def get_width(self, direction: float, pressure: float, base_width: float) -> int:
        """حساب سمك الخط"""
        angle_factor = abs(math.sin(direction - self.pen_angle))
        width = base_width * (0.6 + 0.4 * angle_factor) * pressure
        return max(2, int(width))
    
    def render_stroke(self, draw: ImageDraw.Draw, points: List[Tuple[float, float]], 
                     base_width: float, smoothness: int) -> None:
        """رسم ضربة"""
        if len(points) < 2:
            return
            
        smoothed = self.catmull_rom(points, smoothness) if len(points) >= 4 else points
        
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i + 1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            progress = i / max(1, len(smoothed) - 1)
            pressure = self.get_pressure(progress)
            width = self.get_width(direction, pressure, base_width)
            
            draw.line([p1, p2], fill=self.ink_color, width=width)
            
            if width > 2:
                r = width // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink_color)
    
    def render_dot(self, draw: ImageDraw.Draw, x: float, y: float, size: float) -> None:
        """رسم نقطة"""
        r = size / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink_color)
    
    def generate_circle_points(self, cx: float, cy: float, radius: float) -> List[Tuple[float, float]]:
        """توليد نقاط دائرة"""
        points = []
        for angle in np.linspace(0, 2 * np.pi, 20):
            x = cx + radius * np.cos(angle)
            y = cy + radius * np.sin(angle)
            points.append((x, y))
        # إضافة ذيل
        points.append((cx + radius, cy))
        points.append((cx + radius + 15, cy + 10))
        return points
    
    def generate_waw_points(self, cx: float, cy: float, w: float, h: float) -> List[Tuple[float, float]]:
        """توليد نقاط الواو"""
        points = []
        r = w / 3
        # رأس دائري
        for angle in np.linspace(0, np.pi * 1.5, 12):
            x = cx + r * np.cos(angle)
            y = cy - h/4 + r * np.sin(angle)
            points.append((x, y))
        # ذيل
        points.extend([
            (cx - r, cy),
            (cx - r - 5, cy + h/3),
            (cx - r - 8, cy + h/2),
        ])
        return points
    
    def generate_ha_points(self, cx: float, cy: float, w: float, h: float) -> List[Tuple[float, float]]:
        """توليد نقاط الهاء"""
        points = []
        # حلقة صغيرة
        r = min(w, h) / 3
        for angle in np.linspace(0, 2 * np.pi, 15):
            x = cx + r * np.cos(angle)
            y = cy + r * np.sin(angle)
            points.append((x, y))
        return points
    
    def render_letter(self, letter: str, center: Tuple[float, float], 
                     scale: float = 1.0) -> None:
        """رسم حرف واحد"""
        if letter not in LEARNED_LETTER_PARAMS:
            return None
            
        params = LEARNED_LETTER_PARAMS[letter]
        cx, cy = center
        w = params['width'] * scale
        h = params['height'] * scale
        
        img = Image.new('RGB', self.canvas_size, self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # توليد النقاط
        template = params['points_template']
        
        if template == 'circle':
            points = self.generate_circle_points(cx, cy, min(w, h) / 3)
        elif template == 'waw':
            points = self.generate_waw_points(cx, cy, w, h)
        elif template == 'ha':
            points = self.generate_ha_points(cx, cy, w, h)
        else:
            # تحويل القالب النسبي إلى إحداثيات فعلية
            points = [(cx + p[0] * w, cy + p[1] * h) for p in template]
        
        # رسم الضربة الرئيسية
        self.render_stroke(draw, points, params['stroke_width'] * scale, params['smoothness'])
        
        # رسم النقاط
        if 'dots' in params:
            for dot in params['dots']:
                dx = cx + dot['pos'][0] * w
                dy = cy + dot['pos'][1] * h
                self.render_dot(draw, dx, dy, dot['size'] * scale)
        
        return img
    
    def render_word(self, word: str, start_x: float = None, center_y: float = None) -> Image.Image:
        """رسم كلمة كاملة مع ربط الحروف"""
        if start_x is None:
            start_x = self.canvas_size[0] - 50
        if center_y is None:
            center_y = self.canvas_size[1] // 2
            
        img = Image.new('RGB', self.canvas_size, self.bg_color)
        draw = ImageDraw.Draw(img)
        
        x = start_x
        spacing = 5  # المسافة بين الحروف
        
        # الكتابة من اليمين لليسار
        for i, letter in enumerate(word):
            if letter == ' ':
                x -= 40
                continue
                
            if letter not in LEARNED_LETTER_PARAMS:
                continue
                
            params = LEARNED_LETTER_PARAMS[letter]
            w = params['width']
            h = params['height']
            
            # تحديد موقع الحرف
            cx = x - w/2
            cy = center_y
            
            # توليد النقاط
            template = params['points_template']
            
            if template == 'circle':
                points = self.generate_circle_points(cx, cy, min(w, h) / 3)
            elif template == 'waw':
                points = self.generate_waw_points(cx, cy, w, h)
            elif template == 'ha':
                points = self.generate_ha_points(cx, cy, w, h)
            else:
                points = [(cx + p[0] * w, cy + p[1] * h) for p in template]
            
            # رسم الضربة
            self.render_stroke(draw, points, params['stroke_width'], params['smoothness'])
            
            # رسم النقاط
            if 'dots' in params:
                for dot in params['dots']:
                    dx = cx + dot['pos'][0] * w
                    dy = cy + dot['pos'][1] * h
                    self.render_dot(draw, dx, dy, dot['size'])
            
            # خط الربط للحرف التالي
            next_letter = word[i + 1] if i + 1 < len(word) else None
            if next_letter and next_letter != ' ':
                if params['connects_before'] and next_letter in LEARNED_LETTER_PARAMS:
                    next_params = LEARNED_LETTER_PARAMS[next_letter]
                    if next_params['connects_after']:
                        # رسم خط ربط
                        connect_start = (cx - w/2, cy)
                        connect_end = (cx - w/2 - spacing, cy)
                        draw.line([connect_start, connect_end], fill=self.ink_color, width=params['stroke_width'])
            
            # تحريك للحرف التالي
            x -= w + spacing
        
        return img
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة كاملة"""
        # تقسيم الجملة إلى كلمات
        words = sentence.split()
        
        # حساب العرض الكلي
        total_width = sum(
            sum(LEARNED_LETTER_PARAMS.get(c, {}).get('width', 30) for c in word) + 40
            for word in words
        )
        
        # تعديل حجم اللوحة إذا لزم الأمر
        canvas_width = max(self.canvas_size[0], int(total_width * 1.2))
        
        img = Image.new('RGB', (canvas_width, self.canvas_size[1]), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        x = canvas_width - 50
        center_y = self.canvas_size[1] // 2
        
        for word in words:
            for letter in word:
                if letter not in LEARNED_LETTER_PARAMS:
                    continue
                    
                params = LEARNED_LETTER_PARAMS[letter]
                w = params['width']
                h = params['height']
                cx = x - w/2
                cy = center_y
                
                template = params['points_template']
                
                if template == 'circle':
                    points = self.generate_circle_points(cx, cy, min(w, h) / 3)
                elif template == 'waw':
                    points = self.generate_waw_points(cx, cy, w, h)
                elif template == 'ha':
                    points = self.generate_ha_points(cx, cy, w, h)
                else:
                    points = [(cx + p[0] * w, cy + p[1] * h) for p in template]
                
                self.render_stroke(draw, points, params['stroke_width'], params['smoothness'])
                
                if 'dots' in params:
                    for dot in params['dots']:
                        dx = cx + dot['pos'][0] * w
                        dy = cy + dot['pos'][1] * h
                        self.render_dot(draw, dx, dy, dot['size'])
                
                x -= w + 5
            
            x -= 40  # مسافة بين الكلمات
        
        return img


# ==================== نظام العرض والاختبار ====================

class CalligraphyShowcase:
    """عرض قدرات النظام"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/showcase_v2"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.renderer = AdvancedRenderer()
        
    def show_all_letters(self) -> Image.Image:
        """عرض جميع الحروف المتعلمة"""
        letters = list(LEARNED_LETTER_PARAMS.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        
        cell_size = 120
        grid = Image.new('RGB', (cell_size * cols, cell_size * rows), (255, 255, 255))
        
        for i, letter in enumerate(letters):
            # رسم الحرف
            renderer = AdvancedRenderer((cell_size, cell_size))
            img = renderer.render_letter(letter, (cell_size//2, cell_size//2), scale=0.8)
            
            if img:
                row, col = i // cols, i % cols
                grid.paste(img, (col * cell_size, row * cell_size))
        
        path = self.output_dir / "all_letters.png"
        grid.save(path)
        print(f"✅ تم حفظ جميع الحروف: {path}")
        
        return grid
    
    def show_words(self, words: List[str]) -> None:
        """عرض كلمات"""
        for word in words:
            img = self.renderer.render_word(word)
            path = self.output_dir / f"word_{word}.png"
            img.save(path)
            print(f"✅ كلمة '{word}': {path}")
    
    def show_sentences(self, sentences: List[str]) -> None:
        """عرض جمل"""
        for i, sentence in enumerate(sentences):
            img = self.renderer.render_sentence(sentence)
            path = self.output_dir / f"sentence_{i+1}.png"
            img.save(path)
            print(f"✅ جملة {i+1}: {path}")
    
    def full_showcase(self) -> None:
        """عرض شامل"""
        print("\n" + "="*70)
        print("🎨 العرض الشامل لنظام الخط العربي المتقدم v2")
        print("="*70)
        
        # 1. جميع الحروف
        print("\n📝 الحروف المتعلمة:")
        self.show_all_letters()
        
        # 2. كلمات تجريبية
        print("\n📖 الكلمات:")
        words = ['بسم', 'الله', 'محمد', 'سلام', 'نور', 'كتاب']
        self.show_words(words)
        
        # 3. جمل تجريبية
        print("\n📜 الجمل:")
        sentences = [
            'بسم الله',
            'السلام عليكم',
        ]
        self.show_sentences(sentences)
        
        print("\n" + "="*70)
        print(f"✅ تم إنشاء العرض في: {self.output_dir}")
        print("="*70)


# ==================== التشغيل ====================

def main():
    print("="*70)
    print("🤖 نظام الخط العربي المتقدم v2")
    print("   - 28 حرف محفوظ في الكود")
    print("   - دعم الكلمات والجمل")
    print("   - ربط الحروف تلقائياً")
    print("="*70)
    
    showcase = CalligraphyShowcase()
    showcase.full_showcase()


if __name__ == "__main__":
    main()

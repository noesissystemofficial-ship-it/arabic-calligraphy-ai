#!/usr/bin/env python3
"""
نظام التعلم التدريجي الذكي للخط العربي
======================================
المنهجية:
1. يحاول الروبوت رسم حرف
2. نحلل الخطأ ونحدد المكون المسؤول
3. نصلح المكون ونعيد المحاولة
4. نكرر حتى الإتقان
5. نحفظ ما تعلمه في الكود
6. ننتقل للحرف التالي

الهدف: التفوق على Nano Banana Pro
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
import json
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import copy

# ==================== تعريف الحروف العربية ====================

ARABIC_LETTERS = {
    'ا': {'name': 'alef', 'type': 'vertical', 'connects_before': False, 'connects_after': False},
    'ب': {'name': 'ba', 'type': 'base_with_dot', 'dots': 1, 'dot_pos': 'below', 'connects_before': True, 'connects_after': True},
    'ت': {'name': 'ta', 'type': 'base_with_dot', 'dots': 2, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ث': {'name': 'tha', 'type': 'base_with_dot', 'dots': 3, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ج': {'name': 'jeem', 'type': 'bowl', 'dots': 1, 'dot_pos': 'inside', 'connects_before': True, 'connects_after': True},
    'ح': {'name': 'ha', 'type': 'bowl', 'dots': 0, 'connects_before': True, 'connects_after': True},
    'خ': {'name': 'kha', 'type': 'bowl', 'dots': 1, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'د': {'name': 'dal', 'type': 'curve', 'connects_before': False, 'connects_after': True},
    'ذ': {'name': 'thal', 'type': 'curve', 'dots': 1, 'dot_pos': 'above', 'connects_before': False, 'connects_after': True},
    'ر': {'name': 'ra', 'type': 'descender', 'connects_before': False, 'connects_after': True},
    'ز': {'name': 'zay', 'type': 'descender', 'dots': 1, 'dot_pos': 'above', 'connects_before': False, 'connects_after': True},
    'س': {'name': 'seen', 'type': 'teeth', 'teeth_count': 3, 'connects_before': True, 'connects_after': True},
    'ش': {'name': 'sheen', 'type': 'teeth', 'teeth_count': 3, 'dots': 3, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ص': {'name': 'sad', 'type': 'loop', 'connects_before': True, 'connects_after': True},
    'ض': {'name': 'dad', 'type': 'loop', 'dots': 1, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ط': {'name': 'ta_marbuta', 'type': 'vertical_loop', 'connects_before': True, 'connects_after': True},
    'ظ': {'name': 'za', 'type': 'vertical_loop', 'dots': 1, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ع': {'name': 'ain', 'type': 'eye', 'connects_before': True, 'connects_after': True},
    'غ': {'name': 'ghain', 'type': 'eye', 'dots': 1, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ف': {'name': 'fa', 'type': 'head_with_dot', 'dots': 1, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ق': {'name': 'qaf', 'type': 'head_with_dot', 'dots': 2, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ك': {'name': 'kaf', 'type': 'special', 'connects_before': True, 'connects_after': True},
    'ل': {'name': 'lam', 'type': 'vertical_curve', 'connects_before': True, 'connects_after': True},
    'م': {'name': 'meem', 'type': 'circle', 'connects_before': True, 'connects_after': True},
    'ن': {'name': 'noon', 'type': 'base_with_dot', 'dots': 1, 'dot_pos': 'above', 'connects_before': True, 'connects_after': True},
    'ه': {'name': 'ha_end', 'type': 'loop_small', 'connects_before': True, 'connects_after': True},
    'و': {'name': 'waw', 'type': 'head_descender', 'connects_before': False, 'connects_after': True},
    'ي': {'name': 'ya', 'type': 'base_with_dot', 'dots': 2, 'dot_pos': 'below', 'connects_before': True, 'connects_after': True},
}


# ==================== مكونات الرسم القابلة للتعديل ====================

@dataclass
class StrokeParams:
    """معاملات الضربة - قابلة للتعديل والتعلم"""
    base_width: float = 4.0
    width_variation: float = 0.5
    smoothness: int = 15
    pressure_start: float = 0.7
    pressure_peak: float = 1.0
    pressure_end: float = 0.3
    pen_angle: float = 45.0


@dataclass
class LetterParams:
    """معاملات الحرف - يتم تعلمها"""
    # الأبعاد الأساسية
    height: float = 100.0
    width: float = 60.0
    
    # نقاط التحكم (Bezier control points)
    control_points: List[Tuple[float, float]] = field(default_factory=list)
    
    # معاملات الضربة
    stroke: StrokeParams = field(default_factory=StrokeParams)
    
    # معاملات النقاط
    dot_size: float = 8.0
    dot_offset_x: float = 0.0
    dot_offset_y: float = 20.0


@dataclass
class LearningState:
    """حالة التعلم للروبوت"""
    learned_letters: Dict[str, LetterParams] = field(default_factory=dict)
    current_letter: str = ''
    attempts: int = 0
    errors: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)


# ==================== محلل الأخطاء ====================

class ErrorAnalyzer:
    """محلل الأخطاء - يحدد المكون المسؤول عن الخطأ"""
    
    def __init__(self):
        self.error_types = {
            'too_thin': 'stroke.base_width',
            'too_thick': 'stroke.base_width',
            'not_smooth': 'stroke.smoothness',
            'wrong_angle': 'stroke.pen_angle',
            'wrong_height': 'height',
            'wrong_width': 'width',
            'dots_misplaced': 'dot_offset',
            'dots_wrong_size': 'dot_size',
            'curve_too_sharp': 'control_points',
            'curve_too_flat': 'control_points',
            'pressure_uneven': 'stroke.pressure',
        }
    
    def analyze(self, rendered_image: Image.Image, target_letter: str, 
                letter_info: dict, current_params: LetterParams) -> List[Tuple[str, str, float]]:
        """
        تحليل الصورة المرسومة وتحديد الأخطاء
        يرجع: قائمة من (نوع_الخطأ، المكون_المسؤول، مقدار_التصحيح)
        """
        errors = []
        
        # تحويل الصورة لمصفوفة للتحليل
        img_array = np.array(rendered_image.convert('L'))
        
        # 1. تحليل السمك
        ink_pixels = np.sum(img_array < 128)
        total_pixels = img_array.size
        ink_ratio = ink_pixels / total_pixels
        
        if ink_ratio < 0.02:
            errors.append(('too_thin', 'stroke.base_width', 1.5))
        elif ink_ratio > 0.15:
            errors.append(('too_thick', 'stroke.base_width', 0.7))
        
        # 2. تحليل الارتفاع
        rows_with_ink = np.any(img_array < 128, axis=1)
        actual_height = np.sum(rows_with_ink)
        expected_height = current_params.height
        
        if actual_height < expected_height * 0.7:
            errors.append(('wrong_height', 'height', 1.3))
        elif actual_height > expected_height * 1.3:
            errors.append(('wrong_height', 'height', 0.8))
        
        # 3. تحليل العرض
        cols_with_ink = np.any(img_array < 128, axis=0)
        actual_width = np.sum(cols_with_ink)
        expected_width = current_params.width
        
        if actual_width < expected_width * 0.7:
            errors.append(('wrong_width', 'width', 1.3))
        elif actual_width > expected_width * 1.3:
            errors.append(('wrong_width', 'width', 0.8))
        
        # 4. تحليل النعومة (عدد التغيرات الحادة)
        diff_y = np.abs(np.diff(img_array.astype(float), axis=0))
        diff_x = np.abs(np.diff(img_array.astype(float), axis=1))
        # تقليص للحجم المشترك
        min_h = min(diff_y.shape[0], diff_x.shape[0])
        min_w = min(diff_y.shape[1], diff_x.shape[1])
        edges = diff_y[:min_h, :min_w] + diff_x[:min_h, :min_w]
        sharpness = np.mean(edges > 50)
        
        if sharpness > 0.1:
            errors.append(('not_smooth', 'stroke.smoothness', 1.5))
        
        # 5. تحليل خاص بنوع الحرف
        letter_type = letter_info.get('type', '')
        
        if letter_type == 'vertical':
            # للحروف العمودية مثل الألف
            vertical_ratio = actual_height / max(1, actual_width)
            if vertical_ratio < 2:
                errors.append(('wrong_proportions', 'height', 1.5))
        
        elif letter_type == 'base_with_dot':
            # للحروف ذات النقاط
            if letter_info.get('dots', 0) > 0:
                # التحقق من وجود النقاط
                dot_region = img_array[:img_array.shape[0]//3, :] if letter_info.get('dot_pos') == 'above' else \
                            img_array[2*img_array.shape[0]//3:, :]
                dot_ink = np.sum(dot_region < 128)
                if dot_ink < 50:
                    errors.append(('dots_missing', 'dot_size', 1.5))
        
        return errors
    
    def suggest_fix(self, error_type: str, component: str, factor: float) -> str:
        """اقتراح إصلاح للخطأ"""
        suggestions = {
            'too_thin': f'زيادة سمك الخط بمعامل {factor}',
            'too_thick': f'تقليل سمك الخط بمعامل {factor}',
            'not_smooth': f'زيادة التنعيم بمعامل {factor}',
            'wrong_height': f'تعديل الارتفاع بمعامل {factor}',
            'wrong_width': f'تعديل العرض بمعامل {factor}',
            'dots_missing': f'زيادة حجم النقاط بمعامل {factor}',
            'wrong_proportions': f'تصحيح النسب بمعامل {factor}',
        }
        return suggestions.get(error_type, f'تعديل {component} بمعامل {factor}')


# ==================== محرك الرسم الذكي ====================

class IntelligentRenderer:
    """محرك الرسم الذكي - يتعلم من الأخطاء"""
    
    def __init__(self, canvas_size=(400, 400)):
        self.canvas_size = canvas_size
        self.background = (255, 255, 255)
        self.ink_color = (0, 0, 0)
        
    def catmull_rom(self, points: List[Tuple[float, float]], segments: int = 15) -> List[Tuple[float, float]]:
        """منحنى Catmull-Rom للتنعيم"""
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
    
    def calculate_pressure(self, progress: float, params: StrokeParams) -> float:
        """حساب الضغط بناءً على الموقع في الضربة"""
        if progress < 0.2:
            # بداية الضربة
            return params.pressure_start + (params.pressure_peak - params.pressure_start) * (progress / 0.2)
        elif progress < 0.7:
            # منتصف الضربة
            return params.pressure_peak
        else:
            # نهاية الضربة
            return params.pressure_peak - (params.pressure_peak - params.pressure_end) * ((progress - 0.7) / 0.3)
    
    def calculate_width(self, direction: float, pressure: float, params: StrokeParams) -> int:
        """حساب سمك الخط"""
        angle_rad = math.radians(params.pen_angle)
        angle_factor = abs(math.sin(direction - angle_rad))
        
        width = params.base_width * (1 - params.width_variation + params.width_variation * angle_factor) * pressure
        return max(1, int(width))
    
    def render_stroke(self, draw: ImageDraw.Draw, points: List[Tuple[float, float]], 
                     params: StrokeParams) -> None:
        """رسم ضربة واحدة"""
        if len(points) < 2:
            return
            
        # تنعيم النقاط
        smoothed = self.catmull_rom(points, params.smoothness) if len(points) >= 4 else points
        
        # رسم
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i + 1]
            
            # حساب الاتجاه
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            # حساب الضغط والسمك
            progress = i / max(1, len(smoothed) - 1)
            pressure = self.calculate_pressure(progress, params)
            width = self.calculate_width(direction, pressure, params)
            
            # رسم
            draw.line([p1, p2], fill=self.ink_color, width=width)
            
            if width > 2:
                r = width // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink_color)
    
    def render_dot(self, draw: ImageDraw.Draw, x: float, y: float, size: float) -> None:
        """رسم نقطة"""
        r = size / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink_color)
    
    def render_letter(self, letter: str, params: LetterParams, 
                     letter_info: dict, offset: Tuple[float, float] = None) -> Image.Image:
        """رسم حرف كامل"""
        img = Image.new('RGB', self.canvas_size, self.background)
        draw = ImageDraw.Draw(img)
        
        if offset is None:
            offset = (self.canvas_size[0] // 2, self.canvas_size[1] // 2)
        
        # رسم الحرف بناءً على نوعه
        letter_type = letter_info.get('type', '')
        
        if letter_type == 'vertical':
            # حرف عمودي مثل الألف
            points = self._generate_vertical_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
            
        elif letter_type == 'base_with_dot':
            # حرف مع نقاط
            points = self._generate_base_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
            
            # رسم النقاط
            dots = letter_info.get('dots', 0)
            dot_pos = letter_info.get('dot_pos', 'above')
            
            if dots > 0:
                self._render_dots(draw, dots, dot_pos, params, offset)
        
        elif letter_type == 'curve':
            # حرف منحني مثل الدال
            points = self._generate_curve_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
            
            dots = letter_info.get('dots', 0)
            if dots > 0:
                self._render_dots(draw, dots, letter_info.get('dot_pos', 'above'), params, offset)
        
        elif letter_type == 'descender':
            # حرف نازل مثل الراء
            points = self._generate_descender_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
            
            dots = letter_info.get('dots', 0)
            if dots > 0:
                self._render_dots(draw, dots, letter_info.get('dot_pos', 'above'), params, offset)
        
        elif letter_type == 'bowl':
            # حرف وعائي مثل الحاء
            points = self._generate_bowl_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
            
            dots = letter_info.get('dots', 0)
            if dots > 0:
                self._render_dots(draw, dots, letter_info.get('dot_pos', 'above'), params, offset)
        
        elif letter_type == 'teeth':
            # حرف مسنن مثل السين
            points = self._generate_teeth_points(params, offset, letter_info.get('teeth_count', 3))
            self.render_stroke(draw, points, params.stroke)
            
            dots = letter_info.get('dots', 0)
            if dots > 0:
                self._render_dots(draw, dots, letter_info.get('dot_pos', 'above'), params, offset)
        
        elif letter_type == 'circle':
            # حرف دائري مثل الميم
            points = self._generate_circle_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
        
        elif letter_type == 'vertical_curve':
            # حرف عمودي منحني مثل اللام
            points = self._generate_vertical_curve_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
        
        elif letter_type == 'eye':
            # حرف عيني مثل العين
            points = self._generate_eye_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
            
            dots = letter_info.get('dots', 0)
            if dots > 0:
                self._render_dots(draw, dots, letter_info.get('dot_pos', 'above'), params, offset)
        
        elif letter_type == 'head_descender':
            # حرف رأسي نازل مثل الواو
            points = self._generate_head_descender_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
        
        else:
            # افتراضي: خط بسيط
            points = self._generate_simple_points(params, offset)
            self.render_stroke(draw, points, params.stroke)
        
        return img
    
    def _generate_vertical_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف عمودي (الألف)"""
        x, y = offset
        h = params.height
        
        # خط عمودي مع انحناء خفيف في الأعلى
        points = [
            (x, y + h/2),
            (x - 5, y + h/4),
            (x - 3, y),
            (x, y - h/4),
            (x + 2, y - h/2),
        ]
        return points
    
    def _generate_base_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف قاعدي (ب، ت، ث، ن، ي)"""
        x, y = offset
        w, h = params.width, params.height
        
        points = [
            (x + w/2, y),
            (x + w/4, y + h/8),
            (x, y + h/6),
            (x - w/4, y + h/8),
            (x - w/2, y),
            (x - w/2 - 10, y + h/4),
        ]
        return points
    
    def _generate_curve_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف منحني (د، ذ)"""
        x, y = offset
        w, h = params.width, params.height
        
        points = [
            (x + w/3, y - h/3),
            (x + w/4, y - h/4),
            (x, y),
            (x - w/4, y + h/6),
            (x - w/3, y + h/4),
        ]
        return points
    
    def _generate_descender_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف نازل (ر، ز)"""
        x, y = offset
        w, h = params.width, params.height
        
        points = [
            (x + w/4, y - h/4),
            (x, y),
            (x - w/6, y + h/4),
            (x - w/4, y + h/2),
            (x - w/3, y + h/2 + 20),
        ]
        return points
    
    def _generate_bowl_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف وعائي (ج، ح، خ)"""
        x, y = offset
        w, h = params.width, params.height
        
        points = [
            (x + w/2, y - h/4),
            (x + w/3, y),
            (x, y + h/4),
            (x - w/3, y + h/3),
            (x - w/2, y + h/4),
            (x - w/3, y),
            (x, y - h/6),
            (x + w/4, y - h/4),
        ]
        return points
    
    def _generate_teeth_points(self, params: LetterParams, offset: Tuple[float, float], 
                               teeth_count: int) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف مسنن (س، ش)"""
        x, y = offset
        w, h = params.width, params.height
        
        points = [(x + w/2, y)]
        
        tooth_width = w / (teeth_count + 1)
        for i in range(teeth_count):
            tx = x + w/2 - (i + 1) * tooth_width
            points.append((tx, y - h/6))
            points.append((tx - tooth_width/2, y))
        
        points.append((x - w/2, y + h/4))
        return points
    
    def _generate_circle_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف دائري (م)"""
        x, y = offset
        r = min(params.width, params.height) / 3
        
        points = []
        for angle in np.linspace(0, 2 * np.pi, 20):
            px = x + r * np.cos(angle)
            py = y + r * np.sin(angle)
            points.append((px, py))
        
        # ذيل الميم
        points.append((x + r, y))
        points.append((x + r + 20, y + 10))
        
        return points
    
    def _generate_vertical_curve_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف عمودي منحني (ل)"""
        x, y = offset
        h = params.height
        
        points = [
            (x, y + h/2),
            (x - 5, y + h/4),
            (x - 8, y),
            (x - 5, y - h/4),
            (x, y - h/2),
            (x + 10, y - h/2 - 10),
        ]
        return points
    
    def _generate_eye_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف عيني (ع، غ)"""
        x, y = offset
        w, h = params.width, params.height
        
        points = [
            (x + w/3, y - h/3),
            (x, y - h/4),
            (x - w/4, y),
            (x - w/3, y + h/4),
            (x - w/4, y + h/3),
            (x, y + h/4),
            (x + w/4, y),
            (x + w/3, y - h/4),
        ]
        return points
    
    def _generate_head_descender_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط لحرف رأسي نازل (و)"""
        x, y = offset
        w, h = params.width, params.height
        
        # رأس الواو
        head_points = []
        r = w / 4
        for angle in np.linspace(0, np.pi * 1.5, 10):
            px = x + r * np.cos(angle)
            py = y - h/4 + r * np.sin(angle)
            head_points.append((px, py))
        
        # ذيل الواو
        head_points.extend([
            (x - r, y),
            (x - r - 5, y + h/4),
            (x - r - 10, y + h/2),
        ])
        
        return head_points
    
    def _generate_simple_points(self, params: LetterParams, offset: Tuple[float, float]) -> List[Tuple[float, float]]:
        """توليد نقاط بسيطة افتراضية"""
        x, y = offset
        w = params.width
        
        return [
            (x + w/2, y),
            (x, y),
            (x - w/2, y),
        ]
    
    def _render_dots(self, draw: ImageDraw.Draw, dots: int, position: str, 
                    params: LetterParams, offset: Tuple[float, float]) -> None:
        """رسم النقاط"""
        x, y = offset
        
        if position == 'above':
            dot_y = y - params.height/2 - params.dot_offset_y
        elif position == 'below':
            dot_y = y + params.height/3 + params.dot_offset_y
        else:  # inside
            dot_y = y
        
        if dots == 1:
            self.render_dot(draw, x + params.dot_offset_x, dot_y, params.dot_size)
        elif dots == 2:
            self.render_dot(draw, x - 8 + params.dot_offset_x, dot_y, params.dot_size)
            self.render_dot(draw, x + 8 + params.dot_offset_x, dot_y, params.dot_size)
        elif dots == 3:
            self.render_dot(draw, x + params.dot_offset_x, dot_y - 8, params.dot_size)
            self.render_dot(draw, x - 8 + params.dot_offset_x, dot_y + 4, params.dot_size)
            self.render_dot(draw, x + 8 + params.dot_offset_x, dot_y + 4, params.dot_size)


# ==================== نظام التعلم الرئيسي ====================

class IntelligentLearner:
    """نظام التعلم الذكي - يتعلم حرف بحرف"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/learning_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.renderer = IntelligentRenderer()
        self.analyzer = ErrorAnalyzer()
        self.state = LearningState()
        
        # المعاملات الافتراضية
        self.default_params = LetterParams()
        
    def learn_letter(self, letter: str, max_attempts: int = 10) -> Tuple[bool, LetterParams]:
        """تعلم حرف واحد حتى الإتقان"""
        if letter not in ARABIC_LETTERS:
            print(f"❌ الحرف '{letter}' غير معروف")
            return False, None
        
        letter_info = ARABIC_LETTERS[letter]
        print(f"\n{'='*60}")
        print(f"🎯 بدء تعلم الحرف: {letter} ({letter_info['name']})")
        print(f"{'='*60}")
        
        # بدء بمعاملات افتراضية
        params = copy.deepcopy(self.default_params)
        
        # تخصيص المعاملات حسب نوع الحرف
        params = self._customize_initial_params(params, letter_info)
        
        for attempt in range(1, max_attempts + 1):
            print(f"\n📝 المحاولة {attempt}/{max_attempts}")
            
            # رسم الحرف
            img = self.renderer.render_letter(letter, params, letter_info)
            
            # حفظ المحاولة
            attempt_path = self.output_dir / f"letter_{letter}_attempt_{attempt}.png"
            img.save(attempt_path)
            print(f"   💾 تم حفظ: {attempt_path}")
            
            # تحليل الأخطاء
            errors = self.analyzer.analyze(img, letter, letter_info, params)
            
            if not errors:
                print(f"   ✅ تم إتقان الحرف '{letter}'!")
                self.state.learned_letters[letter] = params
                
                # حفظ النسخة النهائية
                final_path = self.output_dir / f"learned_{letter}.png"
                img.save(final_path)
                
                return True, params
            
            # عرض الأخطاء وتصحيحها
            print(f"   ⚠️ تم اكتشاف {len(errors)} خطأ:")
            
            for error_type, component, factor in errors:
                suggestion = self.analyzer.suggest_fix(error_type, component, factor)
                print(f"      - {error_type}: {suggestion}")
                
                # تطبيق الإصلاح
                params = self._apply_fix(params, component, factor)
        
        print(f"\n⚠️ لم يتم إتقان الحرف '{letter}' بعد {max_attempts} محاولة")
        return False, params
    
    def _customize_initial_params(self, params: LetterParams, letter_info: dict) -> LetterParams:
        """تخصيص المعاملات الأولية حسب نوع الحرف"""
        letter_type = letter_info.get('type', '')
        
        if letter_type == 'vertical':
            params.height = 150
            params.width = 30
            params.stroke.base_width = 5
            
        elif letter_type == 'base_with_dot':
            params.height = 60
            params.width = 100
            params.stroke.base_width = 4
            
        elif letter_type == 'teeth':
            params.height = 50
            params.width = 150
            params.stroke.base_width = 3
            
        elif letter_type == 'bowl':
            params.height = 80
            params.width = 100
            params.stroke.base_width = 4
            
        elif letter_type == 'circle':
            params.height = 80
            params.width = 80
            params.stroke.base_width = 4
        
        return params
    
    def _apply_fix(self, params: LetterParams, component: str, factor: float) -> LetterParams:
        """تطبيق إصلاح على المكون المحدد"""
        new_params = copy.deepcopy(params)
        
        if component == 'stroke.base_width':
            new_params.stroke.base_width *= factor
        elif component == 'stroke.smoothness':
            new_params.stroke.smoothness = int(new_params.stroke.smoothness * factor)
        elif component == 'stroke.pen_angle':
            new_params.stroke.pen_angle *= factor
        elif component == 'height':
            new_params.height *= factor
        elif component == 'width':
            new_params.width *= factor
        elif component == 'dot_size':
            new_params.dot_size *= factor
        elif component == 'dot_offset':
            new_params.dot_offset_y *= factor
        
        return new_params
    
    def learn_all_letters(self) -> Dict[str, LetterParams]:
        """تعلم جميع الحروف العربية"""
        print("\n" + "="*70)
        print("🎓 بدء تعلم جميع الحروف العربية (28 حرف)")
        print("="*70)
        
        results = {}
        
        for letter in ARABIC_LETTERS.keys():
            success, params = self.learn_letter(letter)
            results[letter] = {'success': success, 'params': params}
        
        # إحصائيات
        successful = sum(1 for r in results.values() if r['success'])
        print(f"\n📊 النتائج: {successful}/{len(ARABIC_LETTERS)} حرف تم إتقانه")
        
        return results
    
    def save_learned_knowledge(self, filepath: str = None) -> None:
        """حفظ المعرفة المكتسبة"""
        if filepath is None:
            filepath = self.output_dir / "learned_knowledge.json"
        
        knowledge = {}
        for letter, params in self.state.learned_letters.items():
            knowledge[letter] = {
                'height': params.height,
                'width': params.width,
                'stroke': {
                    'base_width': params.stroke.base_width,
                    'smoothness': params.stroke.smoothness,
                    'pen_angle': params.stroke.pen_angle,
                    'pressure_start': params.stroke.pressure_start,
                    'pressure_peak': params.stroke.pressure_peak,
                    'pressure_end': params.stroke.pressure_end,
                },
                'dot_size': params.dot_size,
                'dot_offset_x': params.dot_offset_x,
                'dot_offset_y': params.dot_offset_y,
            }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(knowledge, f, ensure_ascii=False, indent=2)
        
        print(f"💾 تم حفظ المعرفة في: {filepath}")
    
    def create_showcase(self) -> Image.Image:
        """إنشاء عرض لجميع الحروف المتعلمة"""
        if not self.state.learned_letters:
            print("⚠️ لا توجد حروف متعلمة بعد")
            return None
        
        # إنشاء شبكة
        letters = list(self.state.learned_letters.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        
        cell_size = 150
        grid = Image.new('RGB', (cell_size * cols, cell_size * rows), (255, 255, 255))
        
        for i, letter in enumerate(letters):
            params = self.state.learned_letters[letter]
            letter_info = ARABIC_LETTERS[letter]
            
            # رسم الحرف
            renderer = IntelligentRenderer((cell_size, cell_size))
            img = renderer.render_letter(letter, params, letter_info, (cell_size//2, cell_size//2))
            
            # وضع في الشبكة
            row, col = i // cols, i % cols
            grid.paste(img, (col * cell_size, row * cell_size))
        
        # حفظ
        showcase_path = self.output_dir / "learned_letters_showcase.png"
        grid.save(showcase_path)
        print(f"🖼️ تم إنشاء العرض: {showcase_path}")
        
        return grid


# ==================== التشغيل ====================

def main():
    print("="*70)
    print("🤖 نظام التعلم التدريجي الذكي للخط العربي")
    print("   المنهجية: تعلم → خطأ → تحليل → تصحيح → إتقان")
    print("="*70)
    
    # إنشاء المتعلم
    learner = IntelligentLearner()
    
    # تعلم الحرف الأول: الألف
    print("\n🎯 المرحلة 1: تعلم حرف الألف (ا)")
    success, params = learner.learn_letter('ا')
    
    if success:
        print("\n✅ تم إتقان حرف الألف!")
    
    # تعلم المزيد من الحروف
    print("\n🎯 المرحلة 2: تعلم حروف إضافية")
    
    test_letters = ['ب', 'ت', 'ن', 'ي', 'س', 'ل', 'م', 'و', 'ح', 'ع']
    
    for letter in test_letters:
        learner.learn_letter(letter, max_attempts=5)
    
    # حفظ المعرفة
    learner.save_learned_knowledge()
    
    # إنشاء العرض
    learner.create_showcase()
    
    print("\n" + "="*70)
    print("✅ اكتمل التعلم الأولي!")
    print(f"   الحروف المتعلمة: {len(learner.state.learned_letters)}")
    print("="*70)


if __name__ == "__main__":
    main()

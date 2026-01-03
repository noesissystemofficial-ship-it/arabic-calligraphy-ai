#!/usr/bin/env python3
"""
نظام الخط العربي الهجين المتقدم
================================
يجمع بين:
1. مسارات SVG الحقيقية من Calliar
2. قوالب محسّنة للحروف الناقصة
3. نظام ربط ذكي للكلمات
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
from pathlib import Path
import json
import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

# ==================== محلل SVG ====================

class SVGParser:
    """تحليل مسارات SVG"""
    
    def __init__(self):
        self.commands = re.compile(r'([MmLlHhVvCcSsQqTtAaZz])')
        self.numbers = re.compile(r'[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?')
    
    def parse(self, path_string: str) -> List[Tuple[float, float]]:
        """تحويل مسار SVG إلى نقاط"""
        if not path_string:
            return []
        
        points = []
        cx, cy = 0, 0
        
        tokens = self.commands.split(path_string)
        tokens = [t.strip() for t in tokens if t.strip()]
        
        i = 0
        while i < len(tokens):
            cmd = tokens[i] if tokens[i].isalpha() else None
            
            if cmd:
                i += 1
                if i >= len(tokens):
                    break
                args_str = tokens[i]
            else:
                args_str = tokens[i]
                cmd = 'L'
            
            args = [float(x) for x in self.numbers.findall(args_str)]
            
            if cmd == 'M' and len(args) >= 2:
                cx, cy = args[0], args[1]
                points.append((cx, cy))
                for j in range(2, len(args) - 1, 2):
                    cx, cy = args[j], args[j+1]
                    points.append((cx, cy))
            
            elif cmd == 'm' and len(args) >= 2:
                cx += args[0]
                cy += args[1]
                points.append((cx, cy))
            
            elif cmd == 'L':
                for j in range(0, len(args) - 1, 2):
                    cx, cy = args[j], args[j+1]
                    points.append((cx, cy))
            
            elif cmd == 'l':
                for j in range(0, len(args) - 1, 2):
                    cx += args[j]
                    cy += args[j+1]
                    points.append((cx, cy))
            
            elif cmd == 'C':
                for j in range(0, len(args) - 5, 6):
                    cp1 = (args[j], args[j+1])
                    cp2 = (args[j+2], args[j+3])
                    end = (args[j+4], args[j+5])
                    bezier = self._cubic_bezier((cx, cy), cp1, cp2, end, 8)
                    points.extend(bezier)
                    cx, cy = end
            
            elif cmd == 'c':
                for j in range(0, len(args) - 5, 6):
                    cp1 = (cx + args[j], cy + args[j+1])
                    cp2 = (cx + args[j+2], cy + args[j+3])
                    end = (cx + args[j+4], cy + args[j+5])
                    bezier = self._cubic_bezier((cx, cy), cp1, cp2, end, 8)
                    points.extend(bezier)
                    cx, cy = end
            
            elif cmd in ['Z', 'z'] and points:
                points.append(points[0])
            
            i += 1
        
        return points
    
    def _cubic_bezier(self, p0, p1, p2, p3, n):
        pts = []
        for i in range(n + 1):
            t = i / n
            t2, t3 = t * t, t * t * t
            mt, mt2, mt3 = 1 - t, (1 - t) ** 2, (1 - t) ** 3
            x = mt3 * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t3 * p3[0]
            y = mt3 * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t3 * p3[1]
            pts.append((x, y))
        return pts


# ==================== قاعدة بيانات الحروف ====================

class LetterDatabase:
    """قاعدة بيانات شاملة للحروف العربية"""
    
    def __init__(self):
        self.parser = SVGParser()
        self.svg_paths = self._load_svg_paths()
        self.templates = self._create_templates()
        self.metrics = self._create_metrics()
        self.dots = self._create_dots()
    
    def _load_svg_paths(self) -> Dict[str, List[str]]:
        """تحميل مسارات SVG من Calliar"""
        path = Path("/home/ubuntu/arabic-learner-bot/letter_svg_paths.json")
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _create_templates(self) -> Dict[str, List[Tuple[float, float]]]:
        """قوالب محسّنة لجميع الحروف"""
        return {
            # الحروف الأساسية
            'ا': [(0, -0.45), (0, 0.45)],
            'ب': [(0.4, 0.1), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0.1), (-0.45, 0.35)],
            'ت': [(0.4, 0.1), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0.1), (-0.45, 0.35)],
            'ث': [(0.4, 0.1), (0.2, 0.2), (0, 0.25), (-0.2, 0.2), (-0.4, 0.1), (-0.45, 0.35)],
            'ج': [(0.35, -0.15), (0.1, 0.1), (-0.15, 0.35), (-0.35, 0.25), (-0.2, -0.05), (0.15, -0.15)],
            'ح': [(0.35, -0.15), (0.1, 0.1), (-0.15, 0.35), (-0.35, 0.25), (-0.2, -0.05), (0.15, -0.15)],
            'خ': [(0.35, -0.15), (0.1, 0.1), (-0.15, 0.35), (-0.35, 0.25), (-0.2, -0.05), (0.15, -0.15)],
            'د': [(0.25, -0.2), (0.1, 0.05), (-0.15, 0.2), (-0.25, 0.15)],
            'ذ': [(0.25, -0.2), (0.1, 0.05), (-0.15, 0.2), (-0.25, 0.15)],
            'ر': [(0.15, -0.25), (0, 0.05), (-0.2, 0.4)],
            'ز': [(0.15, -0.25), (0, 0.05), (-0.2, 0.4)],
            'س': [(0.45, 0.1), (0.3, -0.15), (0.2, 0.1), (0, -0.15), (-0.1, 0.1), (-0.3, -0.15), (-0.4, 0.1), (-0.5, 0.35)],
            'ش': [(0.45, 0.1), (0.3, -0.15), (0.2, 0.1), (0, -0.15), (-0.1, 0.1), (-0.3, -0.15), (-0.4, 0.1), (-0.5, 0.35)],
            'ص': [(0.4, 0.1), (0.2, -0.1), (0, -0.15), (-0.2, -0.1), (-0.35, 0.15), (-0.45, 0.4)],
            'ض': [(0.4, 0.1), (0.2, -0.1), (0, -0.15), (-0.2, -0.1), (-0.35, 0.15), (-0.45, 0.4)],
            'ط': [(0.3, 0.15), (0.15, -0.15), (0, -0.2), (-0.15, -0.15), (-0.3, 0.15), (0, -0.45)],
            'ظ': [(0.3, 0.15), (0.15, -0.15), (0, -0.2), (-0.15, -0.15), (-0.3, 0.15), (0, -0.45)],
            'ع': [(0.2, -0.25), (-0.05, -0.05), (-0.25, 0.2), (-0.15, 0.4), (0.1, 0.25), (0.25, 0)],
            'غ': [(0.2, -0.25), (-0.05, -0.05), (-0.25, 0.2), (-0.15, 0.4), (0.1, 0.25), (0.25, 0)],
            'ف': [(0.3, 0.1), (0.1, -0.2), (-0.1, -0.2), (-0.3, 0.1), (-0.4, 0.35)],
            'ق': [(0.3, 0.1), (0.1, -0.25), (-0.1, -0.25), (-0.3, 0.1), (-0.4, 0.45)],
            'ك': [(0.3, 0.3), (0.1, 0.1), (-0.1, -0.2), (0, -0.35), (0.2, -0.15)],
            'ل': [(0, -0.45), (-0.15, 0.1), (0.05, 0.35), (0.3, 0.45)],
            'م': [(0.25, 0.1), (0, -0.2), (-0.25, 0.1), (0, 0.3), (0.25, 0.1), (0.4, 0.25)],
            'ن': [(0.3, 0.1), (0.15, 0.2), (0, 0.25), (-0.15, 0.2), (-0.3, 0.1), (-0.4, 0.3)],
            'ه': [(0.2, 0.1), (0, -0.15), (-0.2, 0.1), (0, 0.2), (0.2, 0.1)],
            'و': [(0.2, -0.2), (0, -0.1), (-0.15, 0.1), (-0.05, 0.3), (0.1, 0.2), (0.15, 0), (-0.25, 0.4)],
            'ي': [(0.3, 0.1), (0.15, 0.2), (0, 0.25), (-0.15, 0.2), (-0.3, 0.1), (-0.4, 0.35)],
            'ى': [(0.3, 0.1), (0.1, 0.25), (-0.1, 0.3), (-0.3, 0.15), (-0.4, 0.35)],
            'ة': [(0.15, 0.1), (0, -0.1), (-0.15, 0.1), (0, 0.15), (0.15, 0.1)],
            'ء': [(0.1, -0.1), (-0.1, 0.1)],
            'أ': [(0, -0.45), (0, 0.45)],
            'إ': [(0, -0.45), (0, 0.45)],
            'آ': [(0, -0.45), (0, 0.45)],
            'ؤ': [(0.2, -0.2), (0, -0.1), (-0.15, 0.1), (-0.05, 0.3), (0.1, 0.2), (0.15, 0), (-0.25, 0.4)],
            'ئ': [(0.3, 0.1), (0.15, 0.2), (0, 0.25), (-0.15, 0.2), (-0.3, 0.1), (-0.4, 0.35)],
        }
    
    def _create_metrics(self) -> Dict[str, dict]:
        """أبعاد وخصائص كل حرف"""
        base = {'width': 70, 'height': 70, 'connect_r': True, 'connect_l': True, 'y_offset': 0}
        
        return {
            'ا': {'width': 25, 'height': 100, 'connect_r': False, 'connect_l': False, 'y_offset': 0},
            'ب': {'width': 90, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ت': {'width': 90, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ث': {'width': 90, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ج': {'width': 75, 'height': 65, 'connect_r': True, 'connect_l': True, 'y_offset': 15},
            'ح': {'width': 90, 'height': 55, 'connect_r': True, 'connect_l': True, 'y_offset': 10},
            'خ': {'width': 90, 'height': 55, 'connect_r': True, 'connect_l': True, 'y_offset': 10},
            'د': {'width': 45, 'height': 45, 'connect_r': False, 'connect_l': True, 'y_offset': 0},
            'ذ': {'width': 45, 'height': 45, 'connect_r': False, 'connect_l': True, 'y_offset': 0},
            'ر': {'width': 35, 'height': 55, 'connect_r': False, 'connect_l': True, 'y_offset': 15},
            'ز': {'width': 35, 'height': 55, 'connect_r': False, 'connect_l': True, 'y_offset': 15},
            'س': {'width': 110, 'height': 45, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ش': {'width': 110, 'height': 45, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ص': {'width': 95, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ض': {'width': 95, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ط': {'width': 65, 'height': 75, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ظ': {'width': 65, 'height': 75, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ع': {'width': 65, 'height': 55, 'connect_r': True, 'connect_l': True, 'y_offset': 10},
            'غ': {'width': 65, 'height': 55, 'connect_r': True, 'connect_l': True, 'y_offset': 10},
            'ف': {'width': 75, 'height': 55, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ق': {'width': 75, 'height': 60, 'connect_r': True, 'connect_l': True, 'y_offset': 5},
            'ك': {'width': 65, 'height': 65, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ل': {'width': 35, 'height': 100, 'connect_r': True, 'connect_l': True, 'y_offset': -25},
            'م': {'width': 55, 'height': 55, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ن': {'width': 75, 'height': 45, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ه': {'width': 45, 'height': 40, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'و': {'width': 45, 'height': 55, 'connect_r': False, 'connect_l': True, 'y_offset': 10},
            'ي': {'width': 75, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 10},
            'ى': {'width': 75, 'height': 45, 'connect_r': True, 'connect_l': True, 'y_offset': 0},
            'ة': {'width': 45, 'height': 40, 'connect_r': False, 'connect_l': True, 'y_offset': 0},
            'ء': {'width': 25, 'height': 25, 'connect_r': False, 'connect_l': False, 'y_offset': -15},
            'أ': {'width': 25, 'height': 100, 'connect_r': False, 'connect_l': False, 'y_offset': 0},
            'إ': {'width': 25, 'height': 100, 'connect_r': False, 'connect_l': False, 'y_offset': 0},
            'آ': {'width': 25, 'height': 100, 'connect_r': False, 'connect_l': False, 'y_offset': 0},
            'ؤ': {'width': 45, 'height': 55, 'connect_r': False, 'connect_l': True, 'y_offset': 10},
            'ئ': {'width': 75, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 10},
        }
    
    def _create_dots(self) -> Dict[str, List[dict]]:
        """مواقع النقاط لكل حرف"""
        return {
            'ب': [{'x': 0, 'y': 0.45, 'size': 9}],
            'ت': [{'x': -0.1, 'y': -0.35, 'size': 7}, {'x': 0.1, 'y': -0.35, 'size': 7}],
            'ث': [{'x': 0, 'y': -0.45, 'size': 6}, {'x': -0.12, 'y': -0.3, 'size': 6}, {'x': 0.12, 'y': -0.3, 'size': 6}],
            'ج': [{'x': 0, 'y': 0.2, 'size': 8}],
            'خ': [{'x': 0, 'y': -0.45, 'size': 8}],
            'ذ': [{'x': 0.1, 'y': -0.45, 'size': 8}],
            'ز': [{'x': 0.1, 'y': -0.45, 'size': 8}],
            'ش': [{'x': 0, 'y': -0.55, 'size': 6}, {'x': -0.15, 'y': -0.4, 'size': 6}, {'x': 0.15, 'y': -0.4, 'size': 6}],
            'ض': [{'x': 0.1, 'y': -0.45, 'size': 8}],
            'ظ': [{'x': 0.15, 'y': -0.55, 'size': 8}],
            'غ': [{'x': 0, 'y': -0.45, 'size': 8}],
            'ف': [{'x': 0, 'y': -0.45, 'size': 8}],
            'ق': [{'x': -0.1, 'y': -0.45, 'size': 7}, {'x': 0.1, 'y': -0.45, 'size': 7}],
            'ن': [{'x': 0, 'y': -0.35, 'size': 9}],
            'ي': [{'x': -0.1, 'y': 0.5, 'size': 7}, {'x': 0.1, 'y': 0.5, 'size': 7}],
            'ة': [{'x': -0.05, 'y': -0.35, 'size': 5}, {'x': 0.05, 'y': -0.35, 'size': 5}],
            'أ': [{'x': 0, 'y': -0.6, 'size': 7}],
            'إ': [{'x': 0, 'y': 0.6, 'size': 7}],
            'آ': [{'x': 0, 'y': -0.55, 'size': 5}],
            'ؤ': [{'x': 0.15, 'y': -0.4, 'size': 7}],
            'ئ': [{'x': 0, 'y': 0.55, 'size': 7}],
        }
    
    def get_letter_points(self, letter: str, use_svg: bool = True) -> List[Tuple[float, float]]:
        """الحصول على نقاط الحرف"""
        # محاولة استخدام SVG أولاً
        if use_svg and letter in self.svg_paths and self.svg_paths[letter]:
            svg_path = self.svg_paths[letter][0]
            points = self.parser.parse(svg_path)
            if points:
                return self._normalize_points(points)
        
        # استخدام القالب
        return self.templates.get(letter, [(0, 0)])
    
    def _normalize_points(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """تطبيع النقاط إلى نطاق -0.5 إلى 0.5"""
        if not points:
            return []
        
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        w = max_x - min_x or 1
        h = max_y - min_y or 1
        
        return [((p[0] - min_x - w/2) / max(w, h), (p[1] - min_y - h/2) / max(w, h)) for p in points]
    
    def get_metrics(self, letter: str) -> dict:
        """الحصول على أبعاد الحرف"""
        return self.metrics.get(letter, {'width': 50, 'height': 50, 'connect_r': True, 'connect_l': True, 'y_offset': 0})
    
    def get_dots(self, letter: str) -> List[dict]:
        """الحصول على نقاط الحرف"""
        return self.dots.get(letter, [])


# ==================== محرك الرسم الهجين ====================

class HybridRenderer:
    """محرك رسم هجين متقدم"""
    
    def __init__(self):
        self.bg_color = (252, 248, 240)
        self.ink_color = (20, 15, 10)
        self.pen_angle = math.radians(50)
        self.db = LetterDatabase()
    
    def catmull_rom(self, points: List[Tuple], segments: int = 10) -> List[Tuple]:
        """تنعيم المنحنى"""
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
        """منحنى ضغط طبيعي"""
        if progress < 0.12:
            return 0.55 + progress * 3.5
        elif progress < 0.75:
            return 0.95 - (progress - 0.12) * 0.12
        else:
            return 0.85 - (progress - 0.75) * 2.8
    
    def get_width(self, direction: float, pressure: float, base_width: float) -> int:
        """حساب سمك الخط"""
        angle_factor = abs(math.sin(direction - self.pen_angle))
        width = base_width * (0.45 + 0.55 * angle_factor) * pressure
        return max(2, int(width))
    
    def draw_stroke(self, draw: ImageDraw.Draw, points: List[Tuple], base_width: float = 9) -> None:
        """رسم ضربة"""
        if len(points) < 2:
            return
        
        smoothed = self.catmull_rom(points, 8) if len(points) >= 4 else points
        
        for i in range(len(smoothed) - 1):
            p1, p2 = smoothed[i], smoothed[i + 1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            direction = math.atan2(dy, dx)
            
            progress = i / max(1, len(smoothed) - 1)
            pressure = self.get_pressure(progress)
            width = self.get_width(direction, pressure, base_width)
            
            draw.line([p1, p2], fill=self.ink_color, width=width)
            
            if width > 3:
                r = width // 2
                draw.ellipse([p1[0]-r, p1[1]-r, p1[0]+r, p1[1]+r], fill=self.ink_color)
    
    def draw_dot(self, draw: ImageDraw.Draw, x: float, y: float, size: float) -> None:
        """رسم نقطة"""
        r = size / 2
        draw.ellipse([x-r, y-r, x+r, y+r], fill=self.ink_color)
    
    def draw_connection(self, draw: ImageDraw.Draw, x1: float, y1: float, x2: float, y2: float, width: float = 5) -> None:
        """رسم خط ربط"""
        draw.line([(x1, y1), (x2, y2)], fill=self.ink_color, width=int(width))
    
    def render_letter(self, letter: str, center: Tuple[float, float], scale: float = 1.0, 
                     use_svg: bool = True) -> Tuple[List[Tuple], dict]:
        """رسم حرف وإرجاع نقاطه"""
        metrics = self.db.get_metrics(letter)
        points = self.db.get_letter_points(letter, use_svg)
        
        w = metrics['width'] * scale
        h = metrics['height'] * scale
        cy_offset = metrics['y_offset'] * scale
        
        # تحويل النقاط
        actual_points = [(center[0] + p[0] * w, center[1] + cy_offset + p[1] * h) for p in points]
        
        return actual_points, metrics
    
    def render_word(self, word: str, canvas_size: Tuple[int, int] = None, 
                   use_svg: bool = True) -> Image.Image:
        """رسم كلمة كاملة"""
        # حساب العرض
        total_width = sum(self.db.get_metrics(c).get('width', 50) for c in word if c != ' ')
        total_width += len(word) * 12
        
        if canvas_size is None:
            canvas_size = (max(350, total_width + 80), 250)
        
        img = Image.new('RGB', canvas_size, self.bg_color)
        draw = ImageDraw.Draw(img)
        
        baseline_y = canvas_size[1] // 2
        x = canvas_size[0] - 45
        
        prev_end_x = None
        prev_metrics = None
        
        for letter in word:
            if letter == ' ':
                x -= 35
                prev_end_x = None
                prev_metrics = None
                continue
            
            metrics = self.db.get_metrics(letter)
            w = metrics['width']
            
            cx = x - w // 2
            cy = baseline_y + metrics['y_offset']
            
            # رسم خط الربط
            if prev_end_x and prev_metrics:
                if prev_metrics['connect_l'] and metrics['connect_r']:
                    self.draw_connection(draw, prev_end_x, baseline_y, cx + w//2, baseline_y, 5)
            
            # رسم الحرف
            points, _ = self.render_letter(letter, (cx, cy), 1.0, use_svg)
            self.draw_stroke(draw, points, base_width=8)
            
            # رسم النقاط
            for dot in self.db.get_dots(letter):
                dx = cx + dot['x'] * w
                dy = cy + dot['y'] * metrics['height']
                self.draw_dot(draw, dx, dy, dot['size'])
            
            prev_end_x = cx - w//2
            prev_metrics = metrics
            x -= w + 12
        
        return img
    
    def render_sentence(self, sentence: str) -> Image.Image:
        """رسم جملة"""
        words = sentence.split()
        total_width = sum(sum(self.db.get_metrics(c).get('width', 50) for c in w) + len(w) * 12 + 40 for w in words)
        
        canvas_size = (max(700, total_width + 100), 250)
        img = Image.new('RGB', canvas_size, self.bg_color)
        draw = ImageDraw.Draw(img)
        
        baseline_y = canvas_size[1] // 2
        x = canvas_size[0] - 45
        
        for word in words:
            prev_end_x = None
            prev_metrics = None
            
            for letter in word:
                metrics = self.db.get_metrics(letter)
                w = metrics['width']
                
                cx = x - w // 2
                cy = baseline_y + metrics['y_offset']
                
                if prev_end_x and prev_metrics:
                    if prev_metrics['connect_l'] and metrics['connect_r']:
                        self.draw_connection(draw, prev_end_x, baseline_y, cx + w//2, baseline_y, 4)
                
                points, _ = self.render_letter(letter, (cx, cy), 0.9, True)
                self.draw_stroke(draw, points, base_width=7)
                
                for dot in self.db.get_dots(letter):
                    dx = cx + dot['x'] * w * 0.9
                    dy = cy + dot['y'] * metrics['height'] * 0.9
                    self.draw_dot(draw, dx, dy, dot['size'] * 0.9)
                
                prev_end_x = cx - w//2
                prev_metrics = metrics
                x -= w + 10
            
            x -= 35
        
        return img
    
    def apply_effects(self, img: Image.Image) -> Image.Image:
        """تطبيق تأثيرات"""
        blurred = img.filter(ImageFilter.GaussianBlur(0.4))
        enhancer = ImageEnhance.Contrast(blurred)
        return enhancer.enhance(1.15)


# ==================== النظام الرئيسي ====================

class HybridCalligraphySystem:
    """النظام الهجين الكامل"""
    
    def __init__(self, output_dir: str = "/home/ubuntu/arabic-learner-bot/hybrid_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.renderer = HybridRenderer()
    
    def create_showcase(self) -> None:
        """إنشاء عرض شامل"""
        print("\n" + "="*60)
        print("🎨 نظام الخط العربي الهجين المتقدم")
        print("="*60)
        
        # 1. شبكة الحروف
        letters = list(self.renderer.db.templates.keys())
        cols = 7
        rows = (len(letters) + cols - 1) // cols
        cell = 90
        
        grid = Image.new('RGB', (cell * cols, cell * rows), self.renderer.bg_color)
        draw = ImageDraw.Draw(grid)
        
        for i, letter in enumerate(letters):
            row, col = i // cols, i % cols
            cx = col * cell + cell // 2
            cy = row * cell + cell // 2
            
            points, metrics = self.renderer.render_letter(letter, (cx, cy), 0.7, True)
            self.renderer.draw_stroke(draw, points, base_width=6)
            
            for dot in self.renderer.db.get_dots(letter):
                dx = cx + dot['x'] * metrics['width'] * 0.7
                dy = cy + dot['y'] * metrics['height'] * 0.7
                self.renderer.draw_dot(draw, dx, dy, dot['size'] * 0.7)
        
        grid.save(self.output_dir / "letters_grid.png")
        print(f"✅ شبكة الحروف: {len(letters)} حرف")
        
        # 2. كلمات
        words = ['بسم', 'الله', 'الرحمن', 'الرحيم', 'محمد', 'سلام', 'نور', 'حب', 'كتاب', 'علم']
        
        for word in words:
            img = self.renderer.render_word(word)
            img = self.renderer.apply_effects(img)
            img.save(self.output_dir / f"word_{word}.png")
            print(f"✅ كلمة: {word}")
        
        # 3. جمل
        sentences = [
            'بسم الله الرحمن الرحيم',
            'السلام عليكم',
            'الحمد لله رب العالمين',
        ]
        
        for i, sentence in enumerate(sentences):
            img = self.renderer.render_sentence(sentence)
            img = self.renderer.apply_effects(img)
            img.save(self.output_dir / f"sentence_{i+1}.png")
            print(f"✅ جملة: {sentence}")
        
        # 4. عينات عالية الجودة
        for letter in ['ا', 'ب', 'س', 'م', 'ل', 'ح', 'ع']:
            img = Image.new('RGB', (300, 300), self.renderer.bg_color)
            draw = ImageDraw.Draw(img)
            
            points, metrics = self.renderer.render_letter(letter, (150, 150), 1.5, True)
            self.renderer.draw_stroke(draw, points, base_width=12)
            
            for dot in self.renderer.db.get_dots(letter):
                dx = 150 + dot['x'] * metrics['width'] * 1.5
                dy = 150 + dot['y'] * metrics['height'] * 1.5
                self.renderer.draw_dot(draw, dx, dy, dot['size'] * 1.5)
            
            img = self.renderer.apply_effects(img)
            img.save(self.output_dir / f"hq_{letter}.png")
        
        print(f"\n✅ تم إنشاء العرض في: {self.output_dir}")


def main():
    system = HybridCalligraphySystem()
    system.create_showcase()


if __name__ == "__main__":
    main()

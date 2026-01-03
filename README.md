# Arabic Calligraphy AI | نظام الخط العربي بالذكاء الاصطناعي

Open source system for generating professional Arabic calligraphy using Python.

نظام مفتوح المصدر لتوليد الخط العربي الاحترافي باستخدام Python.

---

## Features | المميزات

- **12+ optimized special words** | 12+ كلمة خاصة محسّنة (Allah, Muhammad, Bismillah, etc.)
- **4 calligraphy styles** | 4 أنماط خط (Naskh, Thuluth, Diwani, Ruqah)
- **6 color themes** | 6 ثيمات ألوان (Classic, Gold, Royal Blue, Emerald, Burgundy, Parchment)
- **Advanced effects** | تأثيرات متقدمة (Paper texture, Vignette, Contrast enhancement)
- **Professional posters** | ملصقات احترافية with decorative frames
- **Free and open source** | مجاني ومفتوح المصدر

---

## Project Structure | هيكل المشروع

```
arabic-calligraphy-opensource/
├── v1-basic/          # Basic learning | التعلم الأساسي
├── v2-calliar/        # Calliar data | بيانات Calliar الحقيقية
├── v3-connected/      # Connected letters | الحروف المتصلة
├── v4-advanced/       # Advanced effects | التأثيرات المتقدمة
├── v5-ultimate/       # Ultimate version | النسخة النهائية
├── examples/          # Usage examples | أمثلة الاستخدام
└── docs/              # Documentation | التوثيق
```

---

## Quick Start | البدء السريع

```python
from v5_ultimate.ultimate_system import UltimateArabicSystem

# Create system | إنشاء النظام
system = UltimateArabicSystem()

# Render text | رسم نص
img = system.render_text("بسم الله الرحمن الرحيم")
img.save("bismillah.png")

# Create poster | إنشاء ملصق
poster = system.create_poster("الله", "لا اله الا الله", theme='gold_dark')
poster.save("allah_poster.png")
```

---

## Requirements | المتطلبات

```bash
pip install pillow numpy
```

---

## Development Stages | مراحل التطوير

### v1 - Basic Learning | التعلم الأساسي
- Learning letters from scratch | تعلم الحروف من الصفر
- Initial error analysis | تحليل الأخطاء الأولي

### v2 - Calliar Data | بيانات Calliar
- Real data from professional calligraphers | بيانات حقيقية من خطاطين محترفين
- Improved letter quality | تحسين جودة الحروف

### v3 - Connected Letters | الحروف المتصلة
- Connecting letters together | ربط الحروف ببعضها
- Writing words and sentences | كتابة الكلمات والجمل

### v4 - Advanced Effects | التأثيرات المتقدمة
- Multiple calligraphy styles | أنماط خط متعددة
- Ink and paper effects | تأثيرات الحبر والورق
- Posters and infographics | ملصقات وإنفوجرافيك

### v5 - Ultimate Version | النسخة النهائية
- Optimized special words | كلمات خاصة محسّنة
- Multiple themes | ثيمات متعددة
- Professional quality | جودة احترافية

---

## Comparison | مقارنة

| Feature | Our System | Nano Banana Pro |
|---------|------------|-----------------|
| Cost | **Free** | Paid |
| Source | **Open** | Closed |
| Arabic Calligraphy | **Specialized** | General |
| Customization | **Full** | Limited |

---

## Contributing | المساهمة

We welcome all contributions! You can:

نرحب بجميع المساهمات! يمكنك:

- Add new calligraphy styles | إضافة أنماط خط جديدة
- Improve letter quality | تحسين جودة الحروف
- Add new special words | إضافة كلمات خاصة جديدة
- Improve documentation | تحسين التوثيق

---

## License | الترخيص

MIT License - Use as you wish! | استخدم كما تشاء!

---

## Credits

- **Calliar Dataset** - Real Arabic calligraphy data | بيانات الخط العربي الحقيقية
- **ARBML** - Arabic AI projects | مشاريع الذكاء الاصطناعي العربية

---

**Made for the Arabic community | صُنع للمجتمع العربي**

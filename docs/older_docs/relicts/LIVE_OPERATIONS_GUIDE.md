<div dir="rtl">

# 🚦 دليل التشغيل الحي (Live Operations Guide)

**تاريخ التحديث:** 2026-01-18  
**الإصدار:** Live System v1.0

هذا الدليل يشرح كيفية تشغيل النظام في الوضع الحي (Live Mode) باستخدام `BinanceLiveAgent` والخيارات الذكية الجديدة.

---

## ⚡ التشغيل السريع (Quick Start)

لتشغيل النظام بذكائه الكامل (Auto-Pilot):
```bash
cmd /d /c python scripts/live_mission.py
```
*(تم تعميم استخدام `cmd /d /c` لضمان الاستقرار في بيئة ويندوز)*

---

## 🎮 التحكم اليدوي (Manual Control)

يمكنك فرض سيطرتك باستخدام المعاملات التالية:

### 1. تحديد العملات (`--symbols`)
لتشغيل النظام على عملات محددة فقط:
```bash
cmd /d /c python scripts/live_mission.py --symbols "SOLUSDT,XRPUSDT"
```

### 2. تحديد الفريمات (`--intervals`)
لإجبار النظام على فريمات معينة (تعطيل الكشف التلقائي):
```bash
python scripts/live_mission.py --intervals "1m,15m,4h"
```

### 3. الوضع الهجين (Hybrid)
خلط العملات والفريمات:
```bash
python scripts/live_mission.py --symbols "BTCUSDT" --intervals "5m,1h"
```

---

## 🧠 الذكاء التلقائي (Auto-Detection)
كيف يعرف النظام ماذا يحتاج؟

كل استراتيجية (`Strategy Agent`) لديها خاصية `required_timeframes`. 
عند بدء التشغيل، يقوم النظام بمسح "الجيش" وجمع طلباتهم:
- **WhaleHunter:** يطلب `5m`
- **SonTrust:** يطلب `15m`
- **السيد (System):** يضيف `1m` افتراضياً (للمزامنة)

النتيجة: النظام يشترك في `1m`, `5m`, `15m` لكل العملات المحددة.

---

## 🛡️ الصيانة والمراقبة

**ملفات السجل:**
- `logs/live_mission.log`: السجل الكامل للأحداث.
- `data/court_live/`: سجلات المحكمة والقضايا.

**لإيقاف النظام:**
- اضغط `Ctrl+C` في الترمينال. سيقوم النظام بإغلاق الاتصالات بأمان وحفظ السجلات.

---

> [!TIP]
> **ملاحظة فنية:** لمزيد من التفاصيل حول أوامر التشغيل الطرفي، راجع **[TERMINAL_SOP.md](file:///d:/SovereignCanvas/arenaflows_v2_city/docs/TERMINAL_SOP.md)**.

</div>

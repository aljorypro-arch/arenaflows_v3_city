
"""
ArenaFlows System Configuration
Centralized configuration for system behavior and feature flags.
"""

class SystemConfig:
    """
    إعدادات النظام الأساسية (System Configuration).
    """
    INITIAL_CAPITAL = 3000  # رأس المال الافتراضي للمحاكاة

class CourtLeniencyConfig:
    """
    إعدادات تساهل المحكمة (Court Leniency).
    تهدف إلى السماح بالتعلم من الصفقات المرفوضة وتنفيذ نسبة صغيرة منها لاختبار الحقيقة.
    """
    # المفتاح الرئيسي: هل النظام في وضع "التساهل"؟
    # Default: False (Strict Mode)
    ENABLED = False


    # هل نقوم بتتبع الصفقات المرفوضة (VETOED) كأنها نُفذت وهمياً؟
    # مفيد لتعلم "هل كان المنع صحيحاً؟"
    SHADOW_EXECUTION = True

    # نسبة "التسرب المحكوم" (Controlled Leakage)
    # السماح بتمرير صفقات ضعيفة (وزن ~0.5) لاختبار الواقع
    # Range: 0.0 to 1.0 (e.g. 0.05 = 5%)
    CONTROLLED_LEAKAGE_RATE = 0.05

    # فترة التبريد للاستراتيجية (بالدقائق)
    # تمنع نفس الاستراتيجية من الدخول مجدداً فوراً بعد صفقة (سواء ناجحة أو فاشلة)
    STRATEGY_COOLDOWN_MINUTES = 10

# Global Instances
COURT_LENIENCY = CourtLeniencyConfig()
SYSTEM_CONFIG = SystemConfig()

"""
🔐 إعدادات السيادة (Sovereign Configuration)
-------------------------------------------
هذا الملف هو المحرك الأساسي لإعدادات الاتصال بإمبراطورية باينانس (Binance).
يتحكم في مفاتيح الوصول، نمط التشغيل (حقيقي/تجريبي)، وإدارة المخاطر السيادية.

⚠️ تحذير أمني: حافظ على سرية هذا الملف، لا تشارك مفاتيح الـ API مع أحد.
"""

# مفاتيح الـ API الخاصة بباينانس (Binance API Keys)
# يتم استخدامها للتعريف بالهوية السيادية وتوقيع الأوامر
API_KEY = "NNDGVoCPAXlZBziYxRBMqWPZl8ikwx0Dx42zrh5FXBnZrCzEQ466GK6LDfHqzLSk"
API_SECRET = "BVQHRZlPrxgnHppfg42NscrdGZNbSlTEFafWocVZDsehfytVgNUmaGcOz3khy4GE"

# نمط تشغيل النظام (System Mode)
# 'DEMO': التداول بأموال وهمية على الشبكة التجريبية
# 'LIVE': التداول بأموال حقيقية (يتطلب حذراً شديداً)
SYSTEM_MODE = "DEMO"
Use_Testnet = True    # تفعيل الشبكة التجريبية

# رمز الزوج المراد تداوله (مثلاً BTCUSDT)
TARGET_SYMBOL = "BTCUSDT"

# إعدادات المخاطر (Risk Settings)
LEVERAGE = 1           # الرافعة المالية (1x تعني تداول بدون رافعة)
RISK_PER_TRADE = 0.01  # نسبة المخاطرة في كل صفقة (1% من الحساب)

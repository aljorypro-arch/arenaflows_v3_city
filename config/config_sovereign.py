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
LEVERAGE = 10         # الرافعة المالية (1x تعني تداول بدون رافعة)
RISK_PER_TRADE = 0.01  # نسبة المخاطرة في كل صفقة (1% من الحساب)

# ==============================================================================
# 🔍 🛡️ SOVEREIGN DEPENDENCY TRACKER (المستوردون المعتمدون)
# مسارات الملفات التي تستدعي هذه الإعدادات حالياً:
# 1. D:\SovereignCanvas\arenaflows_v2_city\src\simulator\exchange.py
# 2. D:\SovereignCanvas\arenaflows_v2_city\src\simulator\exchange_ORG.py
# 3. D:\SovereignCanvas\arenaflows_v2_city\src\simulator\exchange.py.bac
# 4. D:\SovereignCanvas\arenaflows_v2_city\scripts\live_launcher.py
# 5. D:\SovereignCanvas\arenaflows_v2_city\scripts\verify_keys.py
# 6. D:\SovereignCanvas\arenaflows_v2_city\scripts\reign_sovereign_v3.py
# 7. D:\SovereignCanvas\arenaflows_v2_city\scripts\reign_sovereign_v3_event.py
# 8. D:\SovereignCanvas\arenaflows_v2_city\scripts\reign_sovereign_v3_event_V2.py
# 9. D:\SovereignCanvas\arenaflows_v2_city\scripts\reign_sovereign_v4_transparency_event.py
# 10. D:\SovereignCanvas\arenaflows_v2_city\tests\test_binance_executor_v3.py
# 11. D:\SovereignCanvas\arenaflows_v2_city\scripts\maintenance\auto_restructure.py
# 
# * توجد إشارات في أدوات الخرائط والتقارير في `docs/relicts/TREEMAP` و `file_unused`.
# ==============================================================================

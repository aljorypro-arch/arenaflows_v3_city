@echo off
echo.
echo ================================================
echo 🔍 البحث عن ملفات Flashback V5
echo ================================================
echo.

echo 📊 الرسوم البيانية HTML:
dir /b sovereign_story_v5_*.html 2>nul
if errorlevel 1 echo    لا توجد ملفات HTML بعد

echo.
echo 📁 سجل الكارما:
if exist data\karma_ledger_flashback.json (
    echo    ✅ data\karma_ledger_flashback.json
    dir data\karma_ledger_flashback.json | find "karma"
) else (
    echo    ❌ لم يتم إنشاؤه بعد
)

echo.
echo 🗄️ قاعدة بيانات القضايا:
if exist data\court_flashback\flashback_v5.db (
    echo    ✅ data\court_flashback\flashback_v5.db
    dir data\court_flashback\flashback_v5.db | find "flashback"
) else (
    echo    ❌ لم يتم إنشاؤها بعد
)

echo.
echo ================================================
pause

<div dir="rtl">

# 📜 بروتوكول تنفيذ الأوامر في Terminal (Windows)

## 🎯 القاعدة الإلزامية

**يجب استخدام `cmd /d /c` قبل أي أمر يتم تنفيذه في Terminal على Windows**

---

## 🔍 لماذا `cmd /d /c`؟

### المشكلة
عند تنفيذ أوامر مباشرة في Windows Terminal، قد تحدث تعارضات مع:
- متغيرات البيئة (مثل `CONDA_SHLVL`)
- إعدادات AutoRun في Registry
- السكربتات التلقائية في `cmd.exe`

### الحل: `cmd /d /c`

```cmd
cmd /d /c <your_command>
```

**المعاني**:
- `cmd` - تشغيل Command Prompt
- `/d` - **تعطيل AutoRun** (Disable AutoRun from registry)
- `/c` - **تنفيذ الأمر والخروج** (Carry out the command and exit)

---

## ✅ الاستخدام الصحيح

### ❌ خطأ
```python
run_command("python scripts/test.py")
run_command("dir src/strategies")
run_command("copy file1.txt file2.txt")
```

### ✅ صحيح
```python
run_command("cmd /d /c python scripts/test.py")
run_command("cmd /d /c dir src/strategies")
run_command("cmd /d /c copy file1.txt file2.txt")
```

---

## 📋 أمثلة شائعة

### 1. تشغيل سكربت Python
```python
run_command(
    CommandLine="cmd /d /c python scripts/reign_flashback_sovereign_V5_output_html_chart.py",
    Cwd="d:/SovereignCanvas/arenaflows_v2_city",
    SafeToAutoRun=True,
    WaitMsBeforeAsync=10000
)
```

### 2. عرض محتويات مجلد
```python
run_command(
    CommandLine="cmd /d /c dir /b src/strategies/Judge_*.py",
    Cwd="d:/SovereignCanvas/arenaflows_v2_city",
    SafeToAutoRun=True,
    WaitMsBeforeAsync=1000
)
```

### 3. نسخ ملف
```python
run_command(
    CommandLine="cmd /d /c copy /Y src/strategies/file1.py src/strategies/file2.py",
    Cwd="d:/SovereignCanvas/arenaflows_v2_city",
    SafeToAutoRun=True,
    WaitMsBeforeAsync=1000
)
```

### 4. حذف ملف
```python
run_command(
    CommandLine="cmd /d /c del src/strategies/temp_file.py",
    Cwd="d:/SovereignCanvas/arenaflows_v2_city",
    SafeToAutoRun=False,  # حذف ملف = غير آمن
    WaitMsBeforeAsync=500
)
```

### 5. إعادة تسمية ملف
```python
run_command(
    CommandLine="cmd /d /c ren src/strategies/old_name.py new_name.py",
    Cwd="d:/SovereignCanvas/arenaflows_v2_city",
    SafeToAutoRun=True,
    WaitMsBeforeAsync=500
)
```

### 6. تنفيذ سكربت مع معاملات
```python
run_command(
    CommandLine="cmd /d /c python scripts/test.py --symbol BTCUSDT --days 7",
    Cwd="d:/SovereignCanvas/arenaflows_v2_city",
    SafeToAutoRun=True,
    WaitMsBeforeAsync=5000
)
```

---

## ⚠️ ملاحظات مهمة

### 1. المسارات (Paths)
- استخدم `\` في Windows: `src\strategies\file.py`
- أو استخدم `/` (يعمل أيضاً): `src/strategies/file.py`

### 2. الخيارات الشائعة لـ `dir`
```cmd
cmd /d /c dir /b          # أسماء الملفات فقط (bare format)
cmd /d /c dir /s          # بحث في المجلدات الفرعية
cmd /d /c dir /a          # عرض الملفات المخفية
```

### 3. الخيارات الشائعة لـ `copy`
```cmd
cmd /d /c copy /Y         # نسخ بدون تأكيد (overwrite)
cmd /d /c copy /-Y        # نسخ مع تأكيد
```

---

## 🎯 قاعدة ذهبية

> **أي أمر في Terminal = `cmd /d /c` أولاً**

هذا يضمن:
- ✅ عدم تعارض مع البيئة
- ✅ تنفيذ نظيف ومعزول
- ✅ نتائج متوقعة ومستقرة

---

## 📚 مراجع

- [Microsoft Docs: cmd.exe](https://docs.microsoft.com/en-us/windows-server/administration/windows-commands/cmd)
- [AutoRun Registry Keys](https://docs.microsoft.com/en-us/windows/console/console-autorun)

</div>

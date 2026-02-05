"""
🛡️ ArenaFlows Runtime Anti-Spaghetti Guard
==========================================
يمنع تنفيذ أي كود يحاول إنشاء ملفات سباغيتي في الجذر

الاستخدام:
    في بداية أي سكربت:
    from src.core.anti_spaghetti_guard import activate_guard
    activate_guard()
"""

import sys
import os
from pathlib import Path
from typing import Callable, Any
import builtins

# Project root
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Forbidden extensions in root
FORBIDDEN_EXTENSIONS = {'.py', '.html', '.bat', '.sh', '.json', '.csv', '.txt'}

# Allowed files in root (whitelist)
ALLOWED_ROOT_FILES = {
    ".gitignore",
    "README.md",
    "requirements.txt",
    "setup.py",
    "pyproject.toml",
    "CHANGELOG.md",
    "SOVEREIGN_V2_MANIFESTO.md",
    "VERSION.txt",
}

# Original functions (to be wrapped)
_original_open = builtins.open
_original_write_text = Path.write_text
_original_write_bytes = Path.write_bytes


class SpaghettiCodeViolation(Exception):
    """استثناء يُرفع عند محاولة إنشاء سباغيتي كود"""
    pass


def _check_path_violation(filepath: str) -> None:
    """
    فحص المسار - إذا كان في الجذر ومحظور، يرفع استثناء
    
    Args:
        filepath: المسار المراد فحصه
        
    Raises:
        SpaghettiCodeViolation: إذا كان المسار ينتهك قواعد ORGANIZATION_DECREE
    """
    try:
        path = Path(filepath).resolve()
        
        # Check if file is in project root
        if path.parent == PROJECT_ROOT:
            # Check if it's an allowed file
            if path.name in ALLOWED_ROOT_FILES:
                return  # Allowed
            
            # Check if it has a forbidden extension
            if path.suffix in FORBIDDEN_EXTENSIONS:
                raise SpaghettiCodeViolation(
                    f"\n{'='*60}\n"
                    f"🚫 SPAGHETTI CODE VIOLATION DETECTED!\n"
                    f"{'='*60}\n"
                    f"File: {path.name}\n"
                    f"Location: {path}\n"
                    f"Reason: Forbidden extension {path.suffix} in root directory\n"
                    f"\n"
                    f"📜 ORGANIZATION_DECREE.md states:\n"
                    f"   'يُحظر منعاً باتاً ترك أي ملفات برمجية\n"
                    f"   (Python Scripts) مبعثرة في الجذر الرئيسي للمشروع'\n"
                    f"\n"
                    f"✅ Suggested locations:\n"
                    f"   - Python scripts → scripts/\n"
                    f"   - HTML reports → reports/\n"
                    f"   - JSON data → data/\n"
                    f"   - Config files → config/\n"
                    f"{'='*60}\n"
                )
    except Exception as e:
        if isinstance(e, SpaghettiCodeViolation):
            raise
        # Ignore path resolution errors for non-file paths
        pass


def _guarded_open(file, mode='r', *args, **kwargs):
    """
    نسخة محمية من open() - تفحص المسار قبل الكتابة
    """
    # Only check on write modes
    if 'w' in mode or 'a' in mode or 'x' in mode:
        _check_path_violation(str(file))
    
    return _original_open(file, mode, *args, **kwargs)


def _guarded_write_text(self, data, encoding=None, errors=None, newline=None):
    """
    نسخة محمية من Path.write_text()
    """
    _check_path_violation(str(self))
    return _original_write_text(self, data, encoding, errors, newline)


def _guarded_write_bytes(self, data):
    """
    نسخة محمية من Path.write_bytes()
    """
    _check_path_violation(str(self))
    return _original_write_bytes(self, data)


def activate_guard():
    """
    تفعيل الحماية - يجب استدعاؤها في بداية أي سكربت
    """
    # Replace built-in functions with guarded versions
    builtins.open = _guarded_open
    Path.write_text = _guarded_write_text
    Path.write_bytes = _guarded_write_bytes
    
    print("🛡️ Anti-Spaghetti Guard ACTIVATED")
    print("   Root directory is now protected against violations")


def deactivate_guard():
    """
    إلغاء تفعيل الحماية (للاختبار فقط)
    """
    builtins.open = _original_open
    Path.write_text = _original_write_text
    Path.write_bytes = _original_write_bytes
    
    print("⚠️ Anti-Spaghetti Guard DEACTIVATED")


# Auto-activate if imported
if __name__ != "__main__":
    activate_guard()

"""
Import Resolver for ArenaScript
نظام الاستيراد (Import System)

التطوير #9 من مشروع تطوير قلب ArenaScript (Phase 2)
"""

import os
import re
from typing import Dict, List, Set, Tuple, Optional
import logging

logger = logging.getLogger("ArenaScript.ImportResolver")

class ImportResolver:
    """
    محلل الاستيراد (Import Resolver)
    
    المسؤوليات:
    1. تحليل جمل الاستيراد import/from
    2. البحث عن الملفات في المسارات المحددة
    3. منع الاعتمادات الدائرية (Circular Dependencies)
    4. دمج الكود المستورد
    """
    
    def __init__(self, base_path: str = None):
        # Base path for resolving relative imports
        self.base_path = base_path or os.getcwd()
        self.imported_modules: Set[str] = set()
        self.dependency_chain: List[str] = []
        
        # Cache for loaded module content
        self.module_cache: Dict[str, str] = {}
        
    def resolve_imports(self, code: str, current_file: str = "main") -> str:
        """
        معالجة الاستيرادات في الكود ودمج المحتوى
        
        Args:
            code: الكود المصدري
            current_file: اسم الملف الحالي (لمنع التكرار)
            
        Returns:
            الكود المدمج بعد حل الاستيرادات
        """
        self.dependency_chain.append(current_file)
        
        processed_lines = []
        lines = code.split('\n')
        
        for line in lines:
            stripped = line.strip()
            
            # Case 1: import module
            import_match = re.match(r'^import\s+([\w\.]+)', stripped)
            
            # Case 2: from module import ... (Not fully supported yet, treated as full import for V1)
            from_match = re.match(r'^from\s+([\w\.]+)\s+import', stripped)
            
            module_name = None
            if import_match:
                module_name = import_match.group(1)
            elif from_match:
                module_name = from_match.group(1)
            
            if module_name:
                try:
                    imported_code = self._load_module(module_name)
                    if imported_code:
                        processed_lines.append(f"// --- Begin Import: {module_name} ---")
                        processed_lines.append(imported_code)
                        processed_lines.append(f"// --- End Import: {module_name} ---")
                    else:
                        logger.warning(f"Empty or already imported module: {module_name}")
                except Exception as e:
                    logger.error(f"Failed to import {module_name}: {e}")
                    # Keep the original line if import failed, might be a Python import intended for Transpiler?
                    # No, ArenaScript imports are pre-processed.
                    processed_lines.append(f"// Failed to import: {module_name} ({e})")
            else:
                processed_lines.append(line)
        
        self.dependency_chain.pop()
        return '\n'.join(processed_lines)
    
    def _load_module(self, module_name: str) -> Optional[str]:
        """تحميل محتوى الموديول"""
        
        # Check circular dependency
        if module_name in self.dependency_chain:
            raise ImportError(f"Circular dependency detected: {' -> '.join(self.dependency_chain)} -> {module_name}")
        
        # Check cache
        if module_name in self.imported_modules:
            logger.debug(f"Module {module_name} already imported. Skipping.")
            return None # Already imported
        
        # Resolve file path
        # ArenaScript modules are .arena files
        # We look in:
        # 1. Current directory
        # 2. 'lib' subdirectory
        # 3. 'strategies' directory
        
        candidates = [
            os.path.join(self.base_path, f"{module_name}.arena"),
            os.path.join(self.base_path, "lib", f"{module_name}.arena"),
            os.path.join(self.base_path, "strategies", f"{module_name}.arena"),
            os.path.join(self.base_path, "indicators", f"{module_name}.arena"), # Support for Indicators
             # Try absolute if valid
            f"{module_name}.arena" if os.path.isabs(module_name) else None
        ]
        
        found_path = None
        for path in candidates:
            if path and os.path.exists(path):
                found_path = path
                break
        
        if not found_path:
            raise FileNotFoundError(f"Module {module_name} not found in search paths.")
        
        logger.info(f"Loading module {module_name} from {found_path}")
        
        try:
            with open(found_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Recursively resolve imports in the imported module
            # We create a new resolver instance or share state? 
            # Better to share state to track 'imported_modules' global set
            
            # Recursively resolving...
            content = self.resolve_imports(content, module_name)
            
            self.imported_modules.add(module_name)
            return content
            
        except Exception as e:
            raise ImportError(f"Error reading module {module_name}: {e}")

    def reset(self):
        self.imported_modules.clear()
        self.dependency_chain.clear()
        
# Singleton Pattern
_import_resolver = None

def get_import_resolver(base_path=None) -> ImportResolver:
    global _import_resolver
    if _import_resolver is None:
        _import_resolver = ImportResolver(base_path)
    return _import_resolver

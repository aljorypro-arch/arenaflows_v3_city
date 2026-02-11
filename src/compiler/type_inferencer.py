"""
Type Inference Engine for ArenaScript
محرك استنتاج الأنواع

التطوير #3 من مشروع تطوير قلب ArenaScript
"""

import re
from typing import Dict, Set, Optional
from enum import Enum


class ArenaType(Enum):
    """أنواع البيانات في ArenaScript"""
    INT = "int"
    FLOAT = "float"
    STRING = "str"
    BOOL = "bool"
    LIST = "list"
    DICT = "dict"
    ANY = "Any"


class TypeInferencer:
    """
    محلل الأنواع الذكي (Type Inferencer)
    
    يستنتج أنواع المتغيرات من التعبيرات
    ويُحسّن الكود المُولَّد بناءً على الأنواع
    """
    
    def __init__(self):
        # قاموس الأنواع المعروفة للدوال
        self.function_return_types = {
            # TA functions return float
            'ta.rsi': ArenaType.FLOAT,
            'ta.ema': ArenaType.FLOAT,
            'ta.sma': ArenaType.FLOAT,
            'ta.macd': ArenaType.DICT,  # returns dict with keys
            'ta.atr': ArenaType.FLOAT,
            'ta.bollinger': ArenaType.DICT,
            'ta.crossover': ArenaType.BOOL,
            'ta.crossunder': ArenaType.BOOL,
            
            # Wave functions
            'wave.get_bias': ArenaType.STRING,
            'wave.get_confidence': ArenaType.FLOAT,
            
            # AI functions
            'ai.ask': ArenaType.STRING,
            'ai.synthesize': ArenaType.DICT,
        }
        
        # Type tracking
        self.var_types: Dict[str, ArenaType] = {}
    
    def infer_type(self, expression: str) -> ArenaType:
        """
        استنتاج نوع التعبير
        
        Args:
            expression: التعبير البرمجي
        
        Returns:
            ArenaType
        """
        expression = expression.strip()
        
        # 1. Numeric literals
        if re.match(r'^-?\d+$', expression):
            return ArenaType.INT
        
        if re.match(r'^-?\d+\.\d+$', expression):
            return ArenaType.FLOAT
        
        # 2. String literals
        if (expression.startswith('"') and expression.endswith('"')) or \
           (expression.startswith("'") and expression.endswith("'")):
            return ArenaType.STRING
        
        # 3. Boolean literals
        if expression in ['True', 'False', 'true', 'false']:
            return ArenaType.BOOL
        
        # 4. List literals
        if expression.startswith('[') and expression.endswith(']'):
            return ArenaType.LIST
        
        # 5. Dict literals
        if expression.startswith('{') and expression.endswith('}'):
            return ArenaType.DICT
        
        # 6. Function calls
        func_match = re.match(r'(\w+\.\w+)\(', expression)
        if func_match:
            func_name = func_match.group(1)
            if func_name in self.function_return_types:
                return self.function_return_types[func_name]
            # Default: assume float for unknown ta/wave functions
            if func_name.startswith('ta.') or func_name.startswith('wave.'):
                return ArenaType.FLOAT
        
        # 7. Comparisons
        if any(op in expression for op in ['<', '>', '==', '!=', '<=', '>=', ' and ', ' or ']):
            return ArenaType.BOOL
        
        # 8. Arithmetic operations
        if any(op in expression for op in ['+', '-', '*', '/', '%']):
            # Try to infer from operands
            if '.' in expression:  # Contains float
                return ArenaType.FLOAT
            return ArenaType.INT
        
        # Default: Any
        return ArenaType.ANY
    
    def register_variable(self, var_name: str, var_type: ArenaType):
        """تسجيل نوع متغير"""
        self.var_types[var_name] = var_type
    
    def get_variable_type(self, var_name: str) -> Optional[ArenaType]:
        """الحصول على نوع متغير مُسجّل"""
        return self.var_types.get(var_name)
    
    def optimize_assignment(self, var_name: str, expression: str, inferred_type: ArenaType) -> str:
        """
        تحسين كود التعيين بناءً على النوع
        
        Args:
            var_name: اسم المتغير
            expression: التعبير الأصلي
            inferred_type: النوع المستنتج
        
        Returns:
            الكود المُحسّن
        """
        # Register the type
        self.register_variable(var_name, inferred_type)
        
        # Generate optimized code based on type
        if inferred_type == ArenaType.FLOAT:
            # Could use numpy for better performance (future optimization)
            return f'self.vars["{var_name}"] = float({expression})'
        
        elif inferred_type == ArenaType.INT:
            return f'self.vars["{var_name}"] = int({expression})'
        
        elif inferred_type == ArenaType.BOOL:
            return f'self.vars["{var_name}"] = bool({expression})'
        
        elif inferred_type == ArenaType.STRING:
            return f'self.vars["{var_name}"] = str({expression})'
        
        else:
            # Default: no type casting
            return f'self.vars["{var_name}"] = {expression}'
    
    def check_type_compatibility(self, left_type: ArenaType, right_type: ArenaType, operation: str) -> bool:
        """
        التحقق من توافق الأنواع في العملية
        
        Args:
            left_type: نوع المعامل الأيسر
            right_type: نوع المعامل الأيمن
            operation: العملية (+, -, *, /, ==, etc.)
        
        Returns:
            True if compatible
        """
        # ANY is compatible with everything
        if left_type == ArenaType.ANY or right_type == ArenaType.ANY:
            return True
        
        # Arithmetic operations
        if operation in ['+', '-', '*', '/', '%', '**']:
            numeric_types = {ArenaType.INT, ArenaType.FLOAT}
            return left_type in numeric_types and right_type in numeric_types
        
        # Comparison operations
        if operation in ['<', '>', '<=', '>=']:
            comparable = {ArenaType.INT, ArenaType.FLOAT, ArenaType.STRING}
            return left_type in comparable and right_type in comparable
        
        # Equality operations
        if operation in ['==', '!=']:
            return True  # Can compare anything
        
        # Boolean operations
        if operation in ['and', 'or']:
            return left_type == ArenaType.BOOL and right_type == ArenaType.BOOL
        
        return False
    
    def reset(self):
        """إعادة تعيين السياق"""
        self.var_types.clear()


# Singleton instance
_type_inferencer = None

def get_type_inferencer() -> TypeInferencer:
    """Get singleton type inferencer instance"""
    global _type_inferencer
    if _type_inferencer is None:
        _type_inferencer = TypeInferencer()
    return _type_inferencer

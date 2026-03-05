import os
import sys
import pandas as pd
import numpy as np
import importlib
import inspect
import io
import contextlib
from typing import Dict, Any

def run_forensic(context: dict) -> Dict[str, Any]:
    """
    Sovereign Plugin: SwingMACD Engine Verifier
    يفحص جميع إصدارات SwingMACD الموجودة في النواة ويقيم قدرتها التشغيلية.
    """
    project_root = context.get('project_root', os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
        
    mode = context.get('mode', 'verify_all')
    
    if mode == 'help':
        return {
            "modes": [
                {"name": "verify_all", "description": "يجري اختباراً موحداً على كافة النسخ المكتشفة في مكتبة المؤشرات"},
                {"name": "list_versions", "description": "يستعرض جميع محركات SwingMACD وأحجام ملفاتها"},
                {"name": "benchmark_matrix", "description": "يسحب 500 شمعة حقيقية من السوق ويقيم سرعة التنفيذ ونسبة التطابق بين المحركات"}
            ]
        }
        
    macd_dir = os.path.join(project_root, "src", "libraries", "indicators", "swingmacd")
    if not os.path.exists(macd_dir):
        return {"status": "ERROR", "message": f"SwingMACD directory not found: {macd_dir}"}
        
    engines_files = [f for f in os.listdir(macd_dir) if f.startswith('swingmacd') and f.endswith('.py')]
    
    if mode == 'list_versions':
        versions = {}
        for f in engines_files:
            size = os.path.getsize(os.path.join(macd_dir, f))
            versions[f] = f"{size / 1024:.1f} KB"
        return {"status": "SUCCESS", "discovered_engines": versions}

    if mode == 'verify_all':
        results = {}
        # إنشاء بيانات وهمية موحدة
        dates = pd.date_range(start='2024-01-01', periods=100, freq='1h')
        prices = [100 + i + np.sin(i/5)*5 for i in range(100)]
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p + 2 for p in prices],
            'low': [p - 2 for p in prices],
            'close': prices,
            'volume': [1000] * 100
        })
        df.set_index('timestamp', drop=False, inplace=True)
        
        for f in sorted(engines_files):
            with open("verifier_debug.log", "a", encoding="utf-8") as dlog:
                dlog.write(f"Testing {f}...\n")
                
            module_name = f.replace('.py', '')
            results[module_name] = {"status": "FAILED", "reason": "Unknown"}
            
            try:
                # استيراد الوحدة ديناميكياً مع حماية ضد مكاتب مفقودة وكتم الطباعة
                import io, contextlib
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        spec = importlib.util.spec_from_file_location(module_name, os.path.join(macd_dir, f))
                        module = importlib.util.module_from_spec(spec)
                        if spec and spec.loader:
                            spec.loader.exec_module(module)
                        else:
                            raise Exception("Invalid module spec")
                    except BaseException as ie:
                        results[module_name] = {"status": "❌ ERROR", "error": f"Import/Exec SysExit/Error: {type(ie).__name__} - {str(ie)}"}
                        continue


                
                # البحث عن الكلاس الرئيسي (يبدأ اسمه عادة بـ SwingMACD)
                target_class = None
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if name.lower().startswith('swingmacd') and 'v' in name.lower() or 'fusion' in name.lower() or 'sovereign' in name.lower():
                        target_class = obj
                        break
                        
                if not target_class:
                    results[module_name] = {"status": "SKIPPED", "reason": "No matching class found"}
                    continue
                    
                # تهيئة واستدعاء مع كتم الإنذارات الداخلية (لأننا نتوقعها في النسخ القديمة)
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        engine_instance = target_class(debug=False)
                    except TypeError:
                        engine_instance = target_class()
                        
                    calc_result = engine_instance.calculate(df.copy())
                
                # تقييم النتيجة
                if isinstance(calc_result, dict):
                    keys = list(calc_result.keys())
                    out_type = "Dictionary"
                elif isinstance(calc_result, pd.DataFrame):
                    keys = list(calc_result.columns[:5]) + ["..."]
                    out_type = "DataFrame"
                elif isinstance(calc_result, tuple):
                    keys = f"Tuple of {len(calc_result)} items"
                    out_type = "Tuple"
                else:
                    keys = str(type(calc_result))
                    out_type = "Unknown"
                    
                results[module_name] = {
                    "status": "✅ SUCCESS",
                    "class_name": target_class.__name__,
                    "output_type": out_type,
                    "keys_or_columns": keys
                }
                
            except Exception as e:
                results[module_name] = {"status": "❌ ERROR", "error": str(e)}

        return {
            "status": "COMPLETED",
            "engines_tested": len(engines_files),
            "verification_report": results
        }

    if mode == 'benchmark_matrix':
        import time
        
        # Load real data
        data_path = os.path.join(project_root, "data", "flashback_data_15m_2000_candles.csv")
        if not os.path.exists(data_path):
            return {"status": "ERROR", "message": f"Real data file not found: {data_path}"}
            
        try:
            df_real = pd.read_csv(data_path)
            df_real.columns = [c.lower() for c in df_real.columns]
            
            if 'timestamp' not in df_real.columns and 'date' in df_real.columns:
                df_real.rename(columns={'date': 'timestamp'}, inplace=True)
                
            if 'timestamp' in df_real.columns:
                df_real['timestamp'] = pd.to_datetime(df_real['timestamp'])
                df_real.set_index('timestamp', drop=False, inplace=True)
                
            # Take exactly 500 candles
            df_test = df_real.tail(500).copy()
        except Exception as e:
            return {"status": "ERROR", "message": f"Failed to load data: {str(e)}"}
            
        results_matrix = {}
        baseline_swings = set()
        engine_outputs = {}
        
        for f in sorted(engines_files):
            module_name = f.replace('.py', '')
            results_matrix[module_name] = {"status": "FAILED"}
            
            try:
                import io, contextlib
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        spec = importlib.util.spec_from_file_location(module_name, os.path.join(macd_dir, f))
                        module = importlib.util.module_from_spec(spec)
                        if spec and spec.loader:
                            spec.loader.exec_module(module)
                        else:
                            raise Exception("Invalid module spec")
                    except BaseException as ie:
                        results_matrix[module_name] = {"status": "❌ ERROR", "error": f"Import/Exec SysExit/Error: {type(ie).__name__} - {str(ie)}"}
                        continue
                        
                target_class = None
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if name.lower().startswith('swingmacd') and ('v' in name.lower() or 'sovereign' in name.lower() or 'vector' in name.lower()):
                        target_class = obj
                        break
                        
                if not target_class:
                    results_matrix[module_name] = {"status": "SKIPPED", "reason": "No matching class found"}
                    continue
                    
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        engine_instance = target_class(debug=False)
                    except TypeError:
                        try:
                            engine_instance = target_class()
                        except:
                            # Some older engines might require specific arguments, skip if init fails
                            continue
                        
                # 1. Output Extraction
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    calc_result = engine_instance.calculate(df_test.copy())
                
                swings_set = set()
                if isinstance(calc_result, dict) and 'candles' in calc_result:
                    candles = calc_result['candles']
                    for i, c in enumerate(candles):
                        if c.get('swing_type') in ['High Swing', 'Low Swing']:
                            swings_set.add((i, c.get('swing_type')))
                elif isinstance(calc_result, list):
                    for i, c in enumerate(calc_result):
                        if isinstance(c, dict) and c.get('swing_type') in ['High Swing', 'Low Swing']:
                            swings_set.add((i, c.get('swing_type')))
                elif isinstance(calc_result, pd.DataFrame):
                    if 'swing_type' in calc_result.columns:
                        for row_idx, row in enumerate(calc_result.itertuples()):
                            swing_val = getattr(row, 'swing_type', None)
                            if swing_val in ['High Swing', 'Low Swing']:
                                swings_set.add((row_idx, swing_val))
                                
                engine_outputs[module_name] = swings_set
                if module_name == 'swingmacd_sovereign_v4':
                    baseline_swings = swings_set
                
                # 2. Benchmark Speed (5 iterations)
                elapsed_times = []
                for _ in range(5):
                    df_copy = df_test.copy()
                    start_t = time.perf_counter()
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        _ = engine_instance.calculate(df_copy)
                    elapsed_times.append(time.perf_counter() - start_t)
                    
                avg_time = sum(elapsed_times) / 5.0
                speed = 500 / avg_time if avg_time > 0 else 0
                
                results_matrix[module_name] = {
                    "status": "✅ SUCCESS",
                    "time_ms": round(avg_time * 1000, 2),
                    "speed_candles_sec": int(speed),
                    "total_swings": len(swings_set)
                }
                
            except Exception as e:
                results_matrix[module_name] = {"status": "❌ ERROR", "error": str(e)}

        # 3. Calculate Match % against baseline (V4 or Best Engine)
        if not baseline_swings and engine_outputs:
            best_engine = max(engine_outputs.keys(), key=lambda k: len(engine_outputs[k]))
            baseline_swings = engine_outputs[best_engine]
            
        baseline_count = max(len(baseline_swings), 1)
        
        for name, data in results_matrix.items():
            if data["status"] == "✅ SUCCESS" and name in engine_outputs:
                my_swings = engine_outputs[name]
                matched = len(baseline_swings.intersection(my_swings))
                match_pct = (matched / baseline_count) * 100
                data["match_baseline_pct"] = f"{round(match_pct, 1)}%"

        # 4. Auto-Generated Sovereign Analysis
        analysis_report = []
        
        # Speed Champion
        fastest = None
        max_speed = 0
        for name, data in results_matrix.items():
            if data["status"] == "✅ SUCCESS" and data["speed_candles_sec"] > max_speed:
                max_speed = data["speed_candles_sec"]
                fastest = name
                
        if fastest:
            analysis_report.append(f"⚡ بطل السرعة (Speed Champion): المحرك [{fastest}] عالج {max_speed:,} شمعة بالثانية.")
            
        # Accuracy & Structure
        accurate_engines = [n for n, d in results_matrix.items() if d.get("match_baseline_pct") == "100.0%"]
        if accurate_engines:
            analysis_report.append(f"🎯 التطابق المطلق (Absolute Precision): {', '.join(accurate_engines)} طابقت المرجع بنسبة 100%.")
            
        # Anomalies (Zero Swings)
        anomalies = [n for n, d in results_matrix.items() if d.get("total_swings", -1) == 0]
        if anomalies:
            analysis_report.append(f"⚠️ ظاهرة الأصفار (Anomalies): {', '.join(anomalies)} فشلت في استخراج نقاط Swing (Zero Swings).")
            
        # Recommendations
        analysis_report.append("\n👑 التوجيه السيادي (Sovereign Directive):")
        if 'swingmacd_sovereign_v4' in accurate_engines or 'swingmacd_sovereign_v3' in accurate_engines:
            analysis_report.append("- اعتمد (V4) أو (V3) للنواة الرئيسية والمحاكم لضمان عمق التحليل الهيكلي.")
        if fastest and fastest not in accurate_engines:
            analysis_report.append(f"- احتفظ بـ ({fastest}) للعمليات عالية التردد (HFT) التي لا تتطلب الهيكل الكامل.")
        if anomalies:
            analysis_report.append("- يوصى بنفي النسخ الصفرية إلى أرشيف (file_unused) لتطهير البيئة.")

        return {
            "status": "BENCHMARK_MATRIX_COMPLETE",
            "metadata": {
                "candles_analyzed": 500,
                "data_source": "flashback_data_15m_2000_candles.csv",
                "baseline_engine": "swingmacd_sovereign_v4 (or auto-selected)"
            },
            "matrix": results_matrix,
            "sovereign_analysis": "\n".join(analysis_report)
        }

    return {"status": "ERROR", "message": "Unknown mode requested."}

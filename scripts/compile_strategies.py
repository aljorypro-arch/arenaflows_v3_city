import os
import sys
import glob
import logging

# Add Project Root to Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.compiler.transpiler import ArenascriptTranspiler

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("Compiler")

def compile_all():
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../src/strategies"))
    logger.info(f"📁 Scanning for .arena files in: {strategies_dir}")
    
    arena_files = glob.glob(os.path.join(strategies_dir, "*.arena"))
    
    if not arena_files:
        logger.warning("⚠️ No .arena files found!")
        return

    transpiler = ArenascriptTranspiler()

    for arena_file in arena_files:
        try:
            base_name = os.path.basename(arena_file).replace(".arena", "")
            logger.info(f"🔨 Compiling: {base_name}...")
            
            with open(arena_file, "r", encoding="utf-8") as f:
                code = f.read()
            
            python_code = transpiler.transpile(base_name, code)
            
            output_file = arena_file.replace(".arena", ".py")
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(python_code)
                
            logger.info(f"✅ Success: {base_name}.py generated.")
            
        except Exception as e:
            logger.error(f"❌ Failed to compile {base_name}: {e}")

if __name__ == "__main__":
    compile_all()

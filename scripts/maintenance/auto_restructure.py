#!/usr/bin/env python3
"""
🏗️ ArenaFlows Automatic Restructuring Script
==================================================
تنفيذ آلي لخطة إعادة هيكلة المشروع مع حماية كاملة

المؤلف: ArenaFlows Sovereign System
التاريخ: 2026-02-05
الإصدار: 1.0

الاستخدام:
    python auto_restructure.py --mode=interactive
    python auto_restructure.py --mode=dry-run
    python auto_restructure.py --mode=auto
"""

import os
import sys
import shutil
import subprocess
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
from dataclasses import dataclass
import logging

# ============================================================================
# Configuration
# ============================================================================

PROJECT_ROOT = Path(r"D:\SovereignCanvas\arenaflows_v2_city")
BACKUP_TAG = "v2.0-pre-restructure"
BRANCH_NAME = "feature/restructure-2026-02"

# ============================================================================
# Migration Map
# ============================================================================

@dataclass
class Migration:
    """يمثل عملية نقل ملف أو مجلد"""
    source: str
    target: str
    type: str  # 'file' or 'directory'
    category: str  # 'scripts', 'libraries', 'outputs', etc.
    update_imports: bool = True

# جميع عمليات النقل المخططة
MIGRATIONS: List[Migration] = [
    # ========================================================================
    # 1. Scripts from root → scripts/
    # ========================================================================
    Migration("diagnose.py", "scripts/analysis/diagnose.py", "file", "scripts"),
    Migration("analyze_yesterday.py", "scripts/analysis/analyze_yesterday.py", "file", "scripts"),
    Migration("final_cleanup.py", "scripts/maintenance/final_cleanup.py", "file", "scripts"),
    Migration("flash_v4.py", "scripts/core/flash_v4.py", "file", "scripts"),
    Migration("speed_test.py", "scripts/dev/speed_test.py", "file", "scripts"),
    Migration("setup_cython.py", "scripts/dev/setup_cython.py", "file", "scripts"),
    
    # ========================================================================
    # 2. .bat files → scripts/production/
    # ========================================================================
    Migration("EMERGENCY_VERIFY.bat", "scripts/production/emergency_verify.bat", "file", "scripts"),
    Migration("RUN_CHALLENGE.bat", "scripts/production/run_challenge.bat", "file", "scripts"),
    Migration("RUN_FINAL_BATTLE.bat", "scripts/production/run_final_battle.bat", "file", "scripts"),
    Migration("SHOW_CHART.bat", "scripts/production/show_chart.bat", "file", "scripts"),
    Migration("run_flashback_fix.bat", "scripts/production/run_flashback.bat", "file", "scripts"),
    Migration("run_test.bat", "scripts/production/run_test.bat", "file", "scripts"),
    
    # ========================================================================
    # 3. Libraries from src/lab/ → src/libraries/
    # ========================================================================
    Migration("src/lab/SwingMACD_v11.py", "src/libraries/indicators/swingmacd/swingmacd_v11.py", "file", "libraries"),
    Migration("src/lab/SwingMACD_v10.py", "src/libraries/indicators/swingmacd/swingmacd_v10.py", "file", "libraries"),
    Migration("src/lab/SwingMACD_Sovereign.py", "src/libraries/indicators/swingmacd/swingmacd_sovereign.py", "file", "libraries"),
    Migration("src/lab/SwingMACD_Vector.py", "src/libraries/indicators/swingmacd/swingmacd_vector.py", "file", "libraries"),
    
    Migration("src/lab/uranus_lib_v2.py", "src/libraries/indicators/uranus/uranus_v2.py", "file", "libraries"),
    Migration("src/lab/uranus_lib_son.py", "src/libraries/indicators/uranus/uranus_son.py", "file", "libraries"),
    Migration("src/lab/uranus_lib.py", "src/libraries/indicators/uranus/uranus_v1.py", "file", "libraries"),
    
    Migration("src/lab/SwingWaves_v2.py", "src/libraries/waves/swing_waves_v2.py", "file", "libraries"),
    
    # ========================================================================
    # 4. Tools from src/lab/ → src/tools/
    # ========================================================================
    Migration("src/lab/theater.py", "src/tools/theater/theater.py", "file", "tools"),
    Migration("src/lab/forge/", "src/tools/forge/", "directory", "tools"),
    Migration("src/lab/lab_engine.py", "src/tools/lab_engine.py", "file", "tools"),
    
    # ========================================================================
    # 5. Tests → tests/
    # ========================================================================
    Migration("src/lab/test_judge_swingmacd.py", "tests/unit/test_judge_swingmacd.py", "file", "tests"),
    Migration("src/lab/test_judge_swingmacd_simple.py", "tests/unit/test_judge_swingmacd_simple.py", "file", "tests"),
    Migration("src/lab/SwingMACD_Performance_Analysis.py", "tests/performance/swingmacd_analysis.py", "file", "tests"),
    
    # ========================================================================
    # 6. Active strategies → src/strategies/active/
    # ========================================================================
    Migration("src/strategies/Judge_Sovereign_Math.py", "src/strategies/active/Judge_Sovereign_Math.py", "file", "strategies"),
    Migration("src/strategies/Judge_Sovereign_MathV4.py", "src/strategies/active/Judge_Sovereign_MathV4.py", "file", "strategies"),
    Migration("src/strategies/Judge_Sovereign_SwingMACD.py", "src/strategies/active/Judge_Sovereign_SwingMACD.py", "file", "strategies"),
    Migration("src/strategies/Judge_Sovereign_V3.py", "src/strategies/active/Judge_Sovereign_V3.py", "file", "strategies"),
    Migration("src/strategies/Judge_Sovereign_Trend.py", "src/strategies/active/Judge_Sovereign_Trend.py", "file", "strategies"),
    Migration("src/strategies/ATTACKJudge_V2.py", "src/strategies/active/ATTACKJudge_V2.py", "file", "strategies"),
    
    # ========================================================================
    # 7. Outputs
    # ========================================================================
    Migration("MASTER_VIEWER.html", "outputs/reports/html/master_viewer.html", "file", "outputs"),
    Migration("sovereign_story_v5_20260205_031403.html", "outputs/reports/html/stories/20260205_031403.html", "file", "outputs"),
    Migration("sovereign_story_v5_20260205_031544.html", "outputs/reports/html/stories/20260205_031544.html", "file", "outputs"),
    Migration("sovereign_story_v5_20260205_031659.html", "outputs/reports/html/stories/20260205_031659.html", "file", "outputs"),
    
    Migration("src/lab/charts/", "outputs/charts/", "directory", "outputs"),
    Migration("src/lab/outputdata/", "outputs/exports/", "directory", "outputs"),
    
    # ========================================================================
    # 8. Docs
    # ========================================================================
    Migration("CHANGELOG.md", "docs/releases/CHANGELOG.md", "file", "docs"),
    Migration("SOVEREIGN_V2_MANIFESTO.md", "docs/manifesto/SOVEREIGN_V2_MANIFESTO.md", "file", "docs"),
    
    # ========================================================================
    # 9. Config
    # ========================================================================
    Migration("config_sovereign.py", "config/config_sovereign.py", "file", "config"),
    
    # ========================================================================
    # 10. Archive
    # ========================================================================
    Migration("relicts/", "archive/code/relicts/", "directory", "archive"),
    Migration("src/lab/archive/", "archive/lab/", "directory", "archive"),
    
    # ========================================================================
    # 11. Data reorganization
    # ========================================================================
    Migration("src/lab/data/", "data/temp/lab_experiments/", "directory", "data"),
]

# ============================================================================
# Import Update Patterns
# ============================================================================

IMPORT_PATTERNS: Dict[str, str] = {
    # Old pattern → New pattern
    r'from src\.lab\.SwingMACD_v11': 'from src.libraries.indicators.swingmacd.swingmacd_v11',
    r'from src\.lab\.SwingMACD_v10': 'from src.libraries.indicators.swingmacd.swingmacd_v10',
    r'from src\.lab\.uranus_lib_v2': 'from src.libraries.indicators.uranus.uranus_v2',
    r'from src\.lab\.uranus_lib_son': 'from src.libraries.indicators.uranus.uranus_son',
    r'from src\.lab\.uranus_lib': 'from src.libraries.indicators.uranus.uranus_v1',
    r'from src\.lab\.SwingWaves_v2': 'from src.libraries.waves.swing_waves_v2',
    r'import SwingMACD_v11': 'from src.libraries.indicators.swingmacd import swingmacd_v11',
    r'import SwingMACD_v10': 'from src.libraries.indicators.swingmacd import swingmacd_v10',
    r'import uranus_lib_v2': 'from src.libraries.indicators.uranus import uranus_v2',
}

# ============================================================================
# Logging Setup
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('restructure.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# Utility Functions
# ============================================================================

def run_command(cmd: List[str], cwd: Path = PROJECT_ROOT) -> Tuple[bool, str]:
    """تنفيذ أمر shell وإرجاع النتيجة"""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        success = result.returncode == 0
        output = result.stdout + result.stderr
        return success, output
    except Exception as e:
        return False, str(e)

def ask_confirmation(message: str) -> bool:
    """طلب موافقة المستخدم"""
    response = input(f"\n{message} (y/n): ").strip().lower()
    return response == 'y'

def create_directory_structure():
    """إنشاء بنية المجلدات الجديدة"""
    logger.info("🏗️ Creating new directory structure...")
    
    directories = [
        "scripts/production",
        "scripts/core",
        "scripts/analysis",
        "scripts/maintenance",
        "scripts/missions",
        "scripts/dev",
        
        "src/libraries/indicators/swingmacd",
        "src/libraries/indicators/uranus",
        "src/libraries/waves",
        "src/libraries/price_action",
        
        "src/tools/theater",
        "src/tools/forge",
        "src/tools/monitoring",
        
        "src/strategies/active",
        
        "tests/unit",
        "tests/integration",
        "tests/e2e",
        "tests/performance",
        
        "data/market",
        "data/court",
        "data/state",
        "data/temp",
        
        "logs/system",
        "logs/strategies",
        "logs/archive",
        
        "outputs/reports/html/stories",
        "outputs/charts",
        "outputs/exports",
        
        "docs/architecture",
        "docs/guides",
        "docs/systems",
        "docs/judges",
        "docs/reports/audits",
        "docs/reports/analysis",
        "docs/manifesto",
        "docs/releases",
        
        "archive/code",
        "archive/lab",
        "archive/docs",
        
        "config",
    ]
    
    for directory in directories:
        dir_path = PROJECT_ROOT / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"  ✅ Created: {directory}")

def create_init_files():
    """إنشاء ملفات __init__.py"""
    logger.info("📦 Creating __init__.py files...")
    
    init_paths = [
        "src/libraries/__init__.py",
        "src/libraries/indicators/__init__.py",
        "src/libraries/indicators/swingmacd/__init__.py",
        "src/libraries/indicators/uranus/__init__.py",
        "src/libraries/waves/__init__.py",
        "src/libraries/price_action/__init__.py",
        "src/tools/__init__.py",
        "src/tools/theater/__init__.py",
        "src/strategies/active/__init__.py",
        "tests/__init__.py",
        "tests/unit/__init__.py",
        "tests/integration/__init__.py",
        "tests/e2e/__init__.py",
    ]
    
    for init_path in init_paths:
        full_path = PROJECT_ROOT / init_path
        if not full_path.exists():
            full_path.write_text("# Auto-generated package marker\n", encoding='utf-8')
            logger.info(f"  ✅ Created: {init_path}")

def git_backup():
    """إنشاء نسخة احتياطية في Git"""
    logger.info("💾 Creating Git backup...")
    
    # Check if git repo
    success, _ = run_command(["git", "status"])
    if not success:
        logger.error("❌ Not a git repository!")
        return False
    
    # Stage all files
    logger.info("  📌 Staging all files...")
    success, output = run_command(["git", "add", "-A"])
    if not success:
        logger.error(f"❌ Failed to stage files: {output}")
        return False
    
    # Commit
    commit_msg = f"🔒 Backup before restructuring - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    logger.info(f"  💬 Committing: {commit_msg}")
    success, output = run_command(["git", "commit", "-m", commit_msg])
    if not success and "nothing to commit" not in output.lower():
        logger.error(f"❌ Failed to commit: {output}")
        return False
    
    # Create tag
    logger.info(f"  🏷️ Creating tag: {BACKUP_TAG}")
    success, output = run_command(["git", "tag", "-f", BACKUP_TAG])
    if not success:
        logger.warning(f"⚠️ Tag creation failed: {output}")
    
    # Create branch
    logger.info(f"  🌿 Creating branch: {BRANCH_NAME}")
    success, output = run_command(["git", "checkout", "-b", BRANCH_NAME])
    if not success and "already exists" in output.lower():
        logger.info("  ℹ️ Branch already exists, switching to it...")
        run_command(["git", "checkout", BRANCH_NAME])
    
    logger.info("✅ Git backup complete!")
    return True

def migrate_file(migration: Migration, dry_run: bool = False) -> bool:
    """نقل ملف أو مجلد واحد"""
    source = PROJECT_ROOT / migration.source
    target = PROJECT_ROOT / migration.target
    
    if not source.exists():
        logger.warning(f"⚠️ Source not found: {migration.source}")
        return False
    
    if target.exists():
        logger.warning(f"⚠️ Target already exists: {migration.target}")
        return False
    
    if dry_run:
        logger.info(f"[DRY-RUN] Would move: {migration.source} → {migration.target}")
        return True
    
    try:
        # Ensure target directory exists
        target.parent.mkdir(parents=True, exist_ok=True)
        
        # Use git mv if in git repo
        success, output = run_command(["git", "mv", str(source), str(target)])
        
        if success:
            logger.info(f"✅ Moved: {migration.source} → {migration.target}")
            return True
        else:
            # Fallback to OS move
            logger.warning(f"⚠️ Git mv failed, using shutil: {output}")
            if migration.type == 'directory':
                shutil.move(str(source), str(target))
            else:
                shutil.move(str(source), str(target))
            logger.info(f"✅ Moved (shutil): {migration.source} → {migration.target}")
            return True
            
    except Exception as e:
        logger.error(f"❌ Failed to move {migration.source}: {e}")
        return False

def update_imports_in_file(filepath: Path, dry_run: bool = False) -> int:
    """تحديث imports في ملف واحد"""
    if filepath.suffix != '.py':
        return 0
    
    if not filepath.exists():
        return 0
    
    try:
        content = filepath.read_text(encoding='utf-8')
        original = content
        changes = 0
        
        for old_pattern, new_import in IMPORT_PATTERNS.items():
            matches = re.findall(old_pattern, content)
            if matches:
                content = re.sub(old_pattern, new_import, content)
                changes += len(matches)
        
        if content != original:
            if dry_run:
                logger.info(f"[DRY-RUN] Would update {changes} imports in: {filepath.relative_to(PROJECT_ROOT)}")
            else:
                filepath.write_text(content, encoding='utf-8')
                logger.info(f"✅ Updated {changes} imports in: {filepath.relative_to(PROJECT_ROOT)}")
            return changes
        
    except Exception as e:
        logger.error(f"❌ Failed to update imports in {filepath}: {e}")
    
    return 0

def update_all_imports(dry_run: bool = False) -> int:
    """تحديث جميع imports في المشروع"""
    logger.info("🔄 Updating import statements...")
    total_changes = 0
    
    for py_file in PROJECT_ROOT.rglob("*.py"):
        if ".git" in str(py_file) or "__pycache__" in str(py_file):
            continue
        
        changes = update_imports_in_file(py_file, dry_run)
        total_changes += changes
    
    logger.info(f"✅ Updated {total_changes} total imports")
    return total_changes

def update_bat_files(dry_run: bool = False):
    """تحديث المسارات في ملفات .bat"""
    logger.info("🔄 Updating .bat file paths...")
    
    bat_updates = {
        "scripts/production/run_flashback.bat": {
            "flash_v4.py": "scripts\\core\\flash_v4.py"
        },
        "scripts/production/show_chart.bat": {
            "MASTER_VIEWER.html": "outputs\\reports\\html\\master_viewer.html"
        }
    }
    
    for bat_file, replacements in bat_updates.items():
        bat_path = PROJECT_ROOT / bat_file
        if not bat_path.exists():
            continue
        
        try:
            content = bat_path.read_text(encoding='utf-8')
            original = content
            
            for old, new in replacements.items():
                content = content.replace(old, new)
            
            if content != original:
                if dry_run:
                    logger.info(f"[DRY-RUN] Would update: {bat_file}")
                else:
                    bat_path.write_text(content, encoding='utf-8')
                    logger.info(f"✅ Updated: {bat_file}")
        
        except Exception as e:
            logger.error(f"❌ Failed to update {bat_file}: {e}")

def generate_report(migrations_done: List[Migration], imports_updated: int):
    """إنشاء تقرير نهائي"""
    report_path = PROJECT_ROOT / "outputs" / "reports" / "restructure_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "migrations_count": len(migrations_done),
        "imports_updated": imports_updated,
        "migrations": [
            {
                "source": m.source,
                "target": m.target,
                "type": m.type,
                "category": m.category
            }
            for m in migrations_done
        ]
    }
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    logger.info(f"📊 Report saved to: {report_path}")
    
    # Print summary
    print("\n" + "="*70)
    print("📊 RESTRUCTURING SUMMARY")
    print("="*70)
    print(f"Total migrations: {len(migrations_done)}")
    print(f"Total imports updated: {imports_updated}")
    print(f"\nMigrations by category:")
    
    by_category = {}
    for m in migrations_done:
        by_category[m.category] = by_category.get(m.category, 0) + 1
    
    for category, count in sorted(by_category.items()):
        print(f"  - {category}: {count}")
    print("="*70)

# ============================================================================
# Main Execution
# ============================================================================

def main():
    print("""
    🏗️ ArenaFlows Automatic Restructuring Script
    =================================================
    This script will reorganize your project structure.
    
    Modes:
      --mode=dry-run     : Show what would be done (no changes)
      --mode=interactive : Ask for confirmation at each step
      --mode=auto        : Fully automatic (use with caution)
    """)
    
    # Parse arguments
    mode = "interactive"
    if len(sys.argv) > 1:
        if "--mode=" in sys.argv[1]:
            mode = sys.argv[1].split("=")[1]
    
    dry_run = (mode == "dry-run")
    interactive = (mode == "interactive")
    
    logger.info(f"Running in {mode.upper()} mode")
    
    # Phase 1: Backup
    print("\n" + "="*70)
    print("PHASE 1: Git Backup")
    print("="*70)
    
    if interactive and not dry_run:
        if not ask_confirmation("Create Git backup (commit + tag)?"):
            print("❌ User cancelled")
            return
    
    if not dry_run:
        if not git_backup():
            print("❌ Backup failed! Aborting.")
            return
    else:
        logger.info("[DRY-RUN] Would create Git backup")
    
    # Phase 2: Create directories
    print("\n" + "="*70)
    print("PHASE 2: Create Directory Structure")
    print("="*70)
    
    if interactive and not dry_run:
        if not ask_confirmation("Create new directory structure?"):
            print("❌ User cancelled")
            return
    
    if not dry_run:
        create_directory_structure()
        create_init_files()
    else:
        logger.info("[DRY-RUN] Would create directory structure and __init__.py files")
    
    # Phase 3: Migrate files
    print("\n" + "="*70)
    print("PHASE 3: Migrate Files")
    print("="*70)
    
    migrations_done = []
    
    for migration in MIGRATIONS:
        if interactive and not dry_run:
            if not ask_confirmation(f"Migrate: {migration.source} → {migration.target}?"):
                logger.info(f"⏭️ Skipped: {migration.source}")
                continue
        
        if migrate_file(migration, dry_run):
            migrations_done.append(migration)
    
    # Phase 4: Update imports
    print("\n" + "="*70)
    print("PHASE 4: Update Imports")
    print("="*70)
    
    if interactive and not dry_run:
        if not ask_confirmation("Update all import statements?"):
            print("⏭️ Skipping import updates")
            imports_updated = 0
        else:
            imports_updated = update_all_imports(dry_run)
    else:
        imports_updated = update_all_imports(dry_run)
    
    # Phase 5: Update .bat files
    print("\n" + "="*70)
    print("PHASE 5: Update .bat Files")
    print("="*70)
    
    if interactive and not dry_run:
        if not ask_confirmation("Update .bat file paths?"):
            print("⏭️ Skipping .bat updates")
        else:
            update_bat_files(dry_run)
    else:
        update_bat_files(dry_run)
    
    # Phase 6: Generate report
    print("\n" + "="*70)
    print("PHASE 6: Generate Report")
    print("="*70)
    
    if not dry_run:
        generate_report(migrations_done, imports_updated)
    else:
        logger.info("[DRY-RUN] Would generate report")
    
    # Final message
    print("\n" + "="*70)
    print("✅ RESTRUCTURING COMPLETE!")
    print("="*70)
    
    if not dry_run:
        print("\nNext steps:")
        print("1. Test the main script:")
        print("   python scripts\\core\\reign_sovereign_v3.py --help")
        print("\n2. If everything works, commit:")
        print("   git add -A")
        print("   git commit -m '♻️ Restructure project'")
        print("\n3. If something is wrong, rollback:")
        print(f"   git reset --hard {BACKUP_TAG}")
    else:
        print("\nThis was a DRY-RUN. No changes were made.")
        print("Run with --mode=interactive or --mode=auto to apply changes.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ User interrupted. No changes committed.")
        logger.warning("User interrupted execution")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        print(f"\n❌ Fatal error: {e}")
        print(f"Check restructure.log for details")

@echo off
python verify_module_path.py > verify_output.txt 2>&1
type verify_output.txt

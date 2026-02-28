@echo off
call conda activate ArenaFlows
where python
python -c "import sys; print(f'EXE_PATH: {sys.executable}')"

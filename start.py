"""Запускать этот файл: python start.py"""
import os
import runpy
import traceback

try:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    import fight    # noqa: F401  сначала драка
    import effects  # noqa: F401  потом эффекты поверх неё
    runpy.run_path("run (1).py", run_name="__main__")
except Exception:
    traceback.print_exc()
    with open("error.txt", "w", encoding="utf-8") as f:
        traceback.print_exc(file=f)
    input("Нажми Enter, чтобы закрыть...")

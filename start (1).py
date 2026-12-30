"""Запускать этот файл."""
import glob
import os
import runpy
import traceback

try:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    found = [f for f in glob.glob("run*") if os.path.isfile(f)]
    if not found:
        files = "\n".join(sorted(os.listdir()))
        raise FileNotFoundError(f"Нет файла run. В папке есть:\n{files}")
    target = max(found, key=os.path.getmtime)

    import fight      # noqa: F401
    import effects    # noqa: F401
    import inventory  # noqa: F401
    print("Запускаю:", target)
    runpy.run_path(target, run_name="__main__")
except BaseException:
    traceback.print_exc()
    with open("error.txt", "w", encoding="utf-8") as f:
        traceback.print_exc(file=f)
    input("Нажми Enter, чтобы закрыть...")

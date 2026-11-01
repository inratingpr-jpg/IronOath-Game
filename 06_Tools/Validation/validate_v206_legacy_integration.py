from pathlib import Path
import runpy
p=Path(__file__).resolve().parents[2]/"01_Character/17_Legacy_System/05_QA/qa_v206_integration.py"
runpy.run_path(str(p),run_name="__main__")

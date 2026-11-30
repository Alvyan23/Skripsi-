import shutil, time

ts = time.strftime("%Y%m%d_%H%M%S")
shutil.copy("forecasting_engine.py", f"forecasting_engine.py.bak_{ts}")
shutil.copy("app.py", f"app.py.bak_{ts}")
shutil.copy("noteboke (1).ipynb", f"noteboke (1).ipynb.bak_{ts}")
print(f"Backed up files with timestamp {ts} successfully!")

#!/usr/bin/env python3
import subprocess, sys
cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed",
       "--name", "puppy-learn", "--collect-all", "learncore", "puppy_learn.py"]
print("Running:", " ".join(cmd)); raise SystemExit(subprocess.call(cmd))

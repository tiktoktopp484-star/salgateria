"""
Gera o .exe da Salgateria.
Uso: python build_exe.py
"""
import PyInstaller.__main__
import os, sys

DIR = os.path.dirname(__file__)
SEP = ';' if sys.platform == 'win32' else ':'

PyInstaller.__main__.run([
    'run.py',
    '--name=Salgateria',
    '--onefile',
    '--windowed',
    '--icon=NONE',
    f'--add-data=templates{SEP}templates',
    f'--add-data=static{SEP}static',
    '--hidden-import=flask',
    '--hidden-import=sqlite3',
    '--hidden-import=hashlib',
    '--hidden-import=csv',
    '--hidden-import=json',
    '--hidden-import=io',
    '--hidden-import=shutil',
    '--hidden-import=datetime',
    '--clean',
    '--noconfirm',
])

print("\n>>> Build concluído! .exe está em dist/Salgateria.exe")

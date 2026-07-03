import sys
import os
from dotenv import load_dotenv


def cargar_env():
    if getattr(sys, "frozen", False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    ruta_env = os.path.join(base_path, ".env")
    load_dotenv(ruta_env)
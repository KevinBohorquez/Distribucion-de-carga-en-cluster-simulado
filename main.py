#!/usr/bin/env python3
"""
Punto de entrada principal del Simulador de Balanceo de Carga
"""
import sys
import os

# Añadir el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.gui.main_window import main

if __name__ == "__main__":
    main()

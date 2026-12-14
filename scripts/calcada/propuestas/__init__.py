"""Propuestas opcionales para las páginas calcadas, una por archivo (p1_…, p2_…).

Cada archivo define:
    aplicar(html, dest, rp) -> html   cambia una página (dest = ruta como "psicologia/", rp = "../" hasta docs/)
    preparar(carpeta)                  opcional: crea o copia archivos que necesita (WebP, letras…)

Para quedarte solo con algunas, borra o mueve a _OLD/ los archivos de las que no quieras.
build.py las aplica al regenerar y aplicar_propuestas.py las aplica directamente sobre docs/.
"""
import importlib.util
import os
import re

CARPETA = os.path.dirname(os.path.abspath(__file__))


def cargar():
    modulos = []
    for nombre in sorted(os.listdir(CARPETA)):
        if re.match(r'p\d+_\w+\.py$', nombre):
            spec = importlib.util.spec_from_file_location('propuesta_' + nombre[:-3], os.path.join(CARPETA, nombre))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            modulos.append(m)
    return modulos

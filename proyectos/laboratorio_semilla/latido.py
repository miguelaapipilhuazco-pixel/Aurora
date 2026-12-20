import json
import os
import importlib.util
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
ARCHIVO_ESTADO = os.path.join(BASE_DIR, "estado.json")
CARPETA_SUBHERRAMIENTAS = os.path.join(BASE_DIR, "herramientas")

def ejecutar():
    with open(ARCHIVO_ESTADO, "r", encoding="utf-8") as f:
        estado = json.load(f)
    
    estado["ciclos_vida"] += 1
    estado["ultima_actividad"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    resultados_sub = []

    if os.path.exists(CARPETA_SUBHERRAMIENTAS):
        for archivo in sorted(os.listdir(CARPETA_SUBHERRAMIENTAS)):
            if archivo.endswith(".py") and not archivo.startswith("__"):
                ruta = os.path.join(CARPETA_SUBHERRAMIENTAS, archivo)
                spec = importlib.util.spec_from_file_location(archivo[:-3], ruta)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "ejecutar"):
                    resultados_sub.append(str(mod.ejecutar()))

    estado["ultimo_reporte_herramientas"] = resultados_sub
    with open(ARCHIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=4, ensure_ascii=False)
        
    return f"Proyecto '{estado['nombre']}' activo (Ciclo #{estado['ciclos_vida']}, sub-herramientas: {len(resultados_sub)})."

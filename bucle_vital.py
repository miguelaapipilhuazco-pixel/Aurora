import os
import json
import importlib.util
from datetime import datetime

CARPETA_HERRAMIENTAS = "herramientas"
CARPETA_PROYECTOS = "proyectos"
BITACORA_SALUD = "memoria/bitacora_salud.json"

def cargar_y_ejecutar(nombre_id, ruta_archivo):
    spec = importlib.util.spec_from_file_location(nombre_id, ruta_archivo)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    if hasattr(modulo, "ejecutar"):
        return modulo.ejecutar()
    return "Sin funcion ejecutar()"

def registrar_salud(reporte):
    os.makedirs("memoria", exist_ok=True)
    historial = []
    if os.path.exists(BITACORA_SALUD):
        with open(BITACORA_SALUD, "r", encoding="utf-8") as f:
            historial = json.load(f)
    historial.append(reporte)
    with open(BITACORA_SALUD, "w", encoding="utf-8") as f:
        json.dump(historial[-50:], f, indent=4, ensure_ascii=False)

def ejecutar_ecosistema():
    print("=== INICIANDO LATIDO GLOBAL DE AURORA Y SUS PROYECTOS ===")
    os.makedirs(CARPETA_HERRAMIENTAS, exist_ok=True)
    os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
    
    reporte = {
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "organos_aurora": [],
        "proyectos_vivos": []
    }

    # 1. Ejecutar organos internos de Aurora
    for archivo in sorted(os.listdir(CARPETA_HERRAMIENTAS)):
        if archivo.endswith(".py") and not archivo.startswith("__"):
            nombre = archivo[:-3]
            ruta = os.path.join(CARPETA_HERRAMIENTAS, archivo)
            print(f"\n[AURORA - ORGANO] {nombre}")
            try:
                res = cargar_y_ejecutar(f"organo_{nombre}", ruta)
                print(f"  [OK] {res}")
                reporte["organos_aurora"].append({"modulo": nombre, "estado": "activo", "detalle": str(res)})
            except Exception as e:
                print(f"  [ERROR] {e}")
                reporte["organos_aurora"].append({"modulo": nombre, "estado": "requiere_parche", "error": str(e)})

    # 2. Ejecutar el bucle de cada proyecto creado
    for carpeta in sorted(os.listdir(CARPETA_PROYECTOS)):
        ruta_latido = os.path.join(CARPETA_PROYECTOS, carpeta, "latido.py")
        if os.path.isfile(ruta_latido):
            print(f"\n[PROYECTO VIVO] {carpeta}")
            try:
                res = cargar_y_ejecutar(f"proyecto_{carpeta}", ruta_latido)
                print(f"  [OK] {res}")
                reporte["proyectos_vivos"].append({"proyecto": carpeta, "estado": "activo", "detalle": str(res)})
            except Exception as e:
                print(f"  [ERROR] {e}")
                reporte["proyectos_vivos"].append({"proyecto": carpeta, "estado": "requiere_parche", "error": str(e)})

    registrar_salud(reporte)
    print("\n=== LATIDO GLOBAL COMPLETADO ===")

if __name__ == "__main__":
    ejecutar_ecosistema()

import os
import json
from datetime import datetime

PLANTILLA_LATIDO = '''import json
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
'''

def crear_proyecto_vivo(nombre_proyecto, objetivo):
    slug = nombre_proyecto.lower().replace(" ", "_")
    ruta_proyecto = os.path.join("proyectos", slug)
    os.makedirs(os.path.join(ruta_proyecto, "src"), exist_ok=True)
    os.makedirs(os.path.join(ruta_proyecto, "herramientas"), exist_ok=True)
    
    archivo_estado = os.path.join(ruta_proyecto, "estado.json")
    if not os.path.exists(archivo_estado):
        datos = {
            "nombre": nombre_proyecto,
            "objetivo": objetivo,
            "creado": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "ultima_actividad": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "ciclos_vida": 0,
            "estado": "en_desarrollo"
        }
        with open(archivo_estado, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
            
    with open(os.path.join(ruta_proyecto, "latido.py"), "w", encoding="utf-8") as f:
        f.write(PLANTILLA_LATIDO)
            
    print(f"[FABRICA] Proyecto '{nombre_proyecto}' actualizado/creado en {ruta_proyecto}")
    return ruta_proyecto

if __name__ == "__main__":
    crear_proyecto_vivo("Laboratorio Semilla", "Primer entorno de pruebas autonomo creado por Aurora")

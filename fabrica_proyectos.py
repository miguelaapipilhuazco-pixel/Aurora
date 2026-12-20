import os
import json
from datetime import datetime

PLANTILLA_LATIDO = '''import json
import os
from datetime import datetime

ARCHIVO_ESTADO = os.path.join(os.path.dirname(__file__), "estado.json")

def ejecutar():
    with open(ARCHIVO_ESTADO, "r", encoding="utf-8") as f:
        estado = json.load(f)
    
    estado["ciclos_vida"] += 1
    estado["ultima_actividad"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Aqui Aurora ira ensamblando y probando avances de este proyecto en cada ciclo
    with open(ARCHIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=4, ensure_ascii=False)
        
    return f"Proyecto '{estado['nombre']}' activo (Ciclo #{estado['ciclos_vida']})."
'''

def crear_proyecto_vivo(nombre_proyecto, objetivo):
    slug = nombre_proyecto.lower().replace(" ", "_")
    ruta_proyecto = os.path.join("proyectos", slug)
    os.makedirs(os.path.join(ruta_proyecto, "src"), exist_ok=True)
    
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
            
    archivo_latido = os.path.join(ruta_proyecto, "latido.py")
    if not os.path.exists(archivo_latido):
        with open(archivo_latido, "w", encoding="utf-8") as f:
            f.write(PLANTILLA_LATIDO)
            
    print(f"[FABRICA] Proyecto '{nombre_proyecto}' creado con pulso autonomo en {ruta_proyecto}")
    return ruta_proyecto

if __name__ == "__main__":
    # Creamos el primer proyecto semilla para validar que nace vivo
    crear_proyecto_vivo("Laboratorio Semilla", "Primer entorno de pruebas autonomo creado por Aurora")

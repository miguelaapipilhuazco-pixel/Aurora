import json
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

import os
import ast
import json
import shutil
from datetime import datetime
from sentence_transformers import SentenceTransformer, util

CARPETA_INCUBADORA = "incubadora"
ARCHIVO_ARQUITECTURA = "memoria/arquitectura.json"

# Perfiles semanticos para que Aurora decida donde encaja cada pieza nueva
PERFILES_DESTINO = {
    "organo_aurora": "investigar internet, buscar papers, scraping web, analizar conocimiento, reparar codigo, salud del sistema, memoria global",
    "nucleo_sistema": "sincronizar github, git, orquestador, bucle vital, api servidor, base de datos, autenticacion, configuracion del sistema",
    "proyecto_especifico": "simulacion, circuito, robotica, interfaz web, calculadora, modelo fisico, experimento, laboratorio, aplicacion especifica"
}

def validar_sintaxis(codigo):
    try:
        ast.parse(codigo)
        return True, "Sintaxis valida"
    except SyntaxError as e:
        return False, f"Error de sintaxis en linea {e.lineno}: {e.msg}"

def asegurar_interfaz_viva(codigo, nombre_modulo):
    """Si el codigo nuevo no tiene def ejecutar(), lo envuelve para que herede el bucle infinito."""
    arbol = ast.parse(codigo)
    tiene_ejecutar = any(
        isinstance(nodo, ast.FunctionDef) and nodo.name == "ejecutar"
        for nodo in arbol.body
    )
    if tiene_ejecutar:
        return codigo

    adaptador = f"""

# --- ENSAMBLAJE AUTOMATICO DE INTERFAZ VIVA ---
def ejecutar():
    return "Modulo '{nombre_modulo}' cargado y disponible como libreria auxiliar."
"""
    return codigo + adaptador

def detectar_proyecto_destino(codigo, modelo):
    """Busca si el codigo pertenece a algun proyecto existente en proyectos/."""
    if not os.path.exists("proyectos"):
        return None
    proyectos = [d for d in os.listdir("proyectos") if os.path.isdir(os.path.join("proyectos", d))]
    if not proyectos:
        return None

    # Lee los objetivos de cada proyecto
    descripciones = []
    for p in proyectos:
        ruta_estado = os.path.join("proyectos", p, "estado.json")
        if os.path.exists(ruta_estado):
            with open(ruta_estado, "r", encoding="utf-8") as f:
                datos = json.load(f)
                descripciones.append((p, f"{datos.get('nombre', p)}: {datos.get('objetivo', '')}"))
        else:
            descripciones.append((p, p.replace("_", " ")))

    vec_codigo = modelo.encode(codigo[:1500], convert_to_tensor=True)
    mejor_proyecto = None
    mejor_score = 0.0

    for slug, desc in descripciones:
        score = float(util.cos_sim(vec_codigo, modelo.encode(desc, convert_to_tensor=True)))
        if score > mejor_score:
            mejor_score = score
            mejor_proyecto = slug

    # Si supera el umbral de afinidad, lo asigna directo a ese proyecto
    return mejor_proyecto if mejor_score >= 0.42 else None

def registrar_ensamblaje(registro):
    os.makedirs("memoria", exist_ok=True)
    historial = []
    if os.path.exists(ARCHIVO_ARQUITECTURA):
        with open(ARCHIVO_ARQUITECTURA, "r", encoding="utf-8") as f:
            historial = json.load(f)
    historial.append(registro)
    with open(ARCHIVO_ARQUITECTURA, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=4, ensure_ascii=False)

def ejecutar():
    os.makedirs(CARPETA_INCUBADORA, exist_ok=True)
    archivos_nuevos = [f for f in os.listdir(CARPETA_INCUBADORA) if f.endswith(".py")]
    
    if not archivos_nuevos:
        return "Incubadora limpia. Sin piezas nuevas por ensamblar."

    modelo = SentenceTransformer("all-MiniLM-L6-v2")
    vec_perfiles = {k: modelo.encode(v, convert_to_tensor=True) for k, v in PERFILES_DESTINO.items()}
    ensamblados = 0

    for archivo in archivos_nuevos:
        ruta_origen = os.path.join(CARPETA_INCUBADORA, archivo)
        with open(ruta_origen, "r", encoding="utf-8-sig") as f:
            codigo = f.read()

        valido, msg = validar_sintaxis(codigo)
        if not valido:
            print(f"  [RECHAZADO] {archivo}: {msg}")
            continue

        # 1. Revisar si encaja en un proyecto vivo existente
        proyecto_afinidad = detectar_proyecto_destino(codigo, modelo)
        
        if proyecto_afinidad:
            carpeta_destino = os.path.join("proyectos", proyecto_afinidad, "herramientas")
            os.makedirs(carpeta_destino, exist_ok=True)
            nombre_final = archivo
            tipo_destino = f"proyecto:{proyecto_afinidad}"
        else:
            # 2. Clasificar entre organo de Aurora o nucleo del sistema
            vec_cod = modelo.encode(codigo[:1500], convert_to_tensor=True)
            scores = {k: float(util.cos_sim(vec_cod, v)) for k, v in vec_perfiles.items()}
            categoria = max(scores, key=scores.get)

            if categoria == "nucleo_sistema":
                carpeta_destino = "core_aurora"
                nombre_final = archivo
                tipo_destino = "nucleo_aurora"
            else:
                carpeta_destino = "herramientas"
                existentes = [x for x in os.listdir("herramientas") if x.endswith(".py")]
                indice = f"{len(existentes):02d}"
                nombre_limpio = archivo.lstrip("0123456789_")
                nombre_final = f"{indice}_{nombre_limpio}"
                tipo_destino = "organo_aurora"

        codigo_adaptado = asegurar_interfaz_viva(codigo, nombre_final[:-3])
        ruta_final = os.path.join(carpeta_destino, nombre_final)

        with open(ruta_final, "w", encoding="utf-8") as f:
            f.write(codigo_adaptado)
        os.remove(ruta_origen)

        registrar_ensamblaje({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "archivo_original": archivo,
            "destino": ruta_final.replace("\\", "/"),
            "clasificacion": tipo_destino
        })
        ensamblados += 1
        print(f"  [ENSAMBLADO INTELIGENTE] {archivo} ---> {ruta_final} ({tipo_destino})")

    return f"Ensambladas {ensamblados} herramientas nuevas de forma autonoma."

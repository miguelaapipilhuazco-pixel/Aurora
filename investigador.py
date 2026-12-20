import os
import json
import arxiv
import requests
import networkx as nx
from datetime import datetime
from sentence_transformers import SentenceTransformer, util
from sincronizar_nube import sincronizar

os.makedirs("memoria", exist_ok=True)
ARCHIVO_MEMORIA = "memoria/conocimiento.json"
ARCHIVO_GRAFO = "memoria/grafo_aurora.graphml"

print("Despertando nucleo neuronal de Aurora...")
modelo_neuronal = SentenceTransformer("all-MiniLM-L6-v2")

def cargar_memoria():
    if os.path.exists(ARCHIVO_MEMORIA):
        with open(ARCHIVO_MEMORIA, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"proyecto": "Aurora", "version": "1.1-Fase1-Validada", "hallazgos": []}

def guardar_memoria(datos):
    with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def es_conocimiento_nuevo(texto, vectores_previos, umbral=0.75):
    if vectores_previos is None:
        return True
    vector_actual = modelo_neuronal.encode(texto, convert_to_tensor=True)
    similitudes = util.cos_sim(vector_actual, vectores_previos)
    return float(similitudes.max()) <= umbral

def investigar_tecnologia(tema_semilla, max_resultados=3):
    memoria = cargar_memoria()
    memoria["version"] = "1.1-Fase1-Validada"
    
    hallazgos_previos = [h["resumen"] for h in memoria["hallazgos"]]
    vectores_previos = modelo_neuronal.encode(hallazgos_previos, convert_to_tensor=True) if hallazgos_previos else None
    
    grafo = nx.read_graphml(ARCHIVO_GRAFO) if os.path.exists(ARCHIVO_GRAFO) else nx.Graph()
    grafo.add_node(tema_semilla, tipo="tema_semilla")

    nuevos_descubrimientos = 0

    # FUENTE 1: Ciencia de la Computacion e IA (arXiv filtrado)
    print(f"\n[1/2] Buscando avances cientificos en IA/Software sobre: '{tema_semilla}'...")
    cliente = arxiv.Client()
    consulta_filtrada = f"({tema_semilla}) AND (cat:cs.AI OR cat:cs.SE OR cat:cs.LG OR cat:cs.DC)"
    busqueda = arxiv.Search(
        query=consulta_filtrada,
        max_results=max_resultados,
        sort_by=arxiv.SortCriterion.Relevance
    )

    for resultado in cliente.results(busqueda):
        titulo = resultado.title.replace("\n", " ")
        resumen = resultado.summary.replace("\n", " ")
        url = resultado.entry_id

        if es_conocimiento_nuevo(resumen, vectores_previos):
            memoria["hallazgos"].append({
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "tipo": "investigacion_cientifica",
                "tema": tema_semilla,
                "titulo": titulo,
                "resumen": resumen[:350] + "...",
                "fuente": url
            })
            grafo.add_node(titulo, tipo="paper", url=url)
            grafo.add_edge(tema_semilla, titulo)
            nuevos_descubrimientos += 1
            print(f"  [NUEVO PAPER] {titulo}")
        else:
            print(f"  [OMITIDO - YA CONOCIDO] {titulo[:55]}...")

    # FUENTE 2: Herramientas y Programas Open Source (GitHub API oficial)
    print(f"\n[2/2] Buscando programas y herramientas en la nube en GitHub sobre: '{tema_semilla}'...")
    url_gh = "https://github.com"
    parametros = {
        "q": tema_semilla,
        "sort": "stars",
        "order": "desc",
        "per_page": max_resultados
    }
    respuesta = requests.get(url_gh, params=parametros, headers={"Accept": "application/vnd.github.v3+json"})
    
    if respuesta.status_code == 200:
        repos = respuesta.json().get("items", [])
        for repo in repos:
            nombre = repo["full_name"]
            desc = repo["description"] or "Sin descripcion"
            url = repo["html_url"]
            lenguaje = repo["language"] or "Varios"
            texto_eval = f"{nombre}: {desc} ({lenguaje})"

            if es_conocimiento_nuevo(texto_eval, vectores_previos):
                memoria["hallazgos"].append({
                    "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "tipo": "herramienta_github",
                    "tema": tema_semilla,
                    "titulo": nombre,
                    "lenguaje": lenguaje,
                    "resumen": desc,
                    "fuente": url
                })
                grafo.add_node(nombre, tipo="herramienta", url=url)
                grafo.add_edge(tema_semilla, nombre)
                nuevos_descubrimientos += 1
                print(f"  [NUEVA HERRAMIENTA] {nombre} [{lenguaje}]")
            else:
                print(f"  [OMITIDO - YA CONOCIDO] {nombre}")
    else:
        print(f"  [AVISO] GitHub API respondio con codigo {respuesta.status_code}")

    guardar_memoria(memoria)
    nx.write_graphml(grafo, ARCHIVO_GRAFO)
    print(f"\nCiclo terminado. Aurora aprendio {nuevos_descubrimientos} elementos nuevos.")
    
    if nuevos_descubrimientos > 0:
        sincronizar()

if __name__ == "__main__":
    investigar_tecnologia("cloud automation AI agent", max_resultados=3)

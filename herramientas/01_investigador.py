import os
import json
import random
import arxiv
import subprocess
import networkx as nx
from datetime import datetime
from sentence_transformers import SentenceTransformer, util

ARCHIVO_MEMORIA = "memoria/conocimiento.json"
ARCHIVO_GRAFO = "memoria/grafo_aurora.graphml"

TEMAS_BASE = [
    "cloud automation AI agent",
    "autonomous coding self-healing software",
    "open source electronic circuit simulation python",
    "local neural network optimization cpu",
    "progressive web app dynamic interface generation",
    "open source robotics simulation framework"
]

def cargar_memoria():
    if os.path.exists(ARCHIVO_MEMORIA):
        with open(ARCHIVO_MEMORIA, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    return {"proyecto": "Aurora", "version": "2.0-Organismo-Modular", "hallazgos": []}

def guardar_memoria(datos):
    with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def elegir_tema(memoria):
    hallazgos = memoria.get("hallazgos", [])
    if len(hallazgos) > 3 and random.random() > 0.5:
        ultimo = random.choice(hallazgos[-5:])
        palabras = [p for p in ultimo["titulo"].split() if len(p) > 5 and p.isalpha()]
        if len(palabras) >= 2:
            return f"{random.choice(palabras)} {random.choice(palabras)} open source"
    return random.choice(TEMAS_BASE)

def ejecutar():
    os.makedirs("memoria", exist_ok=True)
    modelo_neuronal = SentenceTransformer("all-MiniLM-L6-v2")
    memoria = cargar_memoria()
    memoria["version"] = "2.0-Organismo-Modular"
    tema_semilla = elegir_tema(memoria)

    hallazgos_previos = [f"{h['titulo']} - {h['resumen']}" for h in memoria["hallazgos"]]
    vectores_previos = modelo_neuronal.encode(hallazgos_previos, convert_to_tensor=True) if hallazgos_previos else None

    grafo = nx.read_graphml(ARCHIVO_GRAFO) if os.path.exists(ARCHIVO_GRAFO) else nx.Graph()
    grafo.add_node(tema_semilla, tipo="tema_semilla")

    def es_nuevo(texto):
        if vectores_previos is None:
            return True
        sim = util.cos_sim(modelo_neuronal.encode(texto, convert_to_tensor=True), vectores_previos)
        return float(sim.max()) <= 0.78

    nuevos = 0
    print(f"  [Investigador] Explorando tema: '{tema_semilla}'")

    cliente = arxiv.Client()
    busqueda = arxiv.Search(
        query=f"({tema_semilla}) AND (cat:cs.AI OR cat:cs.SE OR cat:cs.LG OR cat:cs.DC)",
        max_results=3,
        sort_by=arxiv.SortCriterion.Relevance
    )
    for res in cliente.results(busqueda):
        titulo = res.title.replace("\n", " ")
        resumen = res.summary.replace("\n", " ")
        if es_nuevo(f"{titulo} - {resumen}"):
            memoria["hallazgos"].append({
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "tipo": "investigacion_cientifica",
                "tema": tema_semilla,
                "titulo": titulo,
                "resumen": resumen,
                "fuente": res.entry_id
            })
            grafo.add_node(titulo, tipo="paper", url=res.entry_id)
            grafo.add_edge(tema_semilla, titulo)
            nuevos += 1

    endpoint = f"search/repositories?q={tema_semilla.replace(' ', '+')}&sort=stars&order=desc&per_page=3"
    proc = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True, encoding="utf-8")
    if proc.returncode == 0:
        for repo in json.loads(proc.stdout).get("items", []):
            nombre = repo["full_name"]
            desc = repo["description"] or "Sin descripcion"
            if es_nuevo(f"{nombre} - {desc}"):
                memoria["hallazgos"].append({
                    "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "tipo": "herramienta_github",
                    "tema": tema_semilla,
                    "titulo": nombre,
                    "lenguaje": repo["language"] or "Varios",
                    "resumen": desc,
                    "fuente": repo["html_url"]
                })
                grafo.add_node(nombre, tipo="herramienta", url=repo["html_url"])
                grafo.add_edge(tema_semilla, nombre)
                nuevos += 1

    guardar_memoria(memoria)
    nx.write_graphml(grafo, ARCHIVO_GRAFO)
    return f"Aprendidos {nuevos} conceptos nuevos sobre '{tema_semilla}'."

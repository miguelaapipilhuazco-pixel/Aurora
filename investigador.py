import os
import json
import arxiv
import networkx as nx
from datetime import datetime
from sentence_transformers import SentenceTransformer, util

os.makedirs("memoria", exist_ok=True)
ARCHIVO_MEMORIA = "memoria/conocimiento.json"
ARCHIVO_GRAFO = "memoria/grafo_aurora.graphml"

print("Despertando nucleo neuronal de Aurora...")
modelo_neuronal = SentenceTransformer("all-MiniLM-L6-v2")

def cargar_memoria():
    if os.path.exists(ARCHIVO_MEMORIA):
        with open(ARCHIVO_MEMORIA, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"proyecto": "Aurora", "version": "1.0-Fase1", "hallazgos": []}

def guardar_memoria(datos):
    with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def investigar_tecnologia(tema_semilla, max_resultados=5):
    memoria = cargar_memoria()
    hallazgos_previos = [h["resumen"] for h in memoria["hallazgos"]]
    
    vectores_previos = modelo_neuronal.encode(hallazgos_previos, convert_to_tensor=True) if hallazgos_previos else None
    
    grafo = nx.read_graphml(ARCHIVO_GRAFO) if os.path.exists(ARCHIVO_GRAFO) else nx.Graph()
    grafo.add_node(tema_semilla, tipo="tema_semilla")

    print(f"Aurora esta investigando sobre: '{tema_semilla}'...")
    cliente = arxiv.Client()
    busqueda = arxiv.Search(
        query=tema_semilla,
        max_results=max_resultados,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    nuevos_descubrimientos = 0

    for resultado in cliente.results(busqueda):
        titulo = resultado.title.replace("\n", " ")
        resumen = resultado.summary.replace("\n", " ")
        url = resultado.entry_id

        es_nuevo = True
        if vectores_previos is not None:
            vector_actual = modelo_neuronal.encode(resumen, convert_to_tensor=True)
            similitudes = util.cos_sim(vector_actual, vectores_previos)
            if float(similitudes.max()) > 0.75:
                es_nuevo = False

        if es_nuevo:
            nuevo_registro = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "tema": tema_semilla,
                "titulo": titulo,
                "resumen": resumen[:400] + "...",
                "fuente": url
            }
            memoria["hallazgos"].append(nuevo_registro)
            
            grafo.add_node(titulo, tipo="hallazgo", url=url)
            grafo.add_edge(tema_semilla, titulo)
            
            nuevos_descubrimientos += 1
            print(f"[NUEVO] Hallazgo aprendido: {titulo}")
        else:
            print(f"[OMITIDO] Conocimiento redundante: {titulo[:50]}...")

    guardar_memoria(memoria)
    nx.write_graphml(grafo, ARCHIVO_GRAFO)
    print(f"\nCiclo terminado. Aurora aprendio {nuevos_descubrimientos} conceptos nuevos.")

if __name__ == "__main__":
    investigar_tecnologia("autonomous AI agents open source tools", max_resultados=5)

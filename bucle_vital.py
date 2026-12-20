import os
import json
import random
from investigador import investigar_tecnologia, cargar_memoria

TEMAS_BASE = [
    "cloud automation AI agent",
    "autonomous coding self-healing software",
    "open source electronic circuit simulation python",
    "local neural network optimization cpu",
    "progressive web app dynamic interface generation",
    "open source robotics simulation framework"
]

def elegir_siguiente_tema():
    memoria = cargar_memoria()
    hallazgos = memoria.get("hallazgos", [])
    
    # Si ya tiene experiencia, 50% de probabilidad de mutar un tema basado en lo aprendido
    if len(hallazgos) > 3 and random.random() > 0.5:
        ultimo = random.choice(hallazgos[-5:])
        palabras = [p for p in ultimo["titulo"].split() if len(p) > 5 and p.isalpha()]
        if len(palabras) >= 2:
            tema_mutado = f"{random.choice(palabras)} {random.choice(palabras)} open source"
            print(f"[MUTACION DE CURIOSIDAD] Aurora genero un nuevo tema: '{tema_mutado}'")
            return tema_mutado

    tema = random.choice(TEMAS_BASE)
    print(f"[EXPLORACION BASE] Aurora selecciono: '{tema}'")
    return tema

if __name__ == "__main__":
    print("=== INICIANDO LATIDO AUTONOMO DE AURORA ===")
    tema_actual = elegir_siguiente_tema()
    investigar_tecnologia(tema_actual, max_resultados=3)
    print("=== LATIDO COMPLETADO. EN ESPERA DEL SIGUIENTE CICLO ===")

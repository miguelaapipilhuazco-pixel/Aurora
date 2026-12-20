import subprocess
from datetime import datetime

def sincronizar():
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mensaje = f"Aurora Memoria Update: {fecha}"
    
    print("Subiendo memoria de Aurora a GitHub...")
    try:
        subprocess.run(["git", "add", "."], check=True)
        estado = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
        if not estado.stdout.strip():
            print("Sin cambios nuevos en la memoria para subir.")
            return
            
        subprocess.run(["git", "commit", "-m", mensaje], check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
        print("Memoria sincronizada en la nube correctamente.")
    except subprocess.CalledProcessError as e:
        print(f"Error al sincronizar con GitHub: {e}")

if __name__ == "__main__":
    sincronizar()

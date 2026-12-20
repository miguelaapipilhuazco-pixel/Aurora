import subprocess
from datetime import datetime

def sincronizar():
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mensaje = f"Aurora Memoria Update: {fecha}"
    
    print("Sincronizando con la memoria de Aurora en GitHub...")
    try:
        subprocess.run(["git", "add", "."], check=True)
        estado = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
        if estado.stdout.strip():
            subprocess.run(["git", "commit", "-m", mensaje], check=True)
        
        # Integra primero cualquier avance que Aurora haya hecho en la nube
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
        print("Memoria y creaciones sincronizadas en la nube correctamente.")
    except subprocess.CalledProcessError as e:
        print(f"Error al sincronizar con GitHub: {e}")

if __name__ == "__main__":
    sincronizar()

import os
import shutil
from pathlib import Path

# Definición de categorías y extensiones asociadas
CATEGORIAS = {
    "Documentos": [
        ".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".epub"
    ],
    "Imagenes": [
        ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"
    ],
    "Instaladores_y_Paquetes": [
        ".exe", ".msi", ".pkg", ".dmg", ".deb", ".rpm", ".apk", ".AppImage"
    ],
    "Comprimidos": [
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"
    ],
    "Audio_y_Video": [
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".mp4", ".mkv", ".avi", ".mov", ".webm"
    ],
    "Codigo_y_Scripts": [
        ".py", ".java", ".cpp", ".c", ".js", ".ts", ".html", ".css", ".json", ".sql", ".sh"
    ]
}

def obtener_carpeta_destino(extension: str) -> str:
    """Retorna el nombre de la carpeta según la extensión."""
    ext = extension.lower()
    for categoria, extensiones in CATEGORIAS.items():
        if ext in extensiones:
            return categoria
    return "Otros"

def mover_archivo_seguro(origen: Path, carpeta_destino: Path):
    """Mueve el archivo agregando un sufijo numérico si el nombre ya existe."""
    destino = carpeta_destino / origen.name
    contador = 1
    
    # Manejar colisiones de nombres (ej: archivo(1).pdf)
    while destino.exists():
        nuevo_nombre = f"{origen.stem}({contador}){origen.suffix}"
        destino = carpeta_destino / nuevo_nombre
        contador += 1
        
    shutil.move(str(origen), str(destino))

def ordenar_descargas():
    # Detecta automáticamente ~/Downloads
    ruta_descargas = Path.home() / "Downloads"
    
    # Si tu sistema está en español y usa ~/Descargas:
    if not ruta_descargas.exists():
        ruta_descargas = Path.home() / "Descargas"
        
    if not ruta_descargas.exists():
        print("No se encontró la carpeta de Descargas.")
        return

    nombres_categorias = set(CATEGORIAS.keys()) | {"Otros"}
    archivos_movidos = 0

    for elemento in ruta_descargas.iterdir():
        # Ignorar subcarpetas ya creadas o carpetas existentes
        if elemento.is_dir() or elemento.name in nombres_categorias:
            continue
        
        # Ignorar archivos ocultos o temporales
        if elemento.name.startswith(".") or elemento.name.endswith(".crdownload") or elemento.name.endswith(".part"):
            continue

        categoria = obtener_carpeta_destino(elemento.suffix)
        directorio_destino = ruta_descargas / categoria
        directorio_destino.mkdir(exist_ok=True)

        mover_archivo_seguro(elemento, directorio_destino)
        archivos_movidos += 1

    print(f"Organización completada. Se movieron {archivos_movidos} archivos.")

if __name__ == "__main__":
    ordenar_descargas()
"""Ordena una carpeta (por defecto, Descargas) moviendo cada archivo a una subcarpeta según su tipo.

Uso:
    python main.py                      # ordena ~/Downloads o ~/Descargas
    python main.py C:/Users/Leo/Desktop # ordena otra carpeta
    python main.py --simular            # muestra qué haría, sin mover nada
    python main.py --deshacer           # devuelve los archivos a donde estaban
"""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

CATEGORIAS: dict[str, set[str]] = {
    "Documentos": {".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".epub", ".md"},
    "Imagenes": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico", ".heic"},
    "Instaladores_y_Paquetes": {".exe", ".msi", ".pkg", ".dmg", ".deb", ".rpm", ".apk", ".appimage"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Audio_y_Video": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "Codigo_y_Scripts": {".py", ".java", ".cpp", ".c", ".js", ".ts", ".html", ".css", ".json", ".sql", ".sh"},
}
OTROS = "Otros"

# Descargas que el navegador todavía no termina: moverlas las rompería.
EXTENSIONES_INCOMPLETAS = {".crdownload", ".part", ".tmp", ".download"}

# Aquí se anota cada movimiento, para poder deshacerlo después.
REGISTRO = ".ordenar_registro.json"


@dataclass(frozen=True)
class Movimiento:
    origen: Path
    destino: Path


def categoria_de(archivo: Path) -> str:
    """Devuelve la subcarpeta que le corresponde a un archivo según su extensión."""
    extension = archivo.suffix.lower()
    for categoria, extensiones in CATEGORIAS.items():
        if extension in extensiones:
            return categoria
    return OTROS


def debe_ignorarse(archivo: Path) -> bool:
    """Archivos que no se tocan: carpetas, ocultos, descargas a medias y el propio registro."""
    return (
        not archivo.is_file()
        or archivo.name.startswith(".")
        or archivo.suffix.lower() in EXTENSIONES_INCOMPLETAS
    )


def destino_libre(carpeta: Path, nombre: str) -> Path:
    """Si ya existe un archivo con ese nombre, agrega (1), (2), ... para no pisarlo."""
    destino = carpeta / nombre
    base, extension = Path(nombre).stem, Path(nombre).suffix
    contador = 1
    while destino.exists():
        destino = carpeta / f"{base}({contador}){extension}"
        contador += 1
    return destino


def planificar(carpeta: Path) -> list[Movimiento]:
    """Calcula qué archivo va a dónde, sin mover nada todavía."""
    movimientos = []
    reservados: set[Path] = set()  # nombres ya asignados en este mismo plan
    for archivo in sorted(carpeta.iterdir()):
        if debe_ignorarse(archivo):
            continue
        subcarpeta = carpeta / categoria_de(archivo)
        destino = destino_libre(subcarpeta, archivo.name)
        contador = 1
        while destino in reservados:
            destino = subcarpeta / f"{archivo.stem}({contador}){archivo.suffix}"
            contador += 1
        reservados.add(destino)
        movimientos.append(Movimiento(archivo, destino))
    return movimientos


def ejecutar(carpeta: Path, movimientos: list[Movimiento]) -> None:
    """Mueve los archivos y deja un registro para poder deshacer."""
    hechos = []
    for m in movimientos:
        m.destino.parent.mkdir(exist_ok=True)
        shutil.move(str(m.origen), str(m.destino))
        hechos.append({"origen": m.origen.name, "destino": str(m.destino.relative_to(carpeta))})
    if hechos:
        (carpeta / REGISTRO).write_text(json.dumps(hechos, ensure_ascii=False, indent=2), encoding="utf-8")


def deshacer(carpeta: Path) -> int:
    """Devuelve a la carpeta principal los archivos del último orden. Retorna cuántos volvieron."""
    registro = carpeta / REGISTRO
    if not registro.exists():
        return 0
    devueltos = 0
    for m in json.loads(registro.read_text(encoding="utf-8")):
        actual = carpeta / m["destino"]
        if actual.exists():
            shutil.move(str(actual), str(destino_libre(carpeta, m["origen"])))
            devueltos += 1
    registro.unlink()
    for subcarpeta in [*CATEGORIAS, OTROS]:  # borra las subcarpetas que quedaron vacías
        ruta = carpeta / subcarpeta
        if ruta.is_dir() and not any(ruta.iterdir()):
            ruta.rmdir()
    return devueltos


def carpeta_descargas() -> Path | None:
    for nombre in ("Downloads", "Descargas"):
        ruta = Path.home() / nombre
        if ruta.is_dir():
            return ruta
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ordena los archivos de una carpeta por tipo.")
    parser.add_argument("carpeta", nargs="?", type=Path, help="carpeta a ordenar (por defecto, Descargas)")
    parser.add_argument("--simular", action="store_true", help="muestra qué haría, sin mover nada")
    parser.add_argument("--deshacer", action="store_true", help="devuelve los archivos del último orden")
    args = parser.parse_args(argv)

    carpeta = args.carpeta or carpeta_descargas()
    if carpeta is None or not carpeta.is_dir():
        print(f"No se encontró la carpeta: {carpeta or 'Descargas'}")
        return 1

    if args.deshacer:
        print(f"Se devolvieron {deshacer(carpeta)} archivos a {carpeta}.")
        return 0

    movimientos = planificar(carpeta)
    if not movimientos:
        print("No hay archivos para ordenar.")
        return 0

    if args.simular:
        for m in movimientos:
            print(f"  {m.origen.name}  ->  {m.destino.relative_to(carpeta)}")

    resumen = Counter(m.destino.parent.name for m in movimientos)
    accion = "Se moverían" if args.simular else "Se movieron"
    if not args.simular:
        ejecutar(carpeta, movimientos)
    print(f"{accion} {len(movimientos)} archivos:")
    for categoria, cantidad in resumen.most_common():
        print(f"  {categoria}: {cantidad}")
    if not args.simular:
        print("Si algo quedó mal, ejecuta: python main.py --deshacer")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

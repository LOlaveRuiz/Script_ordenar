# Script_ordenar

![CI](https://github.com/LOlaveRuiz/Script_ordenar/actions/workflows/ci.yml/badge.svg)

Script en Python que ordena la carpeta de Descargas (o cualquier otra) moviendo cada archivo a una subcarpeta según su tipo: Documentos, Imagenes, Comprimidos, Audio_y_Video, etc.

Solo usa la librería estándar, no hay que instalar nada para usarlo.

## Uso

```bash
python main.py                  # ordena ~/Downloads o ~/Descargas
python main.py --simular        # muestra qué haría, sin mover nada
python main.py C:\ruta\carpeta  # ordena otra carpeta
python main.py --deshacer       # devuelve los archivos a donde estaban
```

Ejemplo de salida:

```
Se movieron 4 archivos:
  Documentos: 1
  Imagenes: 1
  Instaladores_y_Paquetes: 1
  Comprimidos: 1
Si algo quedó mal, ejecuta: python main.py --deshacer
```

## Qué cuida

- **No pisa archivos:** si ya existe `cv.pdf` en Documentos, el nuevo queda como `cv(1).pdf`.
- **No toca descargas a medias** (`.crdownload`, `.part`, `.tmp`), archivos ocultos ni subcarpetas.
- **Se puede deshacer:** cada orden queda anotado en `.ordenar_registro.json` y `--deshacer` lo revierte.
- **Modo simulación** para revisar antes de mover.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

16 pruebas con carpetas temporales (`tmp_path` de pytest), así nunca tocan tus archivos reales. GitHub Actions las corre en Linux y Windows en cada push.

Las pruebas encontraron un error de la primera versión: los archivos `.AppImage` iban a "Otros", porque la extensión se pasaba a minúsculas pero la lista tenía `.AppImage` con mayúsculas.

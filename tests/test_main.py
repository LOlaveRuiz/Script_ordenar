from pathlib import Path

import pytest

from main import categoria_de, deshacer, ejecutar, main, planificar


def crear(carpeta: Path, *nombres: str) -> None:
    for nombre in nombres:
        (carpeta / nombre).write_text("x", encoding="utf-8")


@pytest.mark.parametrize("nombre, categoria", [
    ("informe.pdf", "Documentos"),
    ("FOTO.JPG", "Imagenes"),                         # mayúsculas
    ("Programa.AppImage", "Instaladores_y_Paquetes"),  # antes no se reconocía
    ("respaldo.tar.gz", "Comprimidos"),
    ("script.py", "Codigo_y_Scripts"),
    ("archivo.raro", "Otros"),
    ("sin_extension", "Otros"),
])
def test_clasifica_por_extension(nombre, categoria):
    assert categoria_de(Path(nombre)) == categoria


def test_ordena_cada_archivo_en_su_carpeta(tmp_path):
    crear(tmp_path, "a.pdf", "b.png", "c.zip")

    main([str(tmp_path)])

    assert (tmp_path / "Documentos" / "a.pdf").exists()
    assert (tmp_path / "Imagenes" / "b.png").exists()
    assert (tmp_path / "Comprimidos" / "c.zip").exists()


def test_no_toca_descargas_a_medias_ocultos_ni_carpetas(tmp_path):
    crear(tmp_path, "video.mp4.crdownload", "juego.part", ".oculto.pdf")
    (tmp_path / "mi_carpeta").mkdir()

    main([str(tmp_path)])

    for nombre in ["video.mp4.crdownload", "juego.part", ".oculto.pdf", "mi_carpeta"]:
        assert (tmp_path / nombre).exists()


def test_no_pisa_archivos_con_el_mismo_nombre(tmp_path):
    (tmp_path / "Documentos").mkdir()
    (tmp_path / "Documentos" / "cv.pdf").write_text("viejo", encoding="utf-8")
    (tmp_path / "cv.pdf").write_text("nuevo", encoding="utf-8")

    main([str(tmp_path)])

    assert (tmp_path / "Documentos" / "cv.pdf").read_text(encoding="utf-8") == "viejo"
    assert (tmp_path / "Documentos" / "cv(1).pdf").read_text(encoding="utf-8") == "nuevo"


def test_simular_no_mueve_nada(tmp_path, capsys):
    crear(tmp_path, "a.pdf", "b.png")

    main([str(tmp_path), "--simular"])

    assert (tmp_path / "a.pdf").exists() and (tmp_path / "b.png").exists()
    assert not (tmp_path / "Documentos").exists()
    assert "Se moverían 2 archivos" in capsys.readouterr().out


def test_deshacer_devuelve_todo_como_estaba(tmp_path):
    crear(tmp_path, "a.pdf", "b.png", "c.xyz")
    antes = sorted(p.name for p in tmp_path.iterdir())

    main([str(tmp_path)])
    devueltos = deshacer(tmp_path)

    assert devueltos == 3
    assert sorted(p.name for p in tmp_path.iterdir()) == antes


def test_deshacer_sin_registro_no_hace_nada(tmp_path):
    assert deshacer(tmp_path) == 0


def test_el_plan_no_repite_destinos(tmp_path):
    crear(tmp_path, "a.pdf", "b.pdf")
    destinos = [m.destino for m in planificar(tmp_path)]
    assert len(destinos) == len(set(destinos))


def test_carpeta_inexistente_devuelve_error(tmp_path):
    assert main([str(tmp_path / "no-existe")]) == 1


def test_ejecutar_sin_movimientos_no_crea_registro(tmp_path):
    ejecutar(tmp_path, [])
    assert not (tmp_path / ".ordenar_registro.json").exists()

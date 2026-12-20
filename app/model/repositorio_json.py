"""Gestor de ficheros JSON (capa Modelo).

Lee y escribe los ficheros de la carpeta data/ de la raíz del proyecto.
Los controladores usan esta clase y nunca abren los .json directamente.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import sys
from pathlib import Path
from typing import Any
import time


class RepositorioJSON:
    # prefijo de id -> (entidad/fichero, número de dígitos del id)
    PREFIJOS: dict[str, tuple[str, int]] = {
        "u": ("usuarios", 3),
        "r": ("reservas", 3),
        "ru": ("registros_uso", 3),
        "n": ("notificaciones", 3),
        "s": ("sombrillas", 2),
        "p": ("plazas", 2),
        "f": ("farolas", 2),
        "se": ("sensores", 2),
        "m": ("medidas", 3),
        "a": ("alertas", 3),
    }

    def __init__(self, ruta: Path | str | None = None) -> None:
        # Por defecto: <raíz del proyecto>/data (este fichero está en app/model/)
        if ruta is None:

            if getattr(sys, "frozen", False):

                ruta = Path(sys.executable).parent / "data"

            else:

                ruta = Path(__file__).resolve().parents[2] / "data"
        self._ruta = Path(ruta)
        self._ruta.mkdir(parents=True, exist_ok=True)

    @property
    def ruta(self) -> Path:
        return self._ruta

    def cargar(self, entidad: str) -> list[dict]:
        """Devuelve la lista de registros de la entidad ([] si no existe el fichero)."""
        datos = self._leer(entidad, [])
        if not isinstance(datos, list):
            raise ValueError(f"{entidad}.json debe contener una lista")
        return datos

    def guardar(self, entidad: str, datos: list[dict]) -> None:
        """Sobrescribe el fichero de la entidad con la lista completa."""
        self._escribir(entidad, datos)

    def siguiente_id(self, prefijo: str) -> str:
        """Genera el siguiente id libre: 'u' -> 'u005', 'se' -> 'se05'."""
        if prefijo not in self.PREFIJOS:
            raise ValueError(f"Prefijo de id desconocido: {prefijo!r}")
        entidad, ancho = self.PREFIJOS[prefijo]
        maximo = 0
        for registro in self.cargar(entidad):
            id_ = str(registro.get("id", ""))
            resto = id_[len(prefijo):]
            if id_.startswith(prefijo) and resto.isdigit():
                maximo = max(maximo, int(resto))
        return f"{prefijo}{maximo + 1:0{ancho}d}"


    def cargar_objeto(self, entidad: str) -> dict:
        datos = self._leer(entidad, {})
        if not isinstance(datos, dict):
            raise ValueError(f"{entidad}.json debe contener un objeto")
        return datos

    def guardar_objeto(self, entidad: str, datos: dict) -> None:
        self._escribir(entidad, datos)


    def _fichero(self, entidad: str) -> Path:
        if not re.fullmatch(r"[a-z_]+", entidad):
            raise ValueError(f"Nombre de entidad no válido: {entidad!r}")
        return self._ruta / f"{entidad}.json"

    def _leer(self, entidad: str, por_defecto: Any) -> Any:
        fichero = self._fichero(entidad)
        if not fichero.exists():
            return por_defecto
        try:
            with open(fichero, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"{fichero.name} no es un JSON válido: {e}") from e

    def _escribir(self, entidad: str, datos: Any) -> None:

        fichero = self._fichero(entidad)

        # Creamos un archivo temporal para proteger el JSON original.
        fd, tmp = tempfile.mkstemp(
            dir=self._ruta,
            suffix=".tmp"
        )

        try:

            # Escribimos todos los datos en el archivo temporal.
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(
                    datos,
                    f,
                    ensure_ascii=False,
                    indent=2
                )

            # Intentamos sustituir el archivo original.
            # Si Windows lo bloquea temporalmente, esperamos y reintentamos.

            max_intentos = 5

            for intento in range(max_intentos):

                try:

                    os.replace(tmp, fichero)

                    return

                except PermissionError:

                    if intento == max_intentos - 1:
                        raise

                    time.sleep(0.2)

        finally:

            # Eliminamos el temporal si todavía existe.
            if os.path.exists(tmp):
                os.remove(tmp)
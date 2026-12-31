"""Persistencia JSON y archivado diario de medidas."""
from __future__ import annotations
import json
import os
import re
import tempfile
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any

class RepositorioJSON:
    PREFIJOS: dict[str, tuple[str, int]] = {
        'u': ('usuarios', 3), 'r': ('reservas', 3),
        'ru': ('registros_uso', 3), 'n': ('notificaciones', 3),
        's': ('sombrillas', 2), 'p': ('plazas', 2),
        'f': ('farolas', 2), 'se': ('sensores', 2),
        'm': ('medidas', 3), 'a': ('alertas', 3),
    }

    def __init__(self, ruta: Path | str | None = None) -> None:
        if ruta is None:
            ruta = (Path(sys.executable).parent / 'data' if getattr(sys, 'frozen', False)
                    else Path(__file__).resolve().parents[2] / 'data')
        self._ruta = Path(ruta)
        self._ruta.mkdir(parents=True, exist_ok=True)
        self._contador_medidas = None

    @property
    def ruta(self) -> Path:
        return self._ruta

    def cargar(self, entidad: str) -> list[dict]:
        datos = self._leer(entidad, [])
        if not isinstance(datos, list):
            raise ValueError(f'{entidad}.json debe contener una lista')
        return datos

    def guardar(self, entidad: str, datos: list[dict]) -> None:
        self._escribir(entidad, datos)

    def cargar_objeto(self, entidad: str) -> dict:
        datos = self._leer(entidad, {})
        if not isinstance(datos, dict):
            raise ValueError(f'{entidad}.json debe contener un objeto')
        return datos

    def guardar_objeto(self, entidad: str, datos: dict) -> None:
        self._escribir(entidad, datos)

    def siguiente_id(self, prefijo: str) -> str:
        if prefijo not in self.PREFIJOS:
            raise ValueError(f'Prefijo de id desconocido: {prefijo!r}')
        entidad, ancho = self.PREFIJOS[prefijo]
        if prefijo == 'm':
            if self._contador_medidas is None:
                maximo = self._maximo_id(self.cargar('medidas'), 'm')
                carpeta = self._ruta / 'historico'
                if carpeta.exists():
                    for archivo in carpeta.glob('medidas_????-??-??.json'):
                        datos = self._leer_archivo(archivo, [])
                        if not isinstance(datos, list):
                            raise ValueError(f'{archivo.name} debe contener una lista')
                        maximo = max(maximo, self._maximo_id(datos, 'm'))
                self._contador_medidas = maximo
            self._contador_medidas += 1
            return f'm{self._contador_medidas:0{ancho}d}'
        return f'{prefijo}{self._maximo_id(self.cargar(entidad), prefijo)+1:0{ancho}d}'

    @staticmethod
    def _maximo_id(registros, prefijo):
        maximo = 0
        for registro in registros:
            identificador = str(registro.get('id', ''))
            resto = identificador[len(prefijo):]
            if identificador.startswith(prefijo) and resto.isdigit():
                maximo = max(maximo, int(resto))
        return maximo

    def _fichero(self, entidad: str) -> Path:
        if not re.fullmatch(r'[a-z_]+', entidad):
            raise ValueError(f'Nombre de entidad no válido: {entidad!r}')
        return self._ruta / f'{entidad}.json'

    @staticmethod
    def _leer_archivo(fichero: Path, por_defecto: Any) -> Any:
        if not fichero.exists():
            return por_defecto
        try:
            with fichero.open('r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f'{fichero.name} no es un JSON válido: {e}') from e

    def _leer(self, entidad: str, por_defecto: Any) -> Any:
        return self._leer_archivo(self._fichero(entidad), por_defecto)

    def _escribir_archivo(self, fichero: Path, datos: Any) -> None:
        fichero.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=fichero.parent, suffix='.tmp')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)
            for intento in range(5):
                try:
                    os.replace(tmp, fichero)
                    return
                except PermissionError:
                    if intento == 4:
                        raise
                    time.sleep(0.2)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

    def _escribir(self, entidad: str, datos: Any) -> None:
        self._escribir_archivo(self._fichero(entidad), datos)

    def archivar_medidas_anteriores(self) -> int:
        """Archiva medidas anteriores a hoy; es seguro repetirlo tras una interrupción.

        Debe ejecutarse sin escrituras simultáneas al repositorio.
        """
        medidas = self.cargar('medidas')
        hoy = date.today().isoformat()
        por_dia = {}
        recientes = []
        for medida in medidas:
            fecha = medida.get('fecha')
            # Ante una fecha inválida, conservar la medida en el archivo activo.
            if isinstance(fecha, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', fecha[:10]) and fecha[:10] < hoy:
                por_dia.setdefault(fecha[:10], []).append(medida)
            else:
                recientes.append(medida)
        if not por_dia:
            return 0
        carpeta = self._ruta / 'historico'
        total = 0
        for dia, registros in sorted(por_dia.items()):
            destino = carpeta / f'medidas_{dia}.json'
            anteriores = self._leer_archivo(destino, [])
            if not isinstance(anteriores, list):
                raise ValueError(f'{destino.name} debe contener una lista')
            ids = {str(m.get('id')) for m in anteriores}
            nuevos = [m for m in registros if str(m.get('id')) not in ids]
            if nuevos:
                self._escribir_archivo(destino, anteriores + nuevos)
            # Verificación antes de retirar nada del activo.
            verificados = self._leer_archivo(destino, [])
            presentes = {str(m.get('id')) for m in verificados}
            if any(str(m.get('id')) not in presentes for m in registros):
                raise IOError(f'No se han archivado todas las medidas del {dia}')
            total += len(registros)
        # Solo se modifica medidas.json cuando TODOS los días están archivados.
        self.guardar('medidas', recientes)
        return total

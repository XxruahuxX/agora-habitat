import re
from datetime import date, datetime
from app.model.repositorio_json import RepositorioJSON


class ReservaController:

    def __init__(self, repositorio: RepositorioJSON):
        self.repo = repositorio

    def listar(self):
        return self.repo.cargar("reservas")

    def reservas_usuario(self, usuario_id):

        return [r for r in self.repo.cargar("reservas")if r["usuario_id"] == usuario_id]

    def _existe_usuario(self, usuario_id):

        usuarios = self.repo.cargar("usuarios")

        return any(u["id"] == usuario_id for u in usuarios)

    def reservar_acceso(self, usuario_id, dia, personas, hora_prevista):

        if not self._existe_usuario(usuario_id):
            return "USUARIO_NO_EXISTE"

        try:
            fecha_reserva = date.fromisoformat(dia)
            datetime.strptime(hora_prevista, "%H:%M")

        except (ValueError, TypeError):
            return "DATOS_INVALIDOS"

        if fecha_reserva < date.today():
            return "FECHA_INVALIDA"

        if type(personas) != int or personas <= 0:
            return "PERSONAS_INVALIDAS"

        reservas = self.repo.cargar("reservas")

        for reserva in reservas:

            if (
                reserva["tipo"] == "ACCESO"
                and reserva["usuario_id"] == usuario_id
                and reserva["dia"] == dia
                and reserva["estado"] in ("CONFIRMADA", "PENDIENTE")
            ):
                return "RESERVA_DUPLICADA"

        configuracion = self.repo.cargar_objeto("configuracion")

        aforo_maximo = configuracion["aforo_maximo"]

        personas_reservadas = 0

        for reserva in reservas:

            if (
                reserva["tipo"] == "ACCESO"
                and reserva["dia"] == dia
                and reserva["estado"] in ("CONFIRMADA", "PENDIENTE")
            ):

                personas_reservadas += reserva["personas"]

        if personas_reservadas + personas > aforo_maximo:
            return "AFORO_COMPLETO"

        nueva_reserva = {
            "id": self.repo.siguiente_id("r"),
            "tipo": "ACCESO",
            "usuario_id": usuario_id,
            "dia": dia,
            "estado": "CONFIRMADA",
            "fecha_creacion": datetime.now().isoformat(
                timespec="seconds"
            ),
            "personas": personas,
            "hora_prevista": hora_prevista,
            "hora_real": None,
            "hora_salida": None
        }

        reservas.append(nueva_reserva)

        self.repo.guardar("reservas",reservas)

        return True


    def reservar_sombrilla(self, usuario_id, sombrilla_id, dia=None):

        if dia is None:
            dia = date.today().isoformat()

          # VALIDAR FECHA DE RESERVA
        try:
            fecha_reserva = date.fromisoformat(dia)

        except (ValueError, TypeError):
            return False

        if fecha_reserva < date.today():
            return False

        if not self._existe_usuario(usuario_id):
            raise ValueError(f"El usuario {usuario_id} no existe")

        sombrillas = self.repo.cargar("sombrillas")

        existe_sombrilla = any(s["id"] == sombrilla_id for s in sombrillas)

        if not existe_sombrilla:
            raise ValueError(f"La sombrilla {sombrilla_id} no existe")

        if dia == date.today().isoformat():

            for sombrilla in sombrillas:

                if sombrilla["id"] == sombrilla_id:

                    if sombrilla["estado"] == "CERRADA":
                        return False

        if not self.disponible(sombrilla_id, dia):
            return False

        reservas = self.repo.cargar("reservas")

        nueva_reserva = {
            "id": self.repo.siguiente_id("r"),
            "tipo": "SOMBRILLA",
            "usuario_id": usuario_id,
            "dia": dia,
            "estado": "CONFIRMADA",
            "fecha_creacion": datetime.now().isoformat(
                timespec="seconds"
            ),
            "sombrilla_id": sombrilla_id,
            "desde": "10:00",
            "hasta": "20:00"
        }

        reservas.append(nueva_reserva)

        self.repo.guardar("reservas",reservas)

        return True

        # RESERVAR APARCAMIENTO

    def plaza_disponible(self, plaza_id, dia=None):

        if dia is None:
            dia = date.today().isoformat()

        plazas = self.repo.cargar("plazas")

        plaza = None

        for p in plazas:

            if p["id"] == plaza_id:
                plaza = p

        if plaza is None:
            return False

        reservas = self.repo.cargar("reservas")

        for reserva in reservas:

            if (
                reserva["tipo"] == "APARCAMIENTO"
                and reserva.get("plaza_id") == plaza_id
                and reserva["dia"] == dia
                and reserva["estado"] in ("CONFIRMADA", "PENDIENTE")
            ):
                return False

        # Para hoy tambien cuenta el estado real de la plaza (OCUPADA...)

        if dia == date.today().isoformat():

            if plaza["estado"] != "LIBRE":
                return False

        return True

    def plazas_disponibles(self, dia=None):

        plazas = self.repo.cargar("plazas")

        return [
            p for p in plazas
            if self.plaza_disponible(p["id"], dia)
        ]

    def reservar_aparcamiento(self, usuario_id, plaza_id, matricula, dia=None, hora_llegada=None):

        if dia is None:
            dia = date.today().isoformat()

        if not self._existe_usuario(usuario_id):
            return "USUARIO_NO_EXISTE"

        try:
            fecha_reserva = date.fromisoformat(dia)

        except (ValueError, TypeError):
            return "DATOS_INVALIDOS"

        if fecha_reserva < date.today():
            return "FECHA_INVALIDA"

        matricula = (matricula or "").upper().replace(" ", "").replace("-", "")

        if not re.fullmatch(r"\d{4}[A-Z]{3}", matricula):
            return "MATRICULA_INVALIDA"

        plazas = self.repo.cargar("plazas")

        if not any(p["id"] == plaza_id for p in plazas):
            return "PLAZA_NO_EXISTE"

        reservas = self.repo.cargar("reservas")

        for reserva in reservas:

            if (
                reserva["tipo"] == "APARCAMIENTO"
                and reserva["usuario_id"] == usuario_id
                and reserva["dia"] == dia
                and reserva["estado"] in ("CONFIRMADA", "PENDIENTE")
            ):
                return "RESERVA_DUPLICADA"

        if not self.plaza_disponible(plaza_id, dia):
            return "PLAZA_NO_DISPONIBLE"

        nueva_reserva = {
            "id": self.repo.siguiente_id("r"),
            "tipo": "APARCAMIENTO",
            "usuario_id": usuario_id,
            "dia": dia,
            "estado": "CONFIRMADA",
            "fecha_creacion": datetime.now().isoformat(
                timespec="seconds"
            ),
            "plaza_id": plaza_id,
            "matricula": matricula,
            "hora_llegada": hora_llegada,
            "hora_entrada": None,
            "hora_salida": None
        }

        reservas.append(nueva_reserva)

        self.repo.guardar("reservas", reservas)

        # SINCRONIZAR ESTADO DE LA PLAZA

        if dia == date.today().isoformat():

            self.sincronizar_plazas_hoy({plaza_id})

        return True

        # CANCELAR RESERVA
    def aforo_hoy(self):
        """Suma las personas de las reservas de ACCESO activas de hoy."""
        hoy = date.today().isoformat()
        total = 0
        for reserva in self.repo.cargar("reservas") or []:
            if (
                reserva.get("tipo") == "ACCESO"
                and reserva.get("dia") == hoy
                and reserva.get("estado") in ("CONFIRMADA", "PENDIENTE")
            ):
                try:
                    total += max(int(reserva.get("personas") or 0), 0)
                except (TypeError, ValueError):
                    pass
        return total

    @staticmethod
    def asociadas(principal, reservas):
        """Reservas que se cancelan junto a `principal` (mismo criterio que cancelar_reserva)."""
        if not principal or principal.get("tipo") != "ACCESO":
            return []
        return [
            r for r in reservas
            if r.get("usuario_id") == principal.get("usuario_id")
            and r.get("dia") == principal.get("dia")
            and r.get("tipo") in ("SOMBRILLA", "APARCAMIENTO")
            and r.get("estado") in ("CONFIRMADA", "PENDIENTE")
        ]

    def cancelar_reserva(self, reserva_id, usuario_id=None):

        reservas = self.repo.cargar("reservas") or []

        reserva_encontrada = next(
            (r for r in reservas if r.get("id") == reserva_id),
            None
        )

        if reserva_encontrada is None:
            return False

        # COMPROBAR PROPIETARIO

        if usuario_id is not None:

            if reserva_encontrada.get("usuario_id") != usuario_id:
                return False

        # COMPROBAR ESTADO

        if reserva_encontrada.get("estado") not in (
            "CONFIRMADA", "PENDIENTE"
        ):
            return False

        hoy = date.today().isoformat()

        plazas_afectadas = set()

        # SI CANCELA ACCESO, CANCELAR RESERVAS ASOCIADAS

        if reserva_encontrada["tipo"] == "ACCESO":

            for reserva in reservas:

                if (
                    reserva.get("usuario_id") == reserva_encontrada["usuario_id"]
                    and reserva.get("dia") == reserva_encontrada["dia"]
                    and reserva.get("tipo") in ("SOMBRILLA", "APARCAMIENTO")
                    and reserva.get("estado") in ("CONFIRMADA", "PENDIENTE")
                ):

                    reserva["estado"] = "CANCELADA"

                    # SOLO SINCRONIZAR PLAZAS DE HOY

                    if (
                        reserva["tipo"] == "APARCAMIENTO"
                        and reserva["dia"] == hoy
                    ):
                        plazas_afectadas.add(reserva["plaza_id"])

        # CANCELAR RESERVA PRINCIPAL

        reserva_encontrada["estado"] = "CANCELADA"

        if (
            reserva_encontrada["tipo"] == "APARCAMIENTO"
            and reserva_encontrada["dia"] == hoy
        ):
            plazas_afectadas.add(
                reserva_encontrada["plaza_id"]
            )

        # GUARDAR RESERVAS PRIMERO

        self.repo.guardar("reservas", reservas)

        # SINCRONIZAR ÚNICAMENTE PLAZAS AFECTADAS DE HOY

        if plazas_afectadas:
            self.sincronizar_plazas_hoy(plazas_afectadas)

        return True
    
       # FINALIZAR RESERVAS

    def finalizar_reservas(self):

        reservas = self.repo.cargar("reservas") or []

        ahora = datetime.now()
        hoy = date.today().isoformat()

        cambios = False
        plazas_afectadas = set()

        for reserva in reservas:

            if reserva.get("estado") != "CONFIRMADA":
                continue

            dia = reserva.get("dia")
            tipo = reserva.get("tipo")

            # SOMBRILLAS

            if tipo == "SOMBRILLA":

                fecha_fin = datetime.strptime(
                    dia + " " + reserva["hasta"],
                    "%Y-%m-%d %H:%M"
                )

                if ahora >= fecha_fin:

                    reserva["estado"] = "FINALIZADA"
                    cambios = True

            # ACCESO A LA PLAYA

            elif tipo == "ACCESO":

                fecha_fin = datetime.strptime(
                    dia + " 23:59",
                    "%Y-%m-%d %H:%M"
                )

                if ahora >= fecha_fin:

                    reserva["estado"] = "FINALIZADA"
                    cambios = True

            # APARCAMIENTO

            elif tipo == "APARCAMIENTO":

                if reserva.get("hora_salida") is not None:

                    reserva["estado"] = "FINALIZADA"
                    cambios = True

                    if dia == hoy:
                        plazas_afectadas.add(
                            reserva["plaza_id"]
                        )

        # GUARDAR CAMBIOS

        if cambios:

            self.repo.guardar("reservas", reservas)

            # ACTUALIZAR PLAZAS FINALIZADAS HOY

            if plazas_afectadas:
                self.sincronizar_plazas_hoy(plazas_afectadas)

    def disponible(self, sombrilla_id, dia=None):

        if dia is None:
            dia = date.today().isoformat()

        sombrillas = self.repo.cargar("sombrillas")

        existe_sombrilla = False

        for sombrilla in sombrillas:

            if sombrilla["id"] == sombrilla_id:
                existe_sombrilla = True

        if not existe_sombrilla:
            return False

        reservas = self.repo.cargar("reservas")

        for reserva in reservas:

            if (
                reserva["tipo"] == "SOMBRILLA"
                and reserva.get("sombrilla_id") == sombrilla_id
                and reserva["dia"] == dia
                and reserva["estado"] in ("CONFIRMADA", "PENDIENTE")
            ):
                return False

        return True

    def _liberar_plaza(self, plaza_id):

        plazas = self.repo.cargar("plazas")

        encontrada = False

        for plaza in plazas:

            if plaza["id"] == plaza_id:

                plaza["estado"] = "LIBRE"
                encontrada = True

        if not encontrada:
            raise ValueError(f"La plaza {plaza_id} no existe")

        self.repo.guardar("plazas",plazas)


    # ESTADOS DE LAS INSTALACIONES PARA EL MAPA

    def estados_mapa(self, dia=None):

        if dia is None:
            dia = date.today().isoformat()

        fecha = date.fromisoformat(dia)
        es_hoy = fecha == date.today()

        reservas = self.repo.cargar("reservas") or []
        sombrillas = self.repo.cargar("sombrillas") or []
        plazas = self.repo.cargar("plazas") or []

        # RESERVAS ACTIVAS PARA LA FECHA

        reservas_activas = [
            r for r in reservas
            if r.get("dia") == dia
            and r.get("estado") in ("CONFIRMADA", "PENDIENTE")
        ]

        sombrillas_reservadas = {
            r.get("sombrilla_id")
            for r in reservas_activas
            if r.get("tipo") == "SOMBRILLA"
        }

        plazas_reservadas = {
            r.get("plaza_id")
            for r in reservas_activas
            if r.get("tipo") == "APARCAMIENTO"
        }

        # ESTADOS DE SOMBRILLAS

        estado_sombrillas = []

        for sombrilla in sombrillas:

            datos = sombrilla.copy()
            identificador = datos["id"]

            if es_hoy and datos.get("estado") == "CERRADA":
                estado = "CERRADA"

            elif identificador in sombrillas_reservadas:
                estado = "RESERVADA"

            else:
                estado = "LIBRE"

            datos["estado_visual"] = estado
            estado_sombrillas.append(datos)

        # ESTADOS DE APARCAMIENTO

        estado_plazas = []

        for plaza in plazas:

            datos = plaza.copy()
            identificador = datos["id"]

            estado_fisico = str(
                datos.get("estado", "LIBRE")
            ).upper()

            if es_hoy and estado_fisico == "OCUPADA":
                estado = "OCUPADA"

            elif identificador in plazas_reservadas:
                estado = "RESERVADA"

            elif es_hoy and estado_fisico != "LIBRE":
                estado = estado_fisico

            else:
                estado = "LIBRE"

            datos["estado_visual"] = estado
            estado_plazas.append(datos)

        return {
            "fecha": dia,
            "sombrillas": estado_sombrillas,
            "plazas": estado_plazas
        }

    # SINCRONIZAR ESTADO DE PLAZAS DEL DÍA ACTUAL

    def sincronizar_plazas_hoy(self, plaza_ids=None):

        hoy = date.today().isoformat()

        plazas = self.repo.cargar("plazas") or []
        reservas = self.repo.cargar("reservas") or []

        # IDENTIFICAR PLAZAS RESERVADAS HOY

        plazas_reservadas = {
            r.get("plaza_id")
            for r in reservas
            if r.get("tipo") == "APARCAMIENTO"
            and r.get("dia") == hoy
            and r.get("estado") in ("CONFIRMADA", "PENDIENTE")
        }

        cambios = False

        for plaza in plazas:

            identificador = plaza["id"]

            if plaza_ids is not None and identificador not in plaza_ids:
                continue

            estado_actual = str(
                plaza.get("estado", "LIBRE")
            ).upper()

            # NO MODIFICAR PLAZAS FÍSICAMENTE OCUPADAS

            if estado_actual == "OCUPADA":
                continue

            # EXISTE RESERVA ACTIVA PARA HOY

            if identificador in plazas_reservadas:

                if estado_actual != "RESERVADA":
                    plaza["estado"] = "RESERVADA"
                    cambios = True

            # YA NO EXISTE RESERVA ACTIVA PARA HOY

            elif estado_actual == "RESERVADA":

                plaza["estado"] = "LIBRE"
                cambios = True

        if cambios:
            self.repo.guardar("plazas", plazas)

        return cambios
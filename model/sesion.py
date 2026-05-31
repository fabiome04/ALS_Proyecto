from model.entity import Entity


class SesionSeguimiento(Entity):
    def __init__(self, user_id: str, alumno_id: str, materia_id: str,
                 fecha: str, contenido_trabajado: str,
                 comprension_lectora: int = 3, comprension_oral: int = 3,
                 expresion_escrita: int = 3, expresion_oral: int = 3,
                 progreso_general: int = 3, observaciones: str = "",
                 proxima_tarea: str = ""):
        self._user_id = user_id
        self._alumno_id = alumno_id
        self._materia_id = materia_id
        self._fecha = fecha
        self._contenido_trabajado = contenido_trabajado
        self._comprension_lectora = comprension_lectora
        self._comprension_oral = comprension_oral
        self._expresion_escrita = expresion_escrita
        self._expresion_oral = expresion_oral
        self._progreso_general = progreso_general
        self._observaciones = observaciones
        self._proxima_tarea = proxima_tarea

    @property
    def user_id(self):
        return self._user_id

    @property
    def alumno_id(self):
        return self._alumno_id

    @property
    def materia_id(self):
        return self._materia_id

    @property
    def fecha(self):
        return self._fecha

    @property
    def contenido_trabajado(self):
        return self._contenido_trabajado

    @property
    def comprension_lectora(self):
        return self._comprension_lectora

    @property
    def comprension_oral(self):
        return self._comprension_oral

    @property
    def expresion_escrita(self):
        return self._expresion_escrita

    @property
    def expresion_oral(self):
        return self._expresion_oral

    @property
    def progreso_general(self):
        return self._progreso_general

    @property
    def observaciones(self):
        return self._observaciones

    @property
    def proxima_tarea(self):
        return self._proxima_tarea

    def __str__(self):
        return f"Sesión {self._fecha}"

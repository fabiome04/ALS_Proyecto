from model.entity import Entity


class Materia(Entity):
    def __init__(self, user_id: str, nombre: str, nivel: str, descripcion: str = ""):
        self._user_id = user_id
        self._nombre = nombre
        self._nivel = nivel
        self._descripcion = descripcion

    @property
    def user_id(self):
        return self._user_id

    @property
    def nombre(self):
        return self._nombre

    @property
    def nivel(self):
        return self._nivel

    @property
    def descripcion(self):
        return self._descripcion

    def __str__(self):
        return f"{self._nombre} ({self._nivel})"

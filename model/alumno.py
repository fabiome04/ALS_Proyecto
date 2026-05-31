from model.entity import Entity


class Alumno(Entity):
    def __init__(self, user_id: str, nombre: str, apellidos: str, edad: int,
                 curso: str, neae: bool = False, descripcion_neae: str = "",
                 observaciones: str = ""):
        self._user_id = user_id
        self._nombre = nombre
        self._apellidos = apellidos
        self._edad = edad
        self._curso = curso
        self._neae = neae
        self._descripcion_neae = descripcion_neae
        self._observaciones = observaciones
        self._sesion_ids = []

    @property
    def user_id(self):
        return self._user_id

    @property
    def nombre(self):
        return self._nombre

    @property
    def apellidos(self):
        return self._apellidos

    @property
    def edad(self):
        return self._edad

    @property
    def curso(self):
        return self._curso

    @property
    def neae(self):
        return self._neae

    @property
    def descripcion_neae(self):
        return self._descripcion_neae

    @property
    def observaciones(self):
        return self._observaciones

    @property
    def complete_name(self):
        return f"{self._apellidos}, {self._nombre}"

    def add_sesion_id(self, id_sesion: str):
        self._sesion_ids.append(id_sesion)

    def delete_sesion_id(self, id_sesion: str):
        if id_sesion in self._sesion_ids:
            self._sesion_ids.remove(id_sesion)

    def all_sesion_ids(self):
        return list(self._sesion_ids)

    def replace_sesion_ids(self, ids: list):
        self._sesion_ids = list(ids)

    @property
    def num_sesiones(self):
        return len(self._sesion_ids)

    def __str__(self):
        return f"{self._apellidos}, {self._nombre}"

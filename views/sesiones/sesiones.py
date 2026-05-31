import flask
import flask_login

from extensions import srp, crea_basic_sust, retrieve_object_from_request_args
from model.sesion import SesionSeguimiento
from model.alumno import Alumno
from model.materia import Materia
from model.user import User
from model.entity import Entity


def crea_sesiones_blprnt():
    blprnt = flask.blueprints.Blueprint(
        "sesiones",
        __name__,
        url_prefix="/sesiones",
        template_folder="templates",
        static_folder="static"
    )
    return blprnt


sesiones_blprnt = crea_sesiones_blprnt()


def url_base():
    return flask.url_for("sesiones.list_all")


def _parse_progreso(form):
    cl = int(form.get("edCL", "3"))
    co = int(form.get("edCO", "3"))
    ee = int(form.get("edEE", "3"))
    eo = int(form.get("edEO", "3"))
    pg = int(form.get("edPG", "3"))
    if not all(1 <= v <= 5 for v in [cl, co, ee, eo, pg]):
        raise ValueError("Valores de progreso fuera de rango")
    return cl, co, ee, eo, pg


@sesiones_blprnt.route("/list_all")
@flask_login.login_required
def list_all():
    usr = User.current_user()
    sesiones = sorted(
        srp.filter(SesionSeguimiento, lambda s: s.user_id == usr.safe_id),
        key=lambda s: s.fecha,
        reverse=True
    )
    sesiones_enriched = []
    for s in sesiones:
        alumno = Entity.load_from_safe_oid(srp, s.alumno_id)
        materia = Entity.load_from_safe_oid(srp, s.materia_id)
        sesiones_enriched.append((s, alumno, materia))

    sust = crea_basic_sust()
    sust["sesiones_enriched"] = sesiones_enriched
    return flask.render_template("sesiones.html", **sust)


@sesiones_blprnt.route("/add", methods=["GET", "POST"])
@flask_login.login_required
def add():
    usr = User.current_user()
    alumnos = list(srp.filter(Alumno, lambda a: a.user_id == usr.safe_id))
    materias = list(srp.filter(Materia, lambda m: m.user_id == usr.safe_id))

    if flask.request.method == "GET":
        if not alumnos:
            flask.flash("Debes crear al menos un alumno antes de añadir sesiones.")
            return flask.redirect(flask.url_for("alumnos.list_all"))
        if not materias:
            flask.flash("Debes crear al menos una materia antes de añadir sesiones.")
            return flask.redirect(flask.url_for("materias.list_all"))

        alumno_id = flask.request.args.get("alumno_id", "")
        sust = crea_basic_sust()
        sust.update({
            "alumnos": sorted(alumnos, key=lambda a: a.complete_name),
            "materias": sorted(materias, key=lambda m: m.nombre),
            "alumno_id_preselect": alumno_id,
        })
        return flask.render_template("add_sesion.html", **sust)

    alumno_id = flask.request.form.get("selAlumno", "").strip()
    materia_id = flask.request.form.get("selMateria", "").strip()
    fecha = flask.request.form.get("edFecha", "").strip()
    contenido = flask.request.form.get("edContenido", "").strip()
    observaciones = flask.request.form.get("edObservaciones", "").strip()
    proxima_tarea = flask.request.form.get("edProximaTarea", "").strip()

    if not alumno_id or not materia_id or not fecha:
        flask.flash("Alumno, materia y fecha son obligatorios.")
        return flask.redirect(url_base())

    try:
        cl, co, ee, eo, pg = _parse_progreso(flask.request.form)
    except (ValueError, TypeError):
        flask.flash("Los valores de progreso deben ser enteros entre 1 y 5.")
        return flask.redirect(url_base())

    alumno = Entity.load_from_safe_oid(srp, alumno_id)
    if not alumno or alumno.user_id != usr.safe_id:
        flask.flash("Alumno no válido.")
        return flask.redirect(url_base())

    materia = Entity.load_from_safe_oid(srp, materia_id)
    if not materia or materia.user_id != usr.safe_id:
        flask.flash("Materia no válida.")
        return flask.redirect(url_base())

    sesion = SesionSeguimiento(
        usr.safe_id, alumno_id, materia_id, fecha, contenido,
        cl, co, ee, eo, pg, observaciones, proxima_tarea
    )
    sesion.save(srp)
    alumno.add_sesion_id(sesion.safe_id)
    alumno.save(srp)

    return flask.redirect(flask.url_for("alumnos.see", id=alumno_id))


@sesiones_blprnt.route("/edit", methods=["GET", "POST"])
@flask_login.login_required
def edit():
    sesion, error_msg = retrieve_object_from_request_args()
    if not sesion:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if sesion.user_id != usr.safe_id:
        flask.flash("No tienes permiso para editar esta sesión.")
        return flask.redirect(url_base())

    if flask.request.method == "GET":
        alumnos = sorted(
            srp.filter(Alumno, lambda a: a.user_id == usr.safe_id),
            key=lambda a: a.complete_name
        )
        materias = sorted(
            srp.filter(Materia, lambda m: m.user_id == usr.safe_id),
            key=lambda m: m.nombre
        )
        sust = crea_basic_sust()
        sust.update({
            "sesion": sesion,
            "alumnos": alumnos,
            "materias": materias,
        })
        return flask.render_template("edit_sesion.html", **sust)

    alumno_id = flask.request.form.get("selAlumno", "").strip()
    materia_id = flask.request.form.get("selMateria", "").strip()
    fecha = flask.request.form.get("edFecha", "").strip()
    contenido = flask.request.form.get("edContenido", "").strip()
    observaciones = flask.request.form.get("edObservaciones", "").strip()
    proxima_tarea = flask.request.form.get("edProximaTarea", "").strip()

    if not alumno_id or not materia_id or not fecha:
        flask.flash("Alumno, materia y fecha son obligatorios.")
        return flask.redirect(url_base())

    try:
        cl, co, ee, eo, pg = _parse_progreso(flask.request.form)
    except (ValueError, TypeError):
        flask.flash("Los valores de progreso deben ser enteros entre 1 y 5.")
        return flask.redirect(url_base())

    old_alumno_id = sesion.alumno_id
    if old_alumno_id != alumno_id:
        old_alumno = Entity.load_from_safe_oid(srp, old_alumno_id)
        if old_alumno:
            old_alumno.delete_sesion_id(sesion.safe_id)
            old_alumno.save(srp)
        new_alumno = Entity.load_from_safe_oid(srp, alumno_id)
        if new_alumno and new_alumno.user_id == usr.safe_id:
            new_alumno.add_sesion_id(sesion.safe_id)
            new_alumno.save(srp)

    nueva = SesionSeguimiento(
        sesion.user_id, alumno_id, materia_id, fecha, contenido,
        cl, co, ee, eo, pg, observaciones, proxima_tarea
    )
    nueva.safe_id = sesion.safe_id
    nueva.__oid__ = sesion.__oid__
    nueva.save(srp)

    return flask.redirect(flask.url_for("alumnos.see", id=alumno_id))


@sesiones_blprnt.route("/delete", methods=["GET", "POST"])
@flask_login.login_required
def delete():
    sesion, error_msg = retrieve_object_from_request_args()
    if not sesion:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if sesion.user_id != usr.safe_id:
        flask.flash("No tienes permiso para borrar esta sesión.")
        return flask.redirect(url_base())

    alumno_id = sesion.alumno_id

    if flask.request.method == "GET":
        sust = crea_basic_sust()
        sust.update({
            "msg": f"¿Borrar la sesión del {sesion.fecha}?",
            "explain": "Esta acción no puede deshacerse.",
            "action": "Borrar",
            "cancel": "Cancelar",
            "action_url": flask.url_for("sesiones.delete", id=sesion.safe_id),
            "cancel_url": flask.url_for("alumnos.see", id=alumno_id),
        })
        return flask.render_template("you_sure.html", **sust)

    alumno = Entity.load_from_safe_oid(srp, alumno_id)
    if alumno:
        alumno.delete_sesion_id(sesion.safe_id)
        alumno.save(srp)

    srp.delete(sesion.__oid__)
    flask.flash("Sesión eliminada.")

    if alumno:
        return flask.redirect(flask.url_for("alumnos.see", id=alumno_id))
    return flask.redirect(url_base())


@sesiones_blprnt.route("/see")
@flask_login.login_required
def see():
    sesion, error_msg = retrieve_object_from_request_args()
    if not sesion:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if sesion.user_id != usr.safe_id:
        flask.flash("No tienes permiso para ver esta sesión.")
        return flask.redirect(url_base())

    alumno = Entity.load_from_safe_oid(srp, sesion.alumno_id)
    materia = Entity.load_from_safe_oid(srp, sesion.materia_id)

    sust = crea_basic_sust()
    sust.update({
        "sesion": sesion,
        "alumno": alumno,
        "materia": materia,
    })
    return flask.render_template("see_sesion.html", **sust)

import flask
import flask_login

from extensions import srp, crea_basic_sust, retrieve_object_from_request_args
from model.alumno import Alumno
from model.sesion import SesionSeguimiento
from model.materia import Materia
from model.user import User
from model.entity import Entity


def crea_alumnos_blprnt():
    blprnt = flask.blueprints.Blueprint(
        "alumnos",
        __name__,
        url_prefix="/alumnos",
        template_folder="templates",
        static_folder="static"
    )
    return blprnt


alumnos_blprnt = crea_alumnos_blprnt()


def url_base():
    return flask.url_for("alumnos.list_all")


@alumnos_blprnt.route("/list_all")
@flask_login.login_required
def list_all():
    usr = User.current_user()
    sust = crea_basic_sust()
    sust["alumnos"] = sorted(
        srp.filter(Alumno, lambda a: a.user_id == usr.safe_id),
        key=lambda a: a.complete_name
    )
    return flask.render_template("alumnos.html", **sust)


@alumnos_blprnt.route("/add", methods=["GET", "POST"])
@flask_login.login_required
def add():
    if flask.request.method == "GET":
        return flask.render_template("add_alumno.html", **crea_basic_sust())

    nombre = flask.request.form.get("edNombre", "").strip()
    apellidos = flask.request.form.get("edApellidos", "").strip()
    edad_str = flask.request.form.get("edEdad", "").strip()
    curso = flask.request.form.get("edCurso", "").strip()
    neae = flask.request.form.get("chkNeae") == "on"
    descripcion_neae = flask.request.form.get("edDescripcionNeae", "").strip()
    observaciones = flask.request.form.get("edObservaciones", "").strip()

    if not nombre or not apellidos or not curso:
        flask.flash("Nombre, apellidos y curso son obligatorios.")
        return flask.redirect(url_base())

    try:
        edad = int(edad_str)
        if edad < 1 or edad > 120:
            raise ValueError
    except (ValueError, TypeError):
        flask.flash("La edad debe ser un número entero entre 1 y 120.")
        return flask.redirect(url_base())

    usr = User.current_user()
    alumno = Alumno(usr.safe_id, nombre, apellidos, edad, curso,
                    neae, descripcion_neae, observaciones)
    alumno.save(srp)
    return flask.redirect(url_base())


@alumnos_blprnt.route("/edit", methods=["GET", "POST"])
@flask_login.login_required
def edit():
    alumno, error_msg = retrieve_object_from_request_args()
    if not alumno:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if alumno.user_id != usr.safe_id:
        flask.flash("No tienes permiso para editar este alumno.")
        return flask.redirect(url_base())

    if flask.request.method == "GET":
        sust = crea_basic_sust()
        sust["alumno"] = alumno
        return flask.render_template("edit_alumno.html", **sust)

    nombre = flask.request.form.get("edNombre", "").strip()
    apellidos = flask.request.form.get("edApellidos", "").strip()
    edad_str = flask.request.form.get("edEdad", "").strip()
    curso = flask.request.form.get("edCurso", "").strip()
    neae = flask.request.form.get("chkNeae") == "on"
    descripcion_neae = flask.request.form.get("edDescripcionNeae", "").strip()
    observaciones = flask.request.form.get("edObservaciones", "").strip()

    if not nombre or not apellidos or not curso:
        flask.flash("Nombre, apellidos y curso son obligatorios.")
        return flask.redirect(url_base())

    try:
        edad = int(edad_str)
        if edad < 1 or edad > 120:
            raise ValueError
    except (ValueError, TypeError):
        flask.flash("La edad debe ser un número entero entre 1 y 120.")
        return flask.redirect(url_base())

    nuevo = Alumno(alumno.user_id, nombre, apellidos, edad, curso,
                   neae, descripcion_neae, observaciones)
    nuevo.safe_id = alumno.safe_id
    nuevo.__oid__ = alumno.__oid__
    nuevo.replace_sesion_ids(alumno.all_sesion_ids())
    nuevo.save(srp)
    return flask.redirect(url_base())


@alumnos_blprnt.route("/delete", methods=["GET", "POST"])
@flask_login.login_required
def delete():
    alumno, error_msg = retrieve_object_from_request_args()
    if not alumno:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if alumno.user_id != usr.safe_id:
        flask.flash("No tienes permiso para borrar este alumno.")
        return flask.redirect(url_base())

    if flask.request.method == "GET":
        if alumno.num_sesiones > 0:
            explain = f"Se borrarán también sus {alumno.num_sesiones} sesiones asociadas."
        else:
            explain = "No tiene sesiones asociadas."
        sust = crea_basic_sust()
        sust.update({
            "msg": f"¿Borrar a {alumno.complete_name}?",
            "explain": explain,
            "action": "Borrar",
            "cancel": "Cancelar",
            "action_url": flask.url_for("alumnos.delete", id=alumno.safe_id),
            "cancel_url": url_base(),
        })
        return flask.render_template("you_sure.html", **sust)

    for sid in alumno.all_sesion_ids():
        sesion = Entity.load_from_safe_oid(srp, sid)
        if sesion:
            try:
                srp.delete(sesion.__oid__)
            except Exception:
                pass

    srp.delete(alumno.__oid__)
    flask.flash(f"Alumno '{alumno.complete_name}' eliminado.")
    return flask.redirect(url_base())


@alumnos_blprnt.route("/see")
@flask_login.login_required
def see():
    alumno, error_msg = retrieve_object_from_request_args()
    if not alumno:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if alumno.user_id != usr.safe_id:
        flask.flash("No tienes permiso para ver este alumno.")
        return flask.redirect(url_base())

    sesiones_con_materia = []
    for sid in alumno.all_sesion_ids():
        sesion = Entity.load_from_safe_oid(srp, sid)
        if sesion:
            materia = Entity.load_from_safe_oid(srp, sesion.materia_id)
            sesiones_con_materia.append((sesion, materia))

    sesiones_con_materia.sort(key=lambda x: x[0].fecha, reverse=True)

    sust = crea_basic_sust()
    sust.update({
        "alumno": alumno,
        "sesiones_con_materia": sesiones_con_materia,
    })
    return flask.render_template("see_alumno.html", **sust)

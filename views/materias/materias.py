import flask
import flask_login

from extensions import srp, crea_basic_sust, retrieve_object_from_request_args
from model.materia import Materia
from model.sesion import SesionSeguimiento
from model.user import User
from model.entity import Entity


def crea_materias_blprnt():
    blprnt = flask.blueprints.Blueprint(
        "materias",
        __name__,
        url_prefix="/materias",
        template_folder="templates",
        static_folder="static"
    )
    return blprnt


materias_blprnt = crea_materias_blprnt()


def url_base():
    return flask.url_for("materias.list_all")


@materias_blprnt.route("/list_all")
@flask_login.login_required
def list_all():
    usr = User.current_user()
    sust = crea_basic_sust()
    sust["materias"] = sorted(
        srp.filter(Materia, lambda m: m.user_id == usr.safe_id),
        key=lambda m: m.nombre
    )
    return flask.render_template("materias.html", **sust)


@materias_blprnt.route("/add", methods=["GET", "POST"])
@flask_login.login_required
def add():
    if flask.request.method == "GET":
        return flask.render_template("add_materia.html", **crea_basic_sust())

    nombre = flask.request.form.get("edNombre", "").strip()
    nivel = flask.request.form.get("edNivel", "").strip()
    descripcion = flask.request.form.get("edDescripcion", "").strip()

    if not nombre or not nivel:
        flask.flash("Nombre y nivel son obligatorios.")
        return flask.redirect(url_base())

    usr = User.current_user()
    materia = Materia(usr.safe_id, nombre, nivel, descripcion)
    materia.save(srp)
    return flask.redirect(url_base())


@materias_blprnt.route("/edit", methods=["GET", "POST"])
@flask_login.login_required
def edit():
    materia, error_msg = retrieve_object_from_request_args()
    if not materia:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if materia.user_id != usr.safe_id:
        flask.flash("No tienes permiso para editar esta materia.")
        return flask.redirect(url_base())

    if flask.request.method == "GET":
        sust = crea_basic_sust()
        sust["materia"] = materia
        return flask.render_template("edit_materia.html", **sust)

    nombre = flask.request.form.get("edNombre", "").strip()
    nivel = flask.request.form.get("edNivel", "").strip()
    descripcion = flask.request.form.get("edDescripcion", "").strip()

    if not nombre or not nivel:
        flask.flash("Nombre y nivel son obligatorios.")
        return flask.redirect(url_base())

    nueva = Materia(materia.user_id, nombre, nivel, descripcion)
    nueva.safe_id = materia.safe_id
    nueva.__oid__ = materia.__oid__
    nueva.save(srp)
    return flask.redirect(url_base())


@materias_blprnt.route("/delete", methods=["GET", "POST"])
@flask_login.login_required
def delete():
    materia, error_msg = retrieve_object_from_request_args()
    if not materia:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if materia.user_id != usr.safe_id:
        flask.flash("No tienes permiso para borrar esta materia.")
        return flask.redirect(url_base())

    sesiones = list(srp.filter(SesionSeguimiento,
                               lambda s: s.materia_id == materia.safe_id))
    if sesiones:
        flask.flash(
            f"No se puede borrar '{materia.nombre}': "
            f"tiene {len(sesiones)} sesión(es) asociada(s). "
            f"Elimina primero las sesiones."
        )
        return flask.redirect(url_base())

    if flask.request.method == "GET":
        sust = crea_basic_sust()
        sust.update({
            "msg": f"¿Borrar la materia '{materia.nombre}'?",
            "explain": "Esta acción no puede deshacerse.",
            "action": "Borrar",
            "cancel": "Cancelar",
            "action_url": flask.url_for("materias.delete", id=materia.safe_id),
            "cancel_url": url_base(),
        })
        return flask.render_template("you_sure.html", **sust)

    srp.delete(materia.__oid__)
    flask.flash(f"Materia '{materia.nombre}' eliminada.")
    return flask.redirect(url_base())


@materias_blprnt.route("/see")
@flask_login.login_required
def see():
    materia, error_msg = retrieve_object_from_request_args()
    if not materia:
        flask.flash(error_msg)
        return flask.redirect(url_base())

    usr = User.current_user()
    if materia.user_id != usr.safe_id:
        flask.flash("No tienes permiso para ver esta materia.")
        return flask.redirect(url_base())

    sesiones = sorted(
        srp.filter(SesionSeguimiento,
                   lambda s: s.materia_id == materia.safe_id
                             and s.user_id == usr.safe_id),
        key=lambda s: s.fecha,
        reverse=True
    )

    sesiones_con_alumno = []
    for s in sesiones:
        alumno = Entity.load_from_safe_oid(srp, s.alumno_id)
        sesiones_con_alumno.append((s, alumno))

    sust = crea_basic_sust()
    sust.update({
        "materia": materia,
        "sesiones_con_alumno": sesiones_con_alumno,
    })
    return flask.render_template("see_materia.html", **sust)

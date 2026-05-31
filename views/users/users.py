import flask
import flask_login

from model.user import User
from extensions import login_manager, crea_basic_sust, srp


def crea_users_blprnt():
    blprnt = flask.blueprints.Blueprint(
        "users",
        __name__,
        url_prefix="/users",
        template_folder="templates"
    )
    return blprnt, login_manager


users_blprnt, lm = crea_users_blprnt()


@lm.user_loader
def user_loader(email):
    return User.find(srp, email)


@lm.unauthorized_handler
def unauthorized_handler():
    flask.flash("Debes iniciar sesión para acceder.")
    return flask.redirect(flask.url_for("index"))


@users_blprnt.route("/login", methods=["POST"])
def login():
    email = flask.request.form.get("edEmail", "").strip()
    password = flask.request.form.get("edPassword", "")

    if not email or not password:
        flask.flash("Es necesario un email y contraseña.")
        return flask.redirect(flask.url_for("index"))

    usr = User.find(srp, email)

    if not usr:
        flask.flash("No existe un usuario con ese email.")
        return flask.redirect(flask.url_for("index"))

    if not usr.chk_password(password):
        flask.flash("Contraseña incorrecta.")
        return flask.redirect(flask.url_for("index"))

    flask_login.login_user(usr)
    return flask.redirect(flask.url_for("alumnos.list_all"))


@users_blprnt.route("/add", methods=["GET", "POST"])
def add():
    if flask.request.method == "GET":
        return flask.render_template("add_user.html", **crea_basic_sust())

    email = flask.request.form.get("edEmail", "").strip()
    password = flask.request.form.get("edPassword", "")

    if not email or not password:
        flask.flash("Email y contraseña son obligatorios.")
        return flask.redirect(flask.url_for("users.add"))

    if User.find(srp, email):
        flask.flash("Ya existe un usuario con ese email.")
        return flask.redirect(flask.url_for("index"))

    usr = User(email, password)
    usr.save(srp)
    flask.flash("Usuario registrado. Ya puedes iniciar sesión.")
    return flask.redirect(flask.url_for("index"))


@users_blprnt.route("/logout")
@flask_login.login_required
def logout():
    flask_login.logout_user()
    return flask.redirect(flask.url_for("index"))

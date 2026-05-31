import flask
import flask_login
import sirope

from model.user import User
from model.appinfo import AppInfo
from model.entity import Entity


login_manager = flask_login.LoginManager()
srp = sirope.Sirope()


def crea_basic_sust() -> dict:
    return {
        "AppInfo": AppInfo,
        "usr": User.current_user()
    }


def retrieve_object_from_request_args(arg_name="id"):
    object_id = flask.request.args.get(arg_name)
    if not object_id:
        return None, "Se necesita un id para recuperar el objeto."
    toret = Entity.load_from_safe_oid(srp, object_id)
    if not toret:
        return None, "El id proporcionado no corresponde a ningún objeto."
    return toret, "Ok"

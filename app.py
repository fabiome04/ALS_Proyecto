import flask
import json

from extensions import login_manager, crea_basic_sust
import views.users.users as users_module
import views.alumnos.alumnos as alumnos_module
import views.materias.materias as materias_module
import views.sesiones.sesiones as sesiones_module


def crea_app():
    app = flask.Flask(__name__)
    app.config.from_file("app.cfg.json", load=json.load)
    login_manager.init_app(app)
    app.register_blueprint(users_module.users_blprnt)
    app.register_blueprint(alumnos_module.alumnos_blprnt)
    app.register_blueprint(materias_module.materias_blprnt)
    app.register_blueprint(sesiones_module.sesiones_blprnt)

    @app.errorhandler(404)
    def error_404(e):
        return flask.render_template("error_404.html", **crea_basic_sust()), 404

    @app.errorhandler(500)
    def error_500(e):
        return flask.render_template("error_500.html", **crea_basic_sust()), 500

    return app


app = crea_app()


@app.route("/")
def index():
    return flask.render_template("index.html", **crea_basic_sust())


if __name__ == "__main__":
    app.run(debug=True)

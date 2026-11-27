import os
from flask import Flask
from .models import db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    os.makedirs(app.instance_path, exist_ok=True)
    db_path = os.path.join(app.instance_path, "flaskr.sqlite")

    app.config.from_mapping(
        SECRET_KEY="dev-fatec-dsm-3sem",
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_path}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=os.path.join(app.root_path, "static", "uploads"),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,  # 5 MB limite simples por requisição
    )

    if test_config is not None:
        app.config.update(test_config)

    # Garante que as pastas de upload existam
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "avatars"), exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "posts"), exist_ok=True)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    from . import auth, blog, calculos

    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    app.register_blueprint(calculos.bp)

    app.add_url_rule("/", endpoint="index")

    return app
import functools
import os
import time
from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from .models import User, db

bp = Blueprint("auth", __name__, url_prefix="/auth")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def arquivo_permitido(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def salvar_avatar(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    if not arquivo_permitido(file_storage.filename):
        return None

    nome_seguro = secure_filename(file_storage.filename)
    # Evita colisão de nomes de forma simples
    nome_final = f"{int(time.time())}_{nome_seguro}"
    destino = os.path.join(current_app.config["UPLOAD_FOLDER"], "avatars", nome_final)
    file_storage.save(destino)
    return nome_final


@bp.route("/register", methods=("GET", "POST"))
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        avatar_file = request.files.get("avatar")

        error = None
        if not username:
            error = "Username é obrigatório."
        elif not password:
            error = "Senha é obrigatória."
        elif User.query.filter_by(username=username).first() is not None:
            error = f"Usuário '{username}' já está cadastrado."

        if avatar_file and avatar_file.filename and not arquivo_permitido(avatar_file.filename):
            error = "Formato de imagem inválido (use png, jpg, jpeg, gif ou webp)."

        if error is None:
            avatar_nome = salvar_avatar(avatar_file)
            novo_usuario = User(
                username=username,
                password=generate_password_hash(password),
                avatar=avatar_nome,
            )
            db.session.add(novo_usuario)
            db.session.commit()
            flash("Cadastro realizado! Agora faça login.", "success")
            return redirect(url_for("auth.login"))

        flash(error, "danger")

    return render_template("auth/register.html")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()
        error = None

        if user is None or not check_password_hash(user.password, password):
            error = "Usuário ou senha inválidos."

        if error is None:
            session.clear()
            session["user_id"] = user.id
            return redirect(url_for("index"))

        flash(error, "danger")

    return render_template("auth/login.html")


@bp.before_app_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = db.session.get(User, user_id)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view
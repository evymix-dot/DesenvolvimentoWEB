import os
import time
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)
from werkzeug.utils import secure_filename
from .auth import arquivo_permitido, login_required
from .models import Post, db

bp = Blueprint("blog", __name__)


def salvar_imagem_post(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    if not arquivo_permitido(file_storage.filename):
        return None

    nome_seguro = secure_filename(file_storage.filename)
    nome_final = f"post_{int(time.time())}_{nome_seguro}"
    destino = os.path.join(current_app.config["UPLOAD_FOLDER"], "posts", nome_final)
    file_storage.save(destino)
    return nome_final


def get_post(id, check_author=True):
    post = db.session.get(Post, id)
    if post is None:
        abort(404, f"Post de id {id} não encontrado.")
    if check_author and post.author_id != g.user.id:
        abort(403)
    return post


@bp.route("/")
def index():
    posts = Post.query.order_by(Post.created.desc()).all()
    return render_template("blog/index.html", posts=posts)


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        imagem_file = request.files.get("imagem_post")

        error = None
        if not title:
            error = "O título é obrigatório."

        if imagem_file and imagem_file.filename and not arquivo_permitido(imagem_file.filename):
            error = "Arquivo de imagem não suportado."

        if error is not None:
            flash(error, "danger")
        else:
            nome_imagem = salvar_imagem_post(imagem_file)
            post = Post(
                title=title,
                body=body,
                author_id=g.user.id,
                imagem_post=nome_imagem,
            )
            db.session.add(post)
            db.session.commit()
            flash("Post publicado!", "success")
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html")


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    post = get_post(id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        imagem_file = request.files.get("imagem_post")

        error = None
        if not title:
            error = "O título é obrigatório."

        if imagem_file and imagem_file.filename and not arquivo_permitido(imagem_file.filename):
            error = "Arquivo de imagem não suportado."

        if error is not None:
            flash(error, "danger")
        else:
            post.title = title
            post.body = body

            # Se enviou uma nova imagem, substitui e tenta remover a antiga
            if imagem_file and imagem_file.filename:
                nova_imagem = salvar_imagem_post(imagem_file)
                if nova_imagem:
                    if post.imagem_post:
                        caminho_antigo = os.path.join(
                            current_app.config["UPLOAD_FOLDER"],
                            "posts",
                            post.imagem_post,
                        )
                        if os.path.exists(caminho_antigo):
                            try:
                                os.remove(caminho_antigo)
                            except OSError:
                                pass
                    post.imagem_post = nova_imagem

            db.session.commit()
            flash("Post atualizado.", "success")
            return redirect(url_for("blog.index"))

    return render_template("blog/update.html", post=post)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    post = get_post(id)
    db.session.delete(post)
    db.session.commit()
    flash("Post removido.", "info")
    return redirect(url_for("blog.index"))
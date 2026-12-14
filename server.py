from functools import wraps
import os
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for
from modelo_dao.producto_dao import ProductoDAO
from modelo_dao.usuario_dao import UsuarioDAO

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("Falta configurar SECRET_KEY en el archivo .env")

usuario_dao = UsuarioDAO()
producto_dao = ProductoDAO()


def login_required(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not session.get("nickname"):
            flash("Debes iniciar sesión para acceder a esta sección.", "warning")
            return redirect(url_for("login"))
        return vista(*args, **kwargs)

    return envoltura


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/servicios")
def servicios():
    return render_template("servicios.html")


@app.route("/contacto")
def contacto():
    return render_template("contactos.html")


@app.route("/contactos")
def contactos():
    return render_template("contactos.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nickname = (request.form.get("nickname") or "").strip()
        password = request.form.get("password") or ""

        try:
            usuario = usuario_dao.validar(nickname, password)
        except Exception as exc:
            flash(f"Error al validar credenciales: {exc}", "danger")
            return render_template("login.html")

        if usuario:
            session["nickname"] = usuario["nickname"]
            session["nombre"] = usuario["nombre"]
            flash(f"Bienvenido, {usuario['nombre']}.", "success")
            return redirect(url_for("productos"))

        flash("Usuario o contraseña incorrectos.", "danger")
        return render_template("login.html")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("login"))


@app.route("/productos")
@login_required
def productos():
    clave_busqueda = (request.args.get("clave") or "").strip()
    try:
        if clave_busqueda:
            encontrado = producto_dao.buscar(clave_busqueda)
            lista_productos = [encontrado] if encontrado else []
        else:
            lista_productos = producto_dao.consultar()
    except Exception as exc:
        return render_template("errorbd.html", mensaje=str(exc))

    return render_template(
        "productos.html",
        productos=lista_productos,
        clave_busqueda=clave_busqueda,
    )


if __name__ == "__main__":
    app.run(debug=True)
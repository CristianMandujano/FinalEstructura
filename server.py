from decimal import Decimal, InvalidOperation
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


def validar_datos_producto(form_data, clave_fija=None):
    clave = (clave_fija if clave_fija is not None else (form_data.get("clave") or "")).strip()
    descripcion = (form_data.get("descripcion") or "").strip()
    unidad = (form_data.get("unidad") or "").strip()
    precio_raw = (form_data.get("precio") or "").strip()
    existencia_raw = (form_data.get("existencia") or "").strip()

    errores = []
    if not clave or len(clave) > 6:
        errores.append("La clave es obligatoria y debe tener máximo 6 caracteres.")
    if not descripcion or len(descripcion) > 80:
        errores.append("La descripción es obligatoria y debe tener máximo 80 caracteres.")
    if not unidad or len(unidad) > 10:
        errores.append("La unidad es obligatoria y debe tener máximo 10 caracteres.")

    precio_num = None
    if not precio_raw:
        errores.append("El precio es obligatorio.")
    else:
        try:
            precio_num = Decimal(precio_raw.replace("$", "").replace(",", ""))
            if not precio_num.is_finite() or precio_num < 0:
                errores.append("El precio debe ser un número mayor o igual a 0.")
        except InvalidOperation:
            errores.append("El precio debe ser un número válido.")

    existencia_num = None
    if not existencia_raw:
        errores.append("La existencia es obligatoria.")
    else:
        try:
            existencia_num = int(existencia_raw)
            if existencia_num < 0:
                errores.append("La existencia debe ser un entero mayor o igual a 0.")
        except ValueError:
            errores.append("La existencia debe ser un número entero válido.")

    datos_limpios = {
        "clave": clave,
        "descripcion": descripcion,
        "unidad": unidad,
        "precio": precio_num,
        "existencia": existencia_num,
    }
    return errores, datos_limpios


def extraer_precio_numerico(precio_raw):
    if precio_raw is None:
        return ""
    if isinstance(precio_raw, (int, float, Decimal)):
        return str(precio_raw)
    return str(precio_raw).replace("$", "").replace(",", "").strip()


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


@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_producto():
    if request.method == "POST":
        errores, datos = validar_datos_producto(request.form)
        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template(
                "producto_form.html",
                modo="nuevo",
                action_url=url_for("nuevo_producto"),
                producto={
                    "clave": datos["clave"],
                    "descripcion": datos["descripcion"],
                    "unidad": datos["unidad"],
                    "existencia": request.form.get("existencia", ""),
                },
                precio_valor=request.form.get("precio", ""),
            )

        try:
            mensaje = producto_dao.insertar(
                datos["clave"],
                datos["descripcion"],
                datos["unidad"],
                datos["precio"],
                datos["existencia"],
            )
            flash(mensaje, "success")
            return redirect(url_for("productos"))
        except Exception as exc:
            flash(f"No se pudo guardar el producto: {exc}", "danger")
            return render_template(
                "producto_form.html",
                modo="nuevo",
                action_url=url_for("nuevo_producto"),
                producto={
                    "clave": datos["clave"],
                    "descripcion": datos["descripcion"],
                    "unidad": datos["unidad"],
                    "existencia": datos["existencia"],
                },
                precio_valor=datos["precio"],
            )

    return render_template(
        "producto_form.html",
        modo="nuevo",
        action_url=url_for("nuevo_producto"),
        producto=None,
        precio_valor="",
    )


@app.route("/productos/<clave>/editar", methods=["GET", "POST"])
@login_required
def editar_producto(clave):
    clave_limpia = (clave or "").strip()
    try:
        producto_actual = producto_dao.buscar(clave_limpia)
    except Exception as exc:
        return render_template("errorbd.html", mensaje=str(exc))

    if not producto_actual:
        flash(f"No se encontró el producto con clave '{clave_limpia}'.", "warning")
        return redirect(url_for("productos"))

    if request.method == "POST":
        errores, datos = validar_datos_producto(request.form, clave_fija=clave_limpia)
        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template(
                "producto_form.html",
                modo="editar",
                action_url=url_for("editar_producto", clave=clave_limpia),
                producto={
                    "clave": clave_limpia,
                    "descripcion": datos["descripcion"],
                    "unidad": datos["unidad"],
                    "existencia": request.form.get("existencia", ""),
                },
                precio_valor=request.form.get("precio", ""),
            )

        try:
            mensaje = producto_dao.modificar(
                datos["clave"],
                datos["descripcion"],
                datos["unidad"],
                datos["precio"],
                datos["existencia"],
            )
            flash(mensaje, "success")
            return redirect(url_for("productos"))
        except Exception as exc:
            flash(f"No se pudo actualizar el producto: {exc}", "danger")
            return render_template(
                "producto_form.html",
                modo="editar",
                action_url=url_for("editar_producto", clave=clave_limpia),
                producto={
                    "clave": clave_limpia,
                    "descripcion": datos["descripcion"],
                    "unidad": datos["unidad"],
                    "existencia": datos["existencia"],
                },
                precio_valor=datos["precio"],
            )

    return render_template(
        "producto_form.html",
        modo="editar",
        action_url=url_for("editar_producto", clave=clave_limpia),
        producto=producto_actual,
        precio_valor=extraer_precio_numerico(producto_actual.get("precio")),
    )


@app.route("/productos/<clave>/eliminar", methods=["POST"])
@login_required
def eliminar_producto(clave):
    clave_limpia = (clave or "").strip()
    try:
        mensaje = producto_dao.eliminar(clave_limpia)
        flash(mensaje, "success")
    except Exception as exc:
        flash(f"No se pudo eliminar el producto: {exc}", "danger")

    return redirect(url_for("productos"))


if __name__ == "__main__":
    app.run(debug=True)
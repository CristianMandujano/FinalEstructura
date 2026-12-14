import os
from dotenv import load_dotenv
from flask import Flask, render_template

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave-temporal-desarrollo")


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


@app.route("/productos")
def productos():
    return render_template("productos.html")


if __name__ == "__main__":
    app.run(debug=True)
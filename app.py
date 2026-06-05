from flask import Flask, render_template, request, redirect, session
import json
import os

app = Flask(__name__)
app.secret_key = 'clave_secreta_aqui'

# =========================
# DATOS DE ACCESO SOLO PARA ADMIN
# =========================
USUARIO_ADMIN = "Angel"
CONTRASEÑA_ADMIN = "rojas12341" # Cambia esto por tu clave

ARCHIVO = "inventario.json"
ARCHIVO_PEDIDOS = "pedidos.json"

# =========================
# FUNCIONES
# =========================
def cargar_inventario():
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_inventario(data):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def cargar_pedidos():
    if os.path.exists(ARCHIVO_PEDIDOS):
        with open(ARCHIVO_PEDIDOS, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_pedidos(data):
    with open(ARCHIVO_PEDIDOS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# =========================
# RUTAS
# =========================

# 🏠 PÁGINA PRINCIPAL (PÚBLICA - SIN CONTRASEÑA)
@app.route("/")
def index():
    inventario = cargar_inventario()
    return render_template("index.html", inventario=inventario)

# 🔐 PANTALLA DE LOGIN
@app.route("/login")
def login():
    return render_template("login.html")

# ✅ VERIFICAR LOGIN
@app.route("/checklogin", methods=["POST"])
def checklogin():
    usuario = request.form.get("usuario")
    password = request.form.get("password")

    if usuario == USUARIO_ADMIN and password == CONTRASEÑA_ADMIN:
        session['logueado'] = True
        return redirect("/admin")
    else:
        return render_template("login.html", error="Usuario o contraseña incorrectos")

# 🚪 SALIR
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# 🔒 PANEL ADMINISTRADOR (PROTEGIDO)
@app.route("/admin")
def admin():
    if not session.get('logueado'):
        return redirect("/login")
        
    inventario = cargar_inventario()
    pedidos = cargar_pedidos()
    return render_template("admin.html", inventario=inventario, pedidos=pedidos)

# ==================================
# ✅ AQUÍ PEGAS EL RESTO DE TU CÓDIGO
# ==================================

# AGREGAR
@app.route("/agregar", methods=["POST"])
def agregar():
    inventario = cargar_inventario()
    nuevo_id = 1
    if inventario:
        nuevo_id = max(p["id"] for p in inventario) + 1

    nuevo = {
        "id": nuevo_id,
        "raza": request.form["raza"],
        "precio": int(request.form["precio"]),
        "stock": int(request.form["stock"]),
        "color": request.form["color"],
        "imagen": request.form["imagen"],
        "descripcion": request.form["descripcion"]
    }
    inventario.append(nuevo)
    guardar_inventario(inventario)
    return redirect("/admin")

# ELIMINAR
@app.route("/eliminar/<int:id>")
def eliminar(id):
    inventario = cargar_inventario()
    inventario = [p for p in inventario if p["id"] != id]
    guardar_inventario(inventario)
    return redirect("/admin")

# EDITAR
@app.route("/editar/<int:id>")
def editar(id):
    inventario = cargar_inventario()
    producto = None
    for p in inventario:
        if p["id"] == id:
            producto = p
            break
    return render_template("editar.html", item=producto)

# ACTUALIZAR
@app.route("/actualizar/<int:id>", methods=["POST"])
def actualizar(id):
    inventario = cargar_inventario()
    for p in inventario:
        if p["id"] == id:
            p["raza"] = request.form["raza"]
            p["precio"] = int(request.form["precio"])
            p["stock"] = int(request.form["stock"])
            p["color"] = request.form["color"]
            p["imagen"] = request.form["imagen"]
            p["descripcion"] = request.form["descripcion"]
            break
    guardar_inventario(inventario)
    return redirect("/admin")

# ACTUALIZAR STOCK
@app.route("/actualizar-stock", methods=["POST"])
def actualizar_stock():
    data = request.get_json()
    inventario = cargar_inventario()
    for p in inventario:
        if p["id"] == data["id"]:
            p["stock"] = data["nuevoStock"]
            break
    guardar_inventario(inventario)
    return "OK"

# GUARDAR PEDIDO
@app.route("/guardar-pedido", methods=["POST"])
def guardar_pedido():
    data = request.get_json()
    pedidos = cargar_pedidos()
    pedidos.append(data)
    guardar_pedidos(pedidos)
    return "OK"

# ELIMINAR PEDIDO
@app.route("/eliminar-pedido/<int:index>")
def eliminar_pedido(index):
    pedidos = cargar_pedidos()
    if index < len(pedidos):
        pedidos.pop(index)
    guardar_pedidos(pedidos)
    return redirect("/admin")

# =========================
# EJECUTAR
# =========================
if __name__ == "__main__":
    app.run(debug=True)
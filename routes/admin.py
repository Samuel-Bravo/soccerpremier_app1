from datetime import datetime
from flask import Blueprint, jsonify, request, render_template
from flask_login import login_required
from db import db
from models import (
    Torneo, Equipo, Inscripcion, Jugador, RegistroJugador,
    Cancha, Arbitro, Partido, Gol, Incidencia
)

admin_bp = Blueprint("admin", __name__)

# -----------------------------
# VISTAS HTML ADMIN
# -----------------------------
@admin_bp.get("/")
def dashboard():
    return render_template("admin/dashboard.html")

@admin_bp.get("/login")
def login_admin():
    return render_template("admin/login_admin.html")

@admin_bp.get("/torneos")
def vista_torneos_admin():
    return render_template("admin/torneos_admin.html")

@admin_bp.get("/equipos")
def vista_equipos_admin():
    return render_template("admin/equipos_admin.html")

@admin_bp.get("/partidos")
def vista_partidos_admin():
    return render_template("admin/partidos_admin.html")

@admin_bp.get("/canchas")
def vista_canchas_admin():
    return render_template("admin/canchas_admin.html")

@admin_bp.get("/estadisticas")
def vista_estadisticas_admin():
    return render_template("admin/estadisticas_admin.html")

@admin_bp.get("/anuncios")
def vista_anuncios_admin():
    return render_template("admin/anuncios_admin.html")


# -----------------------------
# API ADMIN – TORNEOS
# -----------------------------
@admin_bp.post("/api/torneos")
@login_required
def crear_torneo():
    data = request.get_json(silent=True) or {}

    nombre = data.get("nombre", "").strip()
    if not nombre:
        return jsonify({"ok": False, "error": "El nombre es obligatorio"}), 400

    torneo = Torneo(
        nombre=nombre,
        categoria=data.get("categoria", ""),
        division=data.get("division", ""),
        visibilidad=data.get("visibilidad", "Publico"),
        estado=data.get("estado", "Activo"),
        tipo=data.get("tipo", "Liga"),
    )

    db.session.add(torneo)
    db.session.commit()

    return jsonify({"ok": True, "id": torneo.id_torneo, "mensaje": "Torneo creado"}), 201


# -----------------------------
# API ADMIN – EQUIPOS
# -----------------------------
@admin_bp.post("/api/equipos")
@login_required
def crear_equipo():
    data = request.get_json(silent=True) or {}

    nombre = data.get("nombre", "").strip()
    if not nombre:
        return jsonify({"ok": False, "error": "El nombre del equipo es obligatorio"}), 400

    equipo = Equipo(
        nombre=nombre,
        nombre_dt=data.get("nombre_dt", ""),
        categoria=data.get("categoria", ""),
        division=data.get("division", ""),
        estado=data.get("estado", "Activo"),
    )

    db.session.add(equipo)
    db.session.commit()

    return jsonify({"ok": True, "id": equipo.id_equipo, "mensaje": "Equipo creado"}), 201


# -----------------------------
# API ADMIN – CANCHAS
# -----------------------------
@admin_bp.post("/api/canchas")
@login_required
def crear_cancha():
    data = request.get_json(silent=True) or {}

    nombre = data.get("nombre", "").strip()
    if not nombre:
        return jsonify({"ok": False, "error": "El nombre de la cancha es obligatorio"}), 400

    cancha = Cancha(
        nombre=nombre,
        estado=data.get("estado", "Disponible"),
    )

    db.session.add(cancha)
    db.session.commit()

    return jsonify({"ok": True, "id": cancha.id_cancha, "mensaje": "Cancha creada"}), 201


# -----------------------------
# API ADMIN – PARTIDOS
# -----------------------------
@admin_bp.post("/api/partidos")
@login_required
def crear_partido():
    data = request.get_json(silent=True) or {}

    required = ["id_torneo", "id_cancha", "id_arbitro", "id_inscripcion_1", "id_inscripcion_2", "fecha", "hora"]
    for campo in required:
        if not data.get(campo):
            return jsonify({"ok": False, "error": f"El campo '{campo}' es obligatorio"}), 400

    partido = Partido(
        id_torneo=data["id_torneo"],
        id_cancha=data["id_cancha"],
        id_arbitro=data["id_arbitro"],
        id_inscripcion_1=data["id_inscripcion_1"],
        id_inscripcion_2=data["id_inscripcion_2"],
        fecha=datetime.strptime(data["fecha"], "%Y-%m-%d").date(),
        hora=datetime.strptime(data["hora"], "%H:%M").time(),
        estado=data.get("estado", "Programado"),
    )

    db.session.add(partido)
    db.session.commit()

    return jsonify({"ok": True, "id": partido.id_partido, "mensaje": "Partido creado"}), 201
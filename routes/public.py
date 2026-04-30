from flask import Blueprint, jsonify, request, render_template
from db import db
from models import (
    Torneo, Equipo, Inscripcion, Jugador, RegistroJugador,
    Cancha, Arbitro, Partido, Gol, Incidencia
)

public_bp = Blueprint("public", __name__)


# -----------------------------
# VISTAS HTML
# -----------------------------
@public_bp.get("/")
def index():
    return render_template("public/index.html")

@public_bp.get("/torneos")
def pagina_torneos():
    return render_template("public/torneos.html")

@public_bp.get("/equipos")
def pagina_equipos():
    return render_template("public/equipos.html")

@public_bp.get("/partidos")
def pagina_partidos():
    return render_template("public/partidos.html")

@public_bp.get("/resultados")
def pagina_resultados():
    return render_template("public/resultados.html")

@public_bp.get("/posiciones")
def pagina_posiciones():
    return render_template("public/posiciones.html")

@public_bp.get("/estadisticas")
def pagina_estadisticas():
    return render_template("public/estadisticas.html")

@public_bp.get("/canchas")
def pagina_canchas():
    return render_template("public/canchas.html")

@public_bp.get("/anuncios")
def pagina_anuncios():
    return render_template("public/anuncios.html")

@public_bp.get("/login")
def pagina_login():
    return render_template("public/login.html")


# -----------------------------
# API PÚBLICA
# -----------------------------
@public_bp.get("/health")
def health():
    return jsonify({
        "ok": True,
        "servicio": "soccerpremier_backend"
    })


@public_bp.get("/api/torneos")
def listar_torneos():
    torneos = db.session.execute(
        db.select(Torneo).order_by(Torneo.id_torneo.desc())
    ).scalars().all()

    return jsonify([
        {
            "id": t.id_torneo,
            "nombre": t.nombre,
            "categoria": t.categoria,
            "division": t.division,
            "visibilidad": t.visibilidad,
            "estado": t.estado,
            "tipo": t.tipo
        }
        for t in torneos
    ])


@public_bp.get("/api/equipos")
def listar_equipos():
    equipos = db.session.execute(
        db.select(Equipo).order_by(Equipo.nombre.asc())
    ).scalars().all()

    return jsonify([
        {
            "id": e.id_equipo,
            "nombre": e.nombre,
            "nombre_dt": e.nombre_dt,
            "categoria": e.categoria,
            "division": e.division,
            "estado": e.estado
        }
        for e in equipos
    ])


@public_bp.get("/api/canchas")
def listar_canchas():
    canchas = db.session.execute(
        db.select(Cancha).order_by(Cancha.nombre.asc())
    ).scalars().all()

    return jsonify([
        {
            "id": c.id_cancha,
            "nombre": c.nombre,
            "estado": c.estado
        }
        for c in canchas
    ])


@public_bp.get("/api/arbitros")
def listar_arbitros():
    arbitros = db.session.execute(
        db.select(Arbitro).order_by(Arbitro.nombre.asc())
    ).scalars().all()

    return jsonify([
        {
            "id": a.id_arbitro,
            "nombre": f"{a.nombre} {a.apellido_paterno} {a.apellido_materno or ''}".strip(),
            "telefono": a.telefono,
            "estado": a.estado
        }
        for a in arbitros
    ])


@public_bp.get("/api/partidos")
def listar_partidos():
    torneo_id = request.args.get("torneo_id", type=int)

    stmt = db.select(Partido).order_by(Partido.fecha.asc(), Partido.hora.asc())
    if torneo_id:
        stmt = stmt.filter_by(id_torneo=torneo_id)

    partidos = db.session.execute(stmt).scalars().all()

    resultado = []
    for p in partidos:
        # Obtener los nombres de equipo a través de inscripción
        equipo_local = p.inscripcion_local.equipo.nombre if p.inscripcion_local else "—"
        equipo_visitante = p.inscripcion_visitante.equipo.nombre if p.inscripcion_visitante else "—"

        # Contar goles por equipo
        goles_local = sum(1 for g in p.goles if g.id_inscripcion == p.id_inscripcion_1)
        goles_visitante = sum(1 for g in p.goles if g.id_inscripcion == p.id_inscripcion_2)

        resultado.append({
            "id": p.id_partido,
            "torneo": p.torneo.nombre,
            "local": equipo_local,
            "visitante": equipo_visitante,
            "cancha": p.cancha.nombre if p.cancha else None,
            "arbitro": f"{p.arbitro.nombre} {p.arbitro.apellido_paterno}" if p.arbitro else None,
            "fecha": p.fecha.isoformat(),
            "hora": p.hora.strftime("%H:%M"),
            "estado": p.estado,
            "goles_local": goles_local,
            "goles_visitante": goles_visitante
        })

    return jsonify(resultado)


@public_bp.get("/api/estadisticas/goleadores")
def goleadores():
    """Top goleadores del torneo (o global)."""
    torneo_id = request.args.get("torneo_id", type=int)

    stmt = (
        db.select(
            Jugador.nombre,
            Jugador.apellido_paterno,
            Equipo.nombre.label("equipo"),
            db.func.count(Gol.id_gol).label("goles")
        )
        .join(RegistroJugador, RegistroJugador.id_jugador == Jugador.id_jugador)
        .join(Gol, Gol.id_registro_jugador == RegistroJugador.id_registro_jugador)
        .join(Inscripcion, Inscripcion.id_inscripcion == RegistroJugador.id_inscripcion)
        .join(Equipo, Equipo.id_equipo == Inscripcion.id_equipo)
    )

    if torneo_id:
        stmt = stmt.join(Partido, Partido.id_partido == Gol.id_partido)
        stmt = stmt.filter(Partido.id_torneo == torneo_id)

    stmt = stmt.group_by(
        Jugador.id_jugador, Jugador.nombre, Jugador.apellido_paterno, Equipo.nombre
    ).order_by(db.text("goles DESC")).limit(20)

    rows = db.session.execute(stmt).all()

    return jsonify([
        {
            "jugador": f"{r.nombre} {r.apellido_paterno}",
            "equipo": r.equipo,
            "goles": r.goles
        }
        for r in rows
    ])


@public_bp.get("/api/estadisticas/incidencias")
def incidencias():
    """Incidencias (tarjetas) recientes."""
    torneo_id = request.args.get("torneo_id", type=int)

    stmt = (
        db.select(
            Incidencia.tipo,
            Incidencia.descripcion,
            Jugador.nombre.label("jugador_nombre"),
            Jugador.apellido_paterno,
            Equipo.nombre.label("equipo"),
        )
        .join(RegistroJugador, RegistroJugador.id_registro_jugador == Incidencia.id_registro_jugador)
        .join(Jugador, Jugador.id_jugador == RegistroJugador.id_jugador)
        .join(Inscripcion, Inscripcion.id_inscripcion == Incidencia.id_inscripcion)
        .join(Equipo, Equipo.id_equipo == Inscripcion.id_equipo)
    )

    if torneo_id:
        stmt = stmt.join(Partido, Partido.id_partido == Incidencia.id_partido)
        stmt = stmt.filter(Partido.id_torneo == torneo_id)

    stmt = stmt.order_by(Incidencia.id_incidencia.desc()).limit(50)
    rows = db.session.execute(stmt).all()

    return jsonify([
        {
            "tipo": r.tipo,
            "descripcion": r.descripcion,
            "jugador": f"{r.jugador_nombre} {r.apellido_paterno}",
            "equipo": r.equipo
        }
        for r in rows
    ])
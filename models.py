"""
models.py – Modelos SQLAlchemy mapeados al esquema PostgreSQL en Supabase.

Cada clase refleja exactamente una tabla del esquema definido en BDD_1.sql.
Los nombres de tabla y columna coinciden con los que ya existen en Supabase.
"""

from datetime import date, time, datetime
from decimal import Decimal
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from db import db


# =========================================================
# TABLA: torneo
# =========================================================
class Torneo(db.Model):
    __tablename__ = "torneo"

    id_torneo = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    division = db.Column(db.String(50), nullable=False)
    visibilidad = db.Column(db.String(35), nullable=False)
    estado = db.Column(db.String(35), nullable=False)
    tipo = db.Column(db.String(30), nullable=False)

    # Relaciones
    inscripciones = db.relationship("Inscripcion", backref="torneo", lazy=True)
    partidos = db.relationship("Partido", backref="torneo", lazy=True)


# =========================================================
# TABLA: equipo
# =========================================================
class Equipo(db.Model):
    __tablename__ = "equipo"

    id_equipo = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nombre_dt = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    division = db.Column(db.String(50), nullable=False)
    estado = db.Column(db.String(50), nullable=False)

    # Relaciones
    inscripciones = db.relationship("Inscripcion", backref="equipo", lazy=True)


# =========================================================
# TABLA: inscripcion
# =========================================================
class Inscripcion(db.Model):
    __tablename__ = "inscripcion"

    id_inscripcion = db.Column(db.Integer, primary_key=True)
    id_torneo = db.Column(db.Integer, db.ForeignKey("torneo.id_torneo"), nullable=False)
    id_equipo = db.Column(db.Integer, db.ForeignKey("equipo.id_equipo"), nullable=False)
    fecha_inscripcion = db.Column(db.Date, nullable=False)
    estado_inscripcion = db.Column(db.String(35), nullable=False)

    # Relaciones
    registros_jugador = db.relationship("RegistroJugador", backref="inscripcion", lazy=True)
    pago = db.relationship("PagoInscripcion", backref="inscripcion", uselist=False, lazy=True)
    partidos_local = db.relationship(
        "Partido", foreign_keys="Partido.id_inscripcion_1", backref="inscripcion_local", lazy=True
    )
    partidos_visitante = db.relationship(
        "Partido", foreign_keys="Partido.id_inscripcion_2", backref="inscripcion_visitante", lazy=True
    )

    __table_args__ = (
        db.UniqueConstraint("id_torneo", "id_equipo", name="uq_inscripcion_torneo_equipo"),
    )


# =========================================================
# TABLA: jugador
# =========================================================
class Jugador(db.Model):
    __tablename__ = "jugador"

    id_jugador = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(60), nullable=False)
    apellido_paterno = db.Column(db.String(60), nullable=False)
    apellido_materno = db.Column(db.String(60), nullable=True)
    fecha_nacimiento = db.Column(db.Date, nullable=False)
    sexo = db.Column(db.String(20), nullable=False)

    # Relaciones
    registros = db.relationship("RegistroJugador", backref="jugador", lazy=True)
    contactos_emergencia = db.relationship("ContactoEmergencia", backref="jugador", lazy=True)


# =========================================================
# TABLA: registro_jugador
# =========================================================
class RegistroJugador(db.Model):
    __tablename__ = "registro_jugador"

    id_registro_jugador = db.Column(db.Integer, primary_key=True)
    id_inscripcion = db.Column(db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False)
    id_jugador = db.Column(db.Integer, db.ForeignKey("jugador.id_jugador"), nullable=False)
    dorsal = db.Column(db.Integer, nullable=False)
    es_capitan = db.Column(db.Boolean, nullable=False, default=False)

    # Relaciones
    goles = db.relationship("Gol", backref="registro_jugador", lazy=True)
    incidencias = db.relationship("Incidencia", backref="registro_jugador", lazy=True)

    __table_args__ = (
        db.UniqueConstraint("id_inscripcion", "id_jugador", name="uq_registro_inscripcion_jugador"),
        db.UniqueConstraint("id_inscripcion", "dorsal", name="uq_registro_inscripcion_dorsal"),
    )


# =========================================================
# TABLA: contacto_emergencia
# =========================================================
class ContactoEmergencia(db.Model):
    __tablename__ = "contacto_emergencia"

    id_contacto_emergencia = db.Column(db.Integer, primary_key=True)
    id_jugador = db.Column(db.Integer, db.ForeignKey("jugador.id_jugador"), nullable=False)
    nombre_contacto = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    parentesco = db.Column(db.String(40), nullable=False)


# =========================================================
# TABLA: cancha
# =========================================================
class Cancha(db.Model):
    __tablename__ = "cancha"

    id_cancha = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    estado = db.Column(db.String(35), nullable=False)

    # Relaciones
    partidos = db.relationship("Partido", backref="cancha", lazy=True)


# =========================================================
# TABLA: arbitro
# =========================================================
class Arbitro(db.Model):
    __tablename__ = "arbitro"

    id_arbitro = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(60), nullable=False)
    apellido_paterno = db.Column(db.String(60), nullable=False)
    apellido_materno = db.Column(db.String(60), nullable=True)
    telefono = db.Column(db.String(20), nullable=False)
    estado = db.Column(db.String(35), nullable=False)

    # Relaciones
    partidos = db.relationship("Partido", backref="arbitro", lazy=True)


# =========================================================
# TABLA: partido
# =========================================================
class Partido(db.Model):
    __tablename__ = "partido"

    id_partido = db.Column(db.Integer, primary_key=True)
    id_torneo = db.Column(db.Integer, db.ForeignKey("torneo.id_torneo"), nullable=False)
    id_cancha = db.Column(db.Integer, db.ForeignKey("cancha.id_cancha"), nullable=False)
    id_arbitro = db.Column(db.Integer, db.ForeignKey("arbitro.id_arbitro"), nullable=False)
    id_inscripcion_1 = db.Column(db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False)
    id_inscripcion_2 = db.Column(db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora = db.Column(db.Time, nullable=False)
    estado = db.Column(db.String(35), nullable=False)

    # Relaciones
    goles = db.relationship("Gol", backref="partido", lazy=True)
    incidencias = db.relationship("Incidencia", backref="partido", lazy=True)
    pagos_arbitraje = db.relationship("PagoArbitraje", backref="partido", lazy=True)

    __table_args__ = (
        db.CheckConstraint("id_inscripcion_1 <> id_inscripcion_2", name="chk_partido_inscripciones_distintas"),
    )


# =========================================================
# TABLA: pago_inscripcion  (relación 1:1 con inscripcion)
# =========================================================
class PagoInscripcion(db.Model):
    __tablename__ = "pago_inscripcion"

    id_pago_inscripcion = db.Column(db.Integer, primary_key=True)
    id_inscripcion = db.Column(
        db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False, unique=True
    )
    fecha_pago = db.Column(db.Date, nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    metodo_pago = db.Column(db.String(30), nullable=False)


# =========================================================
# TABLA: pago_arbitraje
# =========================================================
class PagoArbitraje(db.Model):
    __tablename__ = "pago_arbitraje"

    id_pago_arbitraje = db.Column(db.Integer, primary_key=True)
    id_partido = db.Column(db.Integer, db.ForeignKey("partido.id_partido"), nullable=False)
    id_inscripcion = db.Column(db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False)
    fecha_pago = db.Column(db.Date, nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    metodo_pago = db.Column(db.String(30), nullable=False)


# =========================================================
# TABLA: incidencia
# =========================================================
class Incidencia(db.Model):
    __tablename__ = "incidencia"

    id_incidencia = db.Column(db.Integer, primary_key=True)
    id_partido = db.Column(db.Integer, db.ForeignKey("partido.id_partido"), nullable=False)
    id_registro_jugador = db.Column(
        db.Integer, db.ForeignKey("registro_jugador.id_registro_jugador"), nullable=False
    )
    id_inscripcion = db.Column(db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False)
    tipo = db.Column(db.String(40), nullable=False)
    descripcion = db.Column(db.String(255), nullable=False)


# =========================================================
# TABLA: gol
# =========================================================
class Gol(db.Model):
    __tablename__ = "gol"

    id_gol = db.Column(db.Integer, primary_key=True)
    id_partido = db.Column(db.Integer, db.ForeignKey("partido.id_partido"), nullable=False)
    id_registro_jugador = db.Column(
        db.Integer, db.ForeignKey("registro_jugador.id_registro_jugador"), nullable=False
    )
    id_inscripcion = db.Column(db.Integer, db.ForeignKey("inscripcion.id_inscripcion"), nullable=False)


# =========================================================
# TABLA: usuario_admin
# =========================================================
class UsuarioAdmin(UserMixin, db.Model):
    __tablename__ = "usuario_admin"

    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    nombre_completo = db.Column(db.String(100), nullable=False)
    rol = db.Column(db.String(30), nullable=False, default="admin")
    estado = db.Column(db.String(20), nullable=False, default="activo")

    # Flask-Login requiere que la propiedad 'id' exista
    def get_id(self):
        return str(self.id_usuario)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
"""
Inicializa la base de datos local y carga datos de prueba.
"""
from app import app
from db import db
from models import (
    Torneo, Equipo, Inscripcion, Jugador, RegistroJugador,
    ContactoEmergencia, Cancha, Arbitro, Partido,
    PagoInscripcion, PagoArbitraje, Gol, Incidencia, UsuarioAdmin
)
from datetime import date, time

with app.app_context():
    # Crear todas las tablas
    db.create_all()
    print("Tablas creadas correctamente.")

    # Verificar si ya hay datos
    if db.session.execute(db.select(Torneo)).first():
        print("La base de datos ya tiene datos. No se insertaron duplicados.")
    else:
        # ── TORNEO ──
        torneo = Torneo(
            nombre="Apertura 2026",
            categoria="Juvenil",
            division="Primera",
            visibilidad="Publico",
            estado="Activo",
            tipo="Liga"
        )
        db.session.add(torneo)
        db.session.flush()

        # ── EQUIPOS ──
        equipo1 = Equipo(nombre="Halcones FC", nombre_dt="Carlos Ruiz", categoria="Juvenil", division="Primera", estado="Activo")
        equipo2 = Equipo(nombre="Leones FC", nombre_dt="Miguel Torres", categoria="Juvenil", division="Primera", estado="Activo")
        db.session.add_all([equipo1, equipo2])
        db.session.flush()

        # ── JUGADORES ──
        j1 = Jugador(nombre="Juan", apellido_paterno="Perez", apellido_materno="Lopez", fecha_nacimiento=date(2008, 5, 10), sexo="Masculino")
        j2 = Jugador(nombre="Luis", apellido_paterno="Martinez", apellido_materno="Garcia", fecha_nacimiento=date(2008, 7, 21), sexo="Masculino")
        j3 = Jugador(nombre="Carlos", apellido_paterno="Ramirez", apellido_materno="Santos", fecha_nacimiento=date(2007, 11, 3), sexo="Masculino")
        db.session.add_all([j1, j2, j3])
        db.session.flush()

        # ── CANCHA ──
        cancha = Cancha(nombre="Cancha 1", estado="Disponible")
        db.session.add(cancha)
        db.session.flush()

        # ── ARBITRO ──
        arbitro = Arbitro(nombre="Mario", apellido_paterno="Lopez", apellido_materno="Diaz", telefono="8123456789", estado="Activo")
        db.session.add(arbitro)
        db.session.flush()

        # ── INSCRIPCIONES ──
        insc1 = Inscripcion(id_torneo=torneo.id_torneo, id_equipo=equipo1.id_equipo, fecha_inscripcion=date(2026, 4, 4), estado_inscripcion="Pagada")
        insc2 = Inscripcion(id_torneo=torneo.id_torneo, id_equipo=equipo2.id_equipo, fecha_inscripcion=date(2026, 4, 4), estado_inscripcion="Pagada")
        db.session.add_all([insc1, insc2])
        db.session.flush()

        # ── REGISTRO JUGADORES ──
        reg1 = RegistroJugador(id_inscripcion=insc1.id_inscripcion, id_jugador=j1.id_jugador, dorsal=10, es_capitan=True)
        reg2 = RegistroJugador(id_inscripcion=insc1.id_inscripcion, id_jugador=j2.id_jugador, dorsal=7, es_capitan=False)
        reg3 = RegistroJugador(id_inscripcion=insc2.id_inscripcion, id_jugador=j3.id_jugador, dorsal=9, es_capitan=True)
        db.session.add_all([reg1, reg2, reg3])
        db.session.flush()

        # ── PARTIDO ──
        partido = Partido(
            id_torneo=torneo.id_torneo,
            id_cancha=cancha.id_cancha,
            id_arbitro=arbitro.id_arbitro,
            id_inscripcion_1=insc1.id_inscripcion,
            id_inscripcion_2=insc2.id_inscripcion,
            fecha=date(2026, 4, 10),
            hora=time(18, 0),
            estado="Programado"
        )
        db.session.add(partido)
        db.session.flush()

        # ── PAGOS INSCRIPCION ──
        db.session.add_all([
            PagoInscripcion(id_inscripcion=insc1.id_inscripcion, fecha_pago=date(2026, 4, 4), monto=1500.00, metodo_pago="Transferencia"),
            PagoInscripcion(id_inscripcion=insc2.id_inscripcion, fecha_pago=date(2026, 4, 4), monto=1500.00, metodo_pago="Efectivo"),
        ])

        # ── PAGOS ARBITRAJE ──
        db.session.add_all([
            PagoArbitraje(id_partido=partido.id_partido, id_inscripcion=insc1.id_inscripcion, fecha_pago=date(2026, 4, 9), monto=300.00, metodo_pago="Transferencia"),
            PagoArbitraje(id_partido=partido.id_partido, id_inscripcion=insc2.id_inscripcion, fecha_pago=date(2026, 4, 9), monto=300.00, metodo_pago="Efectivo"),
        ])

        # ── GOLES ──
        db.session.add_all([
            Gol(id_partido=partido.id_partido, id_registro_jugador=reg1.id_registro_jugador, id_inscripcion=insc1.id_inscripcion),
            Gol(id_partido=partido.id_partido, id_registro_jugador=reg3.id_registro_jugador, id_inscripcion=insc2.id_inscripcion),
        ])

        # ── INCIDENCIAS ──
        db.session.add(Incidencia(
            id_partido=partido.id_partido,
            id_registro_jugador=reg2.id_registro_jugador,
            id_inscripcion=insc1.id_inscripcion,
            tipo="Tarjeta Amarilla",
            descripcion="Falta por juego brusco"
        ))

        # ── ADMIN ──
        admin = UsuarioAdmin(
            nombre_usuario="admin",
            nombre_completo="Administrador Principal",
        )
        admin.set_password("admin123")
        db.session.add(admin)

        db.session.commit()
        print("Datos de prueba insertados correctamente.")

    # Verificación final
    print("\n== RESUMEN ==")
    print(f"  Torneos:       {db.session.execute(db.select(db.func.count(Torneo.id_torneo))).scalar()}")
    print(f"  Equipos:       {db.session.execute(db.select(db.func.count(Equipo.id_equipo))).scalar()}")
    print(f"  Jugadores:     {db.session.execute(db.select(db.func.count(Jugador.id_jugador))).scalar()}")
    print(f"  Inscripciones: {db.session.execute(db.select(db.func.count(Inscripcion.id_inscripcion))).scalar()}")
    print(f"  Partidos:      {db.session.execute(db.select(db.func.count(Partido.id_partido))).scalar()}")
    print(f"  Goles:         {db.session.execute(db.select(db.func.count(Gol.id_gol))).scalar()}")
    print(f"  Incidencias:   {db.session.execute(db.select(db.func.count(Incidencia.id_incidencia))).scalar()}")
    print(f"  Admins:        {db.session.execute(db.select(db.func.count(UsuarioAdmin.id_usuario))).scalar()}")
    print("\nBase de datos lista!")

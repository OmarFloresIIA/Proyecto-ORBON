#!/usr/bin/env python3
"""Regenerador reproducible del conjunto sintético del proyecto ERGON (Práctica 4).

Genera un archivo XLSX compatible con todas las migraciones (000 a 003),
scripts/poblar.py, scripts/ejecutar-practica.py y scripts/relax/exportar-grupo.py:
  - 80 clientes (60 NACIONAL, 20 EXPORTACION)
  - 30 transportistas (20 solo nacional, 4 duales, 6 solo internacional)
  - 40 productos (10 modelos x 4 presentaciones: 24 OMNIGOLD, 4 HYVOLT, 12 HYPRENE)
  - 100 sucursales (jerarquía geográfica consistente ciudad -> estado -> país en 3FN)
  - 500 pedidos (444 ENTREGADO, 41 CANCELADO, 8 ENVIADO, 7 EN PROCESO; 456 activos)
  - 1,500 detalles (1 a 8 por pedido, precioAplicado > costoProduccion)
  - 452 envíos (uno por cada pedido ENVIADO o ENTREGADO, fecha posterior al pedido)
  - Hoja Notas (12 renglones de documentación)

Por seguridad, el script NO sobrescribe datos/base_datos_pedidos2.xlsx salvo que
se indique explícitamente --sobrescribir (o se elija otra ruta con --salida).
"""
from __future__ import annotations

import argparse
import datetime as dt
import random
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "datos" / "base_datos_pedidos2_regenerado.xlsx"
CANONICAL_OUT = ROOT / "datos" / "base_datos_pedidos2.xlsx"

MODELOS_PRODUCTO = [
    ("HV2", "HYVOLT II", "HYVOLT", 1800.0, 2900.0),
    ("HG1", "HYGOLD 100", "OMNIGOLD", 220.0, 480.0),
    ("HG5", "HYGOLD 5000BS", "OMNIGOLD", 310.0, 620.0),
    ("HGL", "HYGOLD L-2000", "OMNIGOLD", 260.0, 540.0),
    ("OA1", "OMNIGOLD A12", "OMNIGOLD", 290.0, 590.0),
    ("OP1", "OMNIGOLD P100N", "OMNIGOLD", 340.0, 680.0),
    ("OP2", "OMNIGOLD P220N", "OMNIGOLD", 360.0, 720.0),
    ("HPB", "HYPRENE BO150", "HYPRENE", 140.0, 320.0),
    ("HPL", "HYPRENE L2000", "HYPRENE", 180.0, 390.0),
    ("HP1", "HYPRENE P150 BS", "HYPRENE", 160.0, 360.0),
]

PROV_MAQUINARIA = [
    "Maquinaria Industrial del Centro",
    "Equipos y Lubricantes del Bajío",
    "Suministros Industriales Monterrey",
    "Tecnología en Fluidos MX",
]
PROV_TRANSFORMADOR = [
    "Transformadores del Norte",
    "Schneider Electric MX",
    "Prolec GE",
    "Siemens Energy México",
]
PROV_TRANSPORTE = [
    "Flotillas y Lubricación del Norte",
    "Autotransportes Especializados MX",
    "Química Automotriz del Pacífico",
    "Soluciones de Transporte Industrial",
]

# Jerarquía estricta en 3FN: cada ciudad pertenece a un único estado, cada estado a un único país.
UBICACIONES_MX = [
    ("Matamoros", "Tamaulipas", "México", "868"),
    ("Reynosa", "Tamaulipas", "México", "899"),
    ("Tlaquepaque", "Jalisco", "México", "33"),
    ("Zapopan", "Jalisco", "México", "33"),
    ("Iztapalapa", "Ciudad de México", "México", "55"),
    ("Azcapotzalco", "Ciudad de México", "México", "55"),
    ("Apodaca", "Nuevo León", "México", "81"),
    ("Santa Catarina", "Nuevo León", "México", "81"),
    ("Toluca", "Estado de México", "México", "722"),
    ("Tlalnepantla", "Estado de México", "México", "55"),
    ("León", "Guanajuato", "México", "477"),
    ("Celaya", "Guanajuato", "México", "461"),
    ("Querétaro", "Querétaro", "México", "442"),
    ("San Juan del Río", "Querétaro", "México", "427"),
    ("Puebla", "Puebla", "México", "222"),
    ("Tehuacán", "Puebla", "México", "238"),
    ("Saltillo", "Coahuila", "México", "844"),
    ("Torreón", "Coahuila", "México", "871"),
    ("Chihuahua", "Chihuahua", "México", "614"),
    ("Ciudad Juárez", "Chihuahua", "México", "656"),
    ("Hermosillo", "Sonora", "México", "662"),
    ("Tijuana", "Baja California", "México", "664"),
    ("San Luis Potosí", "San Luis Potosí", "México", "444"),
    ("Aguascalientes", "Aguascalientes", "México", "449"),
    ("Veracruz", "Veracruz", "México", "229"),
    ("Mérida", "Yucatán", "México", "999"),
    ("Culiacán", "Sinaloa", "México", "667"),
    ("Morelia", "Michoacán", "México", "443"),
    ("Cuernavaca", "Morelos", "México", "777"),
    ("Villahermosa", "Tabasco", "México", "993"),
    ("Durango", "Durango", "México", "618"),
    ("Pachuca", "Hidalgo", "México", "771"),
    ("Oaxaca", "Oaxaca", "México", "951"),
    ("Tuxtla Gutiérrez", "Chiapas", "México", "961"),
    ("Zacatecas", "Zacatecas", "México", "492"),
]

UBICACIONES_EXT = [
    ("Houston", "Texas", "Estados Unidos", "1", "US"),
    ("Dallas", "Texas", "Estados Unidos", "1", "US"),
    ("Chicago", "Illinois", "Estados Unidos", "1", "US"),
    ("Detroit", "Michigan", "Estados Unidos", "1", "US"),
    ("Toronto", "Ontario", "Canadá", "1", "CA"),
    ("Montreal", "Quebec", "Canadá", "1", "CA"),
    ("Colonia", "Renania del Norte-Westfalia", "Alemania", "49", "AL"),
    ("Múnich", "Baviera", "Alemania", "49", "AL"),
    ("Milán", "Lombardía", "Italia", "39", "IT"),
    ("Turín", "Piamonte", "Italia", "39", "IT"),
    ("Daegu", "Daegu", "Corea del Sur", "82", "CO"),
    ("Busan", "Busan", "Corea del Sur", "82", "CO"),
    ("São Paulo", "São Paulo", "Brasil", "55", "BR"),
    ("Curitiba", "Paraná", "Brasil", "55", "BR"),
    ("Medellín", "Antioquia", "Colombia", "57", "CL"),
    ("Bogotá", "Cundinamarca", "Colombia", "57", "CL"),
]

PREFIJOS_EMPRESA = [
    "Distribuidora", "Eléctrica", "Industrias", "Manufacturas", "Comercializadora",
    "Grupo", "Energía", "Corporativo", "Ingeniería", "Sistemas",
]
NOMBRES_EMPRESA = [
    "Metrópoli", "Nova", "Cobalto", "Ópalo", "Titán", "Vértice", "Aurora", "Fénix",
    "Atlas", "Orión", "Cumbre", "Norteña", "Pacífico", "Sierra", "Delta", "Alianza",
    "Solis", "Vanguardia", "Ícaro", "Magna", "Zafiro", "Bruma", "Fuerza", "Vector",
    "Prisma", "Térmica", "Impulso", "Eje", "Lumen", "Roca", "Acero", "Ámbar",
]
SUFIJOS_MX = ["S.A. de C.V.", "S.A.P.I. de C.V.", "S.A.B. de C.V.", "S. de R.L. de C.V."]
SUFIJOS_EXT = ["LLC", "Inc.", "Corp.", "GmbH", "S.A."]
REGIMENES = [
    "601 - General de Ley Personas Morales",
    "626 - Régimen Simplificado de Confianza",
]
AGENCIAS_ADUANALES = [
    "Grupo Aduanero del Norte",
    "Despachos Aduanales Delta",
    "Agencia Aduanal del Pacífico",
    "Comercio Exterior Integral MX",
]
PREFIJOS_ADUANA = ["VER", "LZC", "MAN", "NLD", "GUA", "ALT"]
CALLES = [
    "Av. Industrial", "Blvd. Central", "Calle Zaragoza", "Calle Reforma",
    "Calle Allende", "Calz. Tecnológica", "Av. Parque Industrial", "Av. Manufactura",
]
TIPOS_PLANTA = ["Planta", "Complejo", "Bodega", "Centro de Distribución"]


def _slug(texto: str) -> str:
    reemplazos = str.maketrans("áéíóúÁÉÍÓÚñÑüÜãÃ ", "aeiouaeiounnuuaa ")
    limpio = texto.translate(reemplazos).lower()
    return re.sub(r"[^a-z0-9]", "", limpio)


def _generar_rfc(rng: random.Random, usados: set[str]) -> str:
    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    alfanum = letras + "0123456789"
    while True:
        pref = "".join(rng.choice(letras) for _ in range(3))
        anio = rng.randint(0, 23)
        mes = rng.randint(1, 12)
        dia = rng.randint(1, 28)
        homo = "".join(rng.choice(alfanum) for _ in range(3))
        rfc = f"{pref}{anio:02d}{mes:02d}{dia:02d}{homo}"
        if rfc not in usados:
            usados.add(rfc)
            return rfc


def _generar_telefono(rng: random.Random, codigo_pais: str, lada: str | None = None) -> str:
    if codigo_pais == "52":
        area = lada or rng.choice(["55", "33", "81", "222", "442", "477", "662", "722"])
        if len(area) == 2:
            return f"+52 {area} {rng.randint(1000,9999)} {rng.randint(1000,9999)}"
        return f"+52 {area} {rng.randint(1000,9999)} {rng.randint(1000,9999)}"
    return f"+{codigo_pais} {rng.randint(200,999)} {rng.randint(100,999)} {rng.randint(1000,9999)}"


def _dias_habiles(inicio: dt.date, fin: dt.date) -> list[dt.date]:
    dias = []
    cur = inicio
    while cur <= fin:
        if cur.weekday() < 5:
            dias.append(cur)
        cur += dt.timedelta(days=1)
    return dias


def generar_tablas(seed: int = 2026) -> dict[str, tuple[list[str], list[list[object]]]]:
    rng = random.Random(seed)
    rfcs_usados: set[str] = set()
    correos_usados: set[str] = set()
    ids_fiscales_usados: set[str] = set()

    # 1. PRODUCTOS (40 = 10 modelos x 4 presentaciones)
    productos: list[list[object]] = []
    for prefijo, modelo, tipo, costo_min, costo_max in MODELOS_PRODUCTO:
        for pres in range(1, 5):
            clave = f"{prefijo}-{pres:02d}"
            costo = round(rng.uniform(costo_min, costo_max), 2)
            margen = rng.uniform(1.22, 1.48)
            precio = round(costo * margen, 2)
            prov_maq = rng.choice(PROV_MAQUINARIA) if tipo == "OMNIGOLD" else None
            prov_trf = rng.choice(PROV_TRANSFORMADOR) if tipo == "HYVOLT" else None
            prov_trn = rng.choice(PROV_TRANSPORTE) if tipo == "HYPRENE" else None
            productos.append([clave, modelo, costo, precio, tipo, prov_maq, prov_trf, prov_trn])

    # 2. CLIENTES (80: 60 NACIONAL, 20 EXPORTACION)
    clientes: list[list[object]] = []
    cliente_meta: dict[int, dict[str, object]] = {}
    nombres_usados: set[str] = set()

    for idx in range(80):
        num = 1001 + idx
        es_nacional = idx < 60
        while True:
            base = f"{rng.choice(PREFIJOS_EMPRESA)} {rng.choice(NOMBRES_EMPRESA)}"
            if base not in nombres_usados:
                nombres_usados.add(base)
                break
        if es_nacional:
            ciudad, estado, pais, lada = UBICACIONES_MX[idx % len(UBICACIONES_MX)]
            razon = f"{base} {rng.choice(SUFIJOS_MX)}"
            dominio = f"{_slug(base)}.com.mx"
            correo = f"{rng.choice(['ventas', 'compras', 'pedidos', 'contacto'])}@{dominio}"
            tel = _generar_telefono(rng, "52", lada)
            rfc = _generar_rfc(rng, rfcs_usados)
            regimen = rng.choice(REGIMENES)
            clientes.append([num, razon, correo, tel, "NACIONAL", rfc, regimen, estado, None, None])
            cliente_meta[num] = {"tipo": "NACIONAL", "ubicacion": (ciudad, estado, pais, "52", lada)}
        else:
            ciudad, estado, pais, c_pais, pref_id = UBICACIONES_EXT[(idx - 60) % len(UBICACIONES_EXT)]
            razon = f"{base} {rng.choice(SUFIJOS_EXT)}"
            dominio = f"{_slug(base)}.{rng.choice(['com', 'net', 'co'])}"
            correo = f"{rng.choice(['ventas', 'abastecimiento', 'imports', 'orders'])}@{dominio}"
            tel = _generar_telefono(rng, c_pais)
            while True:
                id_fiscal = f"{pref_id}-{rng.randint(10000000, 99999999)}"
                if id_fiscal not in ids_fiscales_usados:
                    ids_fiscales_usados.add(id_fiscal)
                    break
            clientes.append([num, razon, correo, tel, "EXPORTACION", None, None, None, id_fiscal, pais])
            cliente_meta[num] = {"tipo": "EXPORTACION", "ubicacion": (ciudad, estado, pais, c_pais, None)}
        correos_usados.add(correo)

    # 3. TRANSPORTISTAS (30: 20 nacional, 4 ambos, 6 internacional -> 24 nac, 10 int)
    transportistas: list[list[object]] = []
    tr_nacionales: list[str] = []
    tr_internacionales: list[str] = []
    pref_tr = ["Logística", "Express", "Distribución", "Traslados", "Carga", "Fletes"]
    nom_tr = [
        "Unidos", "Peninsular", "Rápidos", "Central", "del Pacífico", "del Norte",
        "Metropolitana", "Andina", "Continental", "Azteca", "Bajío", "Golfo",
        "Frontera", "Global", "Intermodal", "Sureste", "Occidente", "Sierra",
        "Pacífica", "Maya", "Bravo", "Tamaulipeca", "Industrial", "Nacional",
        "Alianza", "Órbita", "Vértice", "Cumbre", "Horizonte", "Titan",
    ]
    null_tel_indices = set(rng.sample(range(30), 5))
    null_email_idx = rng.randrange(30)

    for idx in range(30):
        clave = f"TR{idx + 1:03d}"
        if idx < 20:
            es_nac, es_int = 1, 0
        elif idx < 24:
            es_nac, es_int = 1, 1
        else:
            es_nac, es_int = 0, 1
        if es_nac:
            tr_nacionales.append(clave)
        if es_int:
            tr_internacionales.append(clave)

        nombre = f"{pref_tr[idx % len(pref_tr)]} {nom_tr[idx]} {'Intl.' if (es_int and not es_nac) else 'S.A. de C.V.'}"
        tel = None if idx in null_tel_indices else _generar_telefono(rng, "52")
        email = None if idx == null_email_idx else f"atencion@{_slug(pref_tr[idx % len(pref_tr)] + nom_tr[idx])}.com.mx"
        rfc = _generar_rfc(rng, rfcs_usados) if es_nac else None
        cod_aduana = f"{rng.choice(PREFIJOS_ADUANA)}-{rng.randint(1000, 9999)}" if es_int else None
        agencia = rng.choice(AGENCIAS_ADUANALES) if es_int else None
        transportistas.append([clave, nombre, tel, email, es_nac, es_int, rfc, cod_aduana, agencia])

    # 4. SUCURSALES (100: 1 S01 por cliente + 20 extra -> 85 con teléfono, 15 NULL)
    sucursales: list[list[object]] = []
    sucursales_por_cliente: dict[int, list[str]] = {c[0]: [] for c in clientes}
    extra_clientes = [1004, 1008, 1014, 1019, 1026, 1031, 1037, 1049, 1052, 1065]  # 10 clientes x 2 extras = 20
    pares_sucursal: list[tuple[int, str]] = [(1001 + i, "S01") for i in range(80)]
    for cid in extra_clientes:
        pares_sucursal.append((cid, "S02"))
        pares_sucursal.append((cid, "S03"))
    pares_sucursal.sort()
    null_suc_tel = set(rng.sample(range(100), 15))

    for idx, (cid, csuc) in enumerate(pares_sucursal):
        meta = cliente_meta[cid]
        ciudad, estado, pais, c_pais, lada = meta["ubicacion"]  # type: ignore[misc]
        if csuc != "S01" and meta["tipo"] == "NACIONAL":
            ciudad, estado, pais, lada = rng.choice(UBICACIONES_MX)
            c_pais = "52"
        planta = f"{rng.choice(TIPOS_PLANTA)} {ciudad} {rng.choice(['I', 'II', 'Norte', 'Sur'])}"
        tel = None if idx in null_suc_tel else _generar_telefono(rng, c_pais, lada)
        calle = rng.choice(CALLES)
        numero = f"{rng.randint(100, 9999)}{rng.choice(['', 'A', 'B', '-2'])}"
        cp = f"{rng.randint(1000, 99999):05d}"
        sucursales.append([cid, csuc, planta, tel, calle, numero, ciudad, estado, pais, cp])
        sucursales_por_cliente[cid].append(csuc)

    # 5. PEDIDOS (500: 444 ENTREGADO, 41 CANCELADO, 8 ENVIADO, 7 EN PROCESO; 456 activos, 44 inactivos)
    habiles = _dias_habiles(dt.date(2025, 1, 2), dt.date(2026, 10, 29))
    fechas_pedidos = sorted(rng.choice(habiles) for _ in range(500))

    # Distribución realista: clientes frecuentes concentran más pedidos
    pesos_clientes = [6.0 if i < 15 else (2.5 if i < 40 else 1.0) for i in range(80)]
    ids_clientes = [1001 + i for i in range(80)]

    estatus_lista = (["ENTREGADO"] * 444) + (["CANCELADO"] * 41)
    rng.shuffle(estatus_lista)
    # Los últimos 15 pedidos son recientes (8 ENVIADO + 7 EN PROCESO)
    estatus_recientes = (["ENVIADO"] * 8) + (["EN PROCESO"] * 7)
    rng.shuffle(estatus_recientes)
    estatus_final = estatus_lista[:485] + estatus_recientes
    # Asegurar exactitud: 444 ENTREGADO, 41 CANCELADO, 8 ENVIADO, 7 EN PROCESO
    estatus_final = (["ENTREGADO"] * 444) + (["CANCELADO"] * 41)
    rng.shuffle(estatus_final)
    estatus_final.extend(estatus_recientes)

    indices_entregados = [i for i, e in enumerate(estatus_final) if e == "ENTREGADO"]
    entregados_inactivos = set(rng.sample(indices_entregados, 3))

    pedidos: list[list[object]] = []
    pedido_info: list[tuple[int, int, str, dt.date]] = []
    for idx in range(500):
        folio = 100001 + idx
        cid = rng.choices(ids_clientes, weights=pesos_clientes, k=1)[0]
        estatus = estatus_final[idx]
        fecha = fechas_pedidos[idx]
        activo = 0 if (estatus == "CANCELADO" or idx in entregados_inactivos) else 1
        pedidos.append([folio, cid, estatus, fecha.day, fecha.month, fecha.year, activo])
        pedido_info.append((folio, cid, estatus, fecha))

    # 6. DETALLES (1,500 renglones: 1 a 8 por pedido, suma exacta = 1,500)
    conteos_det = [1] * 500
    restantes = 1500 - 500
    while restantes > 0:
        i = rng.randrange(500)
        if conteos_det[i] < 8:
            conteos_det[i] += 1
            restantes -= 1

    detalles: list[list[object]] = []
    descuento_cliente = {cid: rng.uniform(0.02, 0.12) for cid in ids_clientes}
    for idx, (folio, cid, _, _) in enumerate(pedido_info):
        n_det = conteos_det[idx]
        seleccion = rng.sample(productos, n_det)
        for parcial, prod in enumerate(seleccion, start=1):
            clave_prod = prod[0]
            costo_cat = float(prod[2])  # type: ignore[arg-type]
            precio_cat = float(prod[3])  # type: ignore[arg-type]
            costo_prod = round(costo_cat * rng.uniform(0.96, 1.04), 2)
            precio_desc = round(precio_cat * (1.0 - descuento_cliente[cid]), 2)
            precio_aplicado = max(precio_desc, round(costo_prod * 1.05, 2))
            cantidad = rng.randint(5, 220)
            detalles.append([folio, parcial, clave_prod, costo_prod, precio_aplicado, cantidad])

    # 7. ENVÍOS (452: uno por cada pedido ENVIADO o ENTREGADO)
    envios: list[list[object]] = []
    guias_usadas: set[str] = set()
    fecha_tope = dt.date(2026, 11, 2)
    for folio, cid, estatus, fecha_ped in pedido_info:
        if estatus not in ("ENTREGADO", "ENVIADO"):
            continue
        while True:
            guia = f"GU{rng.randint(100000000000, 999999999999)}"
            if guia not in guias_usadas:
                guias_usadas.add(guia)
                break
        es_nac = cliente_meta[cid]["tipo"] == "NACIONAL"
        clave_tr = rng.choice(tr_nacionales if es_nac else tr_internacionales)
        clave_suc = rng.choice(sucursales_por_cliente[cid])
        costo_flete = round(rng.uniform(150.0, 12500.0), 2)
        max_delta = max(1, min(14, (fecha_tope - fecha_ped).days))
        fecha_env = fecha_ped + dt.timedelta(days=rng.randint(1, max_delta))
        envios.append([guia, folio, clave_tr, cid, clave_suc, costo_flete, fecha_env.day, fecha_env.month, fecha_env.year])

    notas = [
        ["Base de datos sintética regenerada mediante scripts/generar-datos-sinteticos.py (semilla reproducible)."],
        ["Volumen: 80 clientes, 100 sucursales, 30 transportistas, 40 productos (10 modelos x 4 presentaciones), 500 pedidos, 1,500 detalles y 452 envíos (2,702 registros)."],
        ["Distribución realista: pocos clientes concentran más pedidos y cada pedido agrupa entre 1 y 8 productos distintos."],
        ["producto: claveProducto es VARCHAR(10) (ej. HV2-01) y se incluye modeloProducto con los 10 modelos del catálogo."],
        ["producto: tipoProducto cumple CHECK (OMNIGOLD, HYVOLT, HYPRENE) con HYGOLD asignado a OMNIGOLD."],
        ["producto: solo se llena el proveedor de la línea correspondiente (provMaquinaria, provTransformador o provTransporte)."],
        ["cliente: 60 NACIONAL (con RFC, regimenFiscal y estadoOrigen) y 20 EXPORTACION (con idFiscalGlobal y paisReceptor)."],
        ["transportista: 24 nacionales y 10 internacionales (4 duales); RFC obligatorio si esNacional, aduana obligatoria si esInternacional."],
        ["pedido: 444 ENTREGADO, 41 CANCELADO, 8 ENVIADO y 7 EN PROCESO en días hábiles entre 2025-01-02 y 2026-10-29."],
        ["pedido.activo: 456 activos y 44 inactivos (41 cancelados más 3 entregados con borrado lógico)."],
        ["detalle y envio: precioAplicado > costoProduccion; cada envío apunta al mismo cliente y a una fecha posterior al pedido (<= 2026-11-02)."],
        ["Teléfonos, CP y claves se guardan como texto para conservar '+' y ceros iniciales."],
    ]

    return {
        "cliente": (
            ["numeroCliente", "razonSocial", "correoCliente", "telefonoCliente",
             "tipoCliente", "RFC", "regimenFiscal", "estadoOrigen",
             "idFiscalGlobal", "paisReceptor"],
            clientes,
        ),
        "transportista": (
            ["claveTransportista", "nombreEmpresa", "telefonoAtencion", "email",
             "esNacional", "esInternacional", "RFC", "codigoAduanal", "agenciaAduanal"],
            transportistas,
        ),
        "producto": (
            ["claveProducto", "modeloProducto", "costoUnitarioUSD", "precioUnitarioUSD",
             "tipoProducto", "provMaquinaria", "provTransformador", "provTransporte"],
            productos,
        ),
        "sucursal": (
            ["numeroCliente", "claveSucursal", "nombrePlanta", "telefonoEncargado",
             "calle", "numero", "ciudad", "estado", "pais", "CP"],
            sucursales,
        ),
        "pedido": (
            ["folio", "numeroCliente", "estatus", "dia", "mes", "anio", "activo"],
            pedidos,
        ),
        "detalle": (
            ["folio", "claveParcial", "claveProducto", "costoProduccion",
             "precioAplicado", "cantidad"],
            detalles,
        ),
        "envio": (
            ["numeroGuia", "folio", "claveTransportista", "numeroCliente",
             "claveSucursal", "costoFlete", "dia", "mes", "anio"],
            envios,
        ),
        "Notas": (["Notas"], notas),
    }


def _col_letra(idx: int) -> str:
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res


def _escribir_xlsx_stdlib(ruta: Path, hojas: dict[str, tuple[list[str], list[list[object]]]]) -> None:
    """Escribe un XLSX estándar (OOXML) usando solo la biblioteca estándar de Python."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    nombres = list(hojas.keys())

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
    ]
    for i in range(1, len(nombres) + 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    rels_root = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    wb_sheets = []
    wb_rels = []
    for i, nombre in enumerate(nombres, start=1):
        wb_sheets.append(f'<sheet name="{escape(nombre)}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{i}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{i}.xml"/>'
        )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets>{"".join(wb_sheets)}</sheets></workbook>'
    )
    wb_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'{"".join(wb_rels)}</Relationships>'
    )

    with zipfile.ZipFile(ruta, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", rels_root)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels_xml)

        for i, nombre in enumerate(nombres, start=1):
            encabezados, filas = hojas[nombre]
            xml_rows = []
            todas = [encabezados, *filas]
            for r_idx, fila in enumerate(todas, start=1):
                celdas = []
                for c_idx, val in enumerate(fila, start=1):
                    ref = f"{_col_letra(c_idx)}{r_idx}"
                    if val is None or val == "":
                        celdas.append(f'<c r="{ref}" t="inlineStr"><is><t></t></is></c>')
                    elif isinstance(val, (int, float)) and not isinstance(val, bool) and r_idx > 1:
                        celdas.append(f'<c r="{ref}"><v>{val}</v></c>')
                    else:
                        celdas.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>')
                xml_rows.append(f'<row r="{r_idx}">{"".join(celdas)}</row>')

            sheet_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f'<sheetData>{"".join(xml_rows)}</sheetData></worksheet>'
            )
            zf.writestr(f"xl/worksheets/sheet{i}.xml", sheet_xml)


def escribir_xlsx(ruta: Path, hojas: dict[str, tuple[list[str], list[list[object]]]]) -> str:
    try:
        from openpyxl import Workbook  # type: ignore[import-not-found]
        wb = Workbook()
        primera = True
        for nombre, (encabezados, filas) in hojas.items():
            ws = wb.active if primera else wb.create_sheet(title=nombre)
            ws.title = nombre
            primera = False
            ws.append(encabezados)
            for fila in filas:
                ws.append(fila)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        wb.save(ruta)
        return "openpyxl"
    except ImportError:
        _escribir_xlsx_stdlib(ruta, hojas)
        return "stdlib-ooxml"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Regenera de forma determinista el XLSX sintético del proyecto ERGON."
    )
    parser.add_argument("--seed", type=int, default=2026, help="Semilla aleatoria (por defecto: 2026).")
    parser.add_argument("--salida", type=Path, default=DEFAULT_OUT, help="Ruta de salida del archivo XLSX.")
    parser.add_argument(
        "--sobrescribir",
        action="store_true",
        help="Sobrescribe datos/base_datos_pedidos2.xlsx directamente.",
    )
    args = parser.parse_args()

    destino = CANONICAL_OUT if args.sobrescribir else args.salida
    hojas = generar_tablas(seed=args.seed)
    motor = escribir_xlsx(destino, hojas)

    total = sum(len(filas) for nombre, (_, filas) in hojas.items() if nombre != "Notas")
    print(f"Archivo sintético generado ({motor}) en: {destino}")
    print(f"Semilla: {args.seed} | Total de registros relacionales: {total}")
    for nombre, (_, filas) in hojas.items():
        print(f"  - {nombre:<14}: {len(filas):>5} filas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

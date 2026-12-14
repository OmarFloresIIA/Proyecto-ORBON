#!/usr/bin/env python3
"""Genera los dos videos Full HD (1920x1080) del Portafolio ORBON (3BV1, ESCOM-IPN):
  1) 01-video-proyecto-propio-orbon.mp4
  2) 02-video-proyecto-asignado-ijcopi.mp4

Usa capturas y diagramas reales del portafolio + narracion neural en espanol de Mexico (edge-tts)
+ compilacion H.264/AAC con ffmpeg (via imageio-ffmpeg).
"""
from __future__ import annotations

import asyncio
import shutil
import subprocess
import textwrap
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]  # Proyecto-ORBON/
PORTAFOLIO = ROOT / "portafolio-entrega" / "proyectos" / "3BV1" / "ORBON"
PROPIO_IMG = PORTAFOLIO / "propio" / "docs" / "img"
ASIG_IMG = PORTAFOLIO / "principal" / "docs" / "img"

OUT_DIR = ROOT / "portafolio-entrega" / "videos"
TMP_DIR = ROOT / "portafolio-entrega" / "video-scripts" / "_tmp"

W, H = 1920, 1080
C_BLACK = (17, 17, 17)
C_DARK = (30, 32, 36)
C_YELLOW = (240, 200, 8)
C_BG = (246, 247, 249)
C_WHITE = (255, 255, 255)
C_BORDER = (212, 216, 224)
C_TEXT = (24, 24, 27)
C_MUTED = (90, 96, 108)
C_GREEN = (20, 108, 46)
C_GREEN_BG = (235, 251, 238)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
        ]
    )
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render_svg_to_png(svg_path: Path, png_out: Path) -> Path:
    """Convierte el diagrama SVG de arquitectura a PNG nítido usando Edge headless."""
    if png_out.is_file():
        return png_out
    edge_paths = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    edge = next((p for p in edge_paths if p.is_file()), None)
    if edge is None:
        raise RuntimeError("No se encontró Microsoft Edge para rasterizar el SVG.")

    html_tmp = TMP_DIR / "render_svg.html"
    svg_uri = svg_path.resolve().as_uri()
    html_tmp.write_text(
        f"""<!DOCTYPE html>
<html><body style="margin:0;padding:0;background:#F6F7F9;overflow:hidden;">
<img src="{svg_uri}" style="width:1600px;height:850px;display:block;object-fit:contain;">
</body></html>""",
        encoding="utf-8",
    )
    subprocess.run(
        [
            str(edge),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--screenshot={png_out.resolve()}",
            "--window-size=1600,850",
            html_tmp.resolve().as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return png_out


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    x: int,
    y: int,
    max_width: int,
    fill: tuple[int, int, int],
    line_gap: int = 8,
) -> int:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((x, y), line, font=font)
        y = bbox[3] + line_gap
    return y


def paste_fit(canvas: Image.Image, img_path: Path, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    with Image.open(img_path) as im:
        im = im.convert("RGB")
        iw, ih = im.size
        scale = min(bw / iw, bh / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        ox = x0 + (bw - nw) // 2
        oy = y0 + (bh - nh) // 2
        canvas.paste(resized, (ox, oy))


def draw_header_footer(
    img: Image.Image,
    badge: str,
    title: str,
    caption: str,
    idx: int,
    total: int,
    project_tag: str,
) -> None:
    d = ImageDraw.Draw(img)
    # Header
    d.rectangle([0, 0, W, 102], fill=C_BLACK)
    d.rectangle([0, 102, W, 108], fill=C_YELLOW)

    f_badge = load_font(20, bold=True)
    f_title = load_font(34, bold=True)
    f_tag = load_font(20, bold=True)

    # Pill badge
    b_box = d.textbbox((0, 0), badge, font=f_badge)
    pw = (b_box[2] - b_box[0]) + 32
    d.rounded_rectangle([40, 28, 40 + pw, 72], radius=22, fill=C_YELLOW)
    d.text((56, 36), badge, font=f_badge, fill=C_BLACK)

    d.text((40 + pw + 24, 29), title, font=f_title, fill=C_WHITE)

    right_txt = f"{project_tag}  |  {idx:02d} / {total:02d}"
    rb = d.textbbox((0, 0), right_txt, font=f_tag)
    d.text((W - 44 - (rb[2] - rb[0]), 38), right_txt, font=f_tag, fill=C_YELLOW)

    # Footer
    d.rectangle([0, H - 68, W, H], fill=C_BLACK)
    # Progress bar
    prog_w = int((W * idx) / total)
    d.rectangle([0, H - 68, prog_w, H - 62], fill=C_YELLOW)
    f_cap = load_font(22, bold=False)
    d.text((44, H - 48), caption, font=f_cap, fill=(225, 228, 234))


def render_slide(slide: dict, idx: int, total: int, project_tag: str, out_png: Path) -> Path:
    layout = slide["layout"]
    img = Image.new("RGB", (W, H), C_BG)
    d = ImageDraw.Draw(img)

    if layout == "cover":
        img.paste(C_BLACK, [0, 0, W, H])
        d.rectangle([0, 0, 24, H], fill=C_YELLOW)
        d.rectangle([0, H - 14, W, H], fill=C_YELLOW)

        f_kicker = load_font(28, bold=True)
        f_h1 = load_font(62, bold=True)
        f_sub = load_font(32, bold=False)
        f_meta = load_font(26, bold=True)
        f_item = load_font(26, bold=False)

        d.rounded_rectangle([110, 110, 740, 166], radius=28, fill=(38, 38, 40), outline=C_YELLOW, width=2)
        d.text((140, 121), slide["badge"], font=f_kicker, fill=C_YELLOW)

        y = draw_wrapped(d, slide["title"], f_h1, 110, 210, 1680, C_WHITE, line_gap=14)
        y = draw_wrapped(d, slide["subtitle"], f_sub, 110, y + 24, 1620, (212, 216, 224), line_gap=12)

        # Bullets / Highlights cards
        y_card = max(y + 54, 570)
        bullets = slide.get("bullets", [])
        if bullets:
            d.rounded_rectangle([110, y_card, 1810, y_card + 245], radius=16, fill=C_DARK, outline=(68, 72, 80), width=2)
            by = y_card + 28
            for b in bullets:
                d.ellipse([142, by + 11, 156, by + 25], fill=C_YELLOW)
                by = draw_wrapped(d, b, f_item, 176, by, 1590, C_WHITE, line_gap=12) + 8

        d.text((110, H - 95), slide["caption"], font=f_meta, fill=C_YELLOW)
        img.save(out_png)
        return out_png

    draw_header_footer(img, slide["badge"], slide["title"], slide["caption"], idx, total, project_tag)

    img_path = slide["image"]
    if img_path.suffix.lower() == ".svg":
        img_path = render_svg_to_png(img_path, TMP_DIR / (img_path.stem + ".png"))

    if layout == "wide":
        # Giant image card on top, dark summary bar below (generous height, zero overflow)
        d.rounded_rectangle([36, 122, W - 36, 840], radius=12, fill=C_WHITE, outline=C_BORDER, width=2)
        paste_fit(img, img_path, (52, 134, W - 52, 828))

        d.rounded_rectangle([36, 852, W - 36, H - 80], radius=12, fill=C_DARK, outline=C_YELLOW, width=2)
        f_bul = load_font(20, bold=False)
        f_pill = load_font(19, bold=True)

        pill = slide.get("highlight", "")
        text_y = 866
        if pill:
            pb = d.textbbox((0, 0), pill, font=f_pill)
            pw = (pb[2] - pb[0]) + 28
            d.rounded_rectangle([54, 864, 54 + pw, 898], radius=8, fill=C_YELLOW)
            d.text((68, 869), pill, font=f_pill, fill=C_BLACK)
            text_y = 908

        summary_line = "   •   ".join(slide.get("bullets", []))
        draw_wrapped(d, summary_line, f_bul, 56, text_y, W - 112, C_WHITE, line_gap=6)

    else:  # "side": image left + key points right
        d.rounded_rectangle([36, 128, 1368, H - 86], radius=12, fill=C_WHITE, outline=C_BORDER, width=2)
        paste_fit(img, img_path, (52, 144, 1352, H - 102))

        d.rounded_rectangle([1392, 128, W - 36, H - 86], radius=12, fill=C_WHITE, outline=C_BORDER, width=2)
        d.rectangle([1392, 128, W - 36, 136], fill=C_YELLOW)

        f_sec = load_font(25, bold=True)
        f_pill = load_font(21, bold=True)
        f_bul = load_font(23, bold=False)

        y = 158
        pill = slide.get("highlight", "")
        if pill:
            d.rounded_rectangle([1418, y, W - 62, y + 48], radius=10, fill=C_GREEN_BG, outline=C_GREEN, width=2)
            d.text((1436, y + 10), pill, font=f_pill, fill=C_GREEN)
            y += 72

        d.text((1418, y), slide.get("panel_title", "Puntos clave"), font=f_sec, fill=C_BLACK)
        y += 46
        d.line([(1418, y), (W - 62, y)], fill=C_BORDER, width=2)
        y += 22

        for b in slide.get("bullets", []):
            d.ellipse([1422, y + 10, 1434, y + 22], fill=C_YELLOW, outline=C_BLACK, width=1)
            y = draw_wrapped(d, b, f_bul, 1448, y, W - 64 - 1448, C_TEXT, line_gap=8) + 18

    img.save(out_png)
    return out_png


async def synthesize_audio(text: str, voice: str, out_mp3: Path) -> None:
    if out_mp3.is_file() and out_mp3.stat().st_size > 1000:
        return
    for intento in range(1, 6):
        try:
            comm = edge_tts.Communicate(text=text, voice=voice, rate="+5%")
            await comm.save(str(out_mp3))
            return
        except Exception as exc:
            if intento == 5:
                raise
            wait_s = intento * 3
            print(f"  [retry {intento}/5] Error de red TTS ({exc}), reintentando en {wait_s}s...")
            await asyncio.sleep(wait_s)


def get_audio_duration(ffmpeg_exe: str, mp3_path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(mp3_path)],
        capture_output=True,
        text=True,
    )
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            t_str = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = t_str.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 8.0


def build_video(name: str, project_tag: str, voice: str, slides: list[dict]) -> Path:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    work_dir = TMP_DIR / name
    work_dir.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    segments: list[Path] = []
    total = len(slides)

    for i, slide in enumerate(slides, 1):
        png_path = work_dir / f"slide_{i:02d}.png"
        mp3_path = work_dir / f"audio_{i:02d}.mp3"
        seg_path = work_dir / f"seg_{i:02d}.mp4"

        render_slide(slide, i, total, project_tag, png_path)
        asyncio.run(synthesize_audio(slide["narration"], voice, mp3_path))
        dur = get_audio_duration(ffmpeg_exe, mp3_path) + 0.65

        if not (seg_path.is_file() and seg_path.stat().st_size > 10000):
            subprocess.run(
                [
                    ffmpeg_exe,
                    "-y",
                    "-loop", "1",
                    "-i", str(png_path),
                    "-i", str(mp3_path),
                    "-t", f"{dur:.2f}",
                    "-c:v", "libx264",
                    "-tune", "stillimage",
                    "-r", "30",
                    "-pix_fmt", "yuv420p",
                    "-c:a", "aac",
                    "-b:a", "192k",
                    "-ar", "44100",
                    "-ac", "2",
                    "-af", "apad",
                    "-shortest",
                    str(seg_path),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        segments.append(seg_path)
        print(f"[{name}] Escena {i:02d}/{total:02d} lista ({dur:.1f}s) -> {slide['title']}")

    concat_list = work_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in segments),
        encoding="utf-8",
    )

    out_mp4 = OUT_DIR / f"{name}.mp4"
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list),
            "-c:v", "copy",
            "-c:a", "copy",
            "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    total_dur = get_audio_duration(ffmpeg_exe, out_mp4)
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"==> VIDEO FINAL LISTO: {out_mp4} ({total_dur/60:.2f} min, {size_mb:.2f} MB)\n")
    return out_mp4


SLIDES_ORBON = [
    {
        "layout": "cover",
        "badge": "IPN · ESCOM · BASES DE DATOS · GRUPO 3BV1",
        "title": "Proyecto Propio: ORBON — Base de Datos de Ventas Industriales (ERGON)",
        "subtitle": "Evolución completa de los 3 parciales: del diseño conceptual ER/EER hasta un esquema normalizado en 3FN/BCNF con aplicación web pública conectada a PostgreSQL 17.",
        "bullets": [
            "Integrantes: Brenda Roa Venegas (@oatbrend) y Omar Flores Olivares (@OmarFloresIIA).",
            "Dominio: Ventas B2B y logística de envíos de aceites industriales (OMNIGOLD, HYVOLT y HYPRENE).",
            "Tecnología: PostgreSQL 17 en Docker, API REST en Python/Flask 3.1.0, túnel ngrok y GitHub Pages.",
        ],
        "caption": "Portafolio Final 2027-1  ·  https://omarfloresiia.github.io/Proyecto-ORBON/",
        "narration": (
            "Hola, somos Brenda Roa Venegas y Omar Flores Olivares, del grupo 3 B V 1 de la Escuela Superior de Cómputo del Instituto Politécnico Nacional. "
            "En este video presentamos nuestro proyecto propio de Bases de Datos: ORBON, un sistema relacional y plataforma web para la gestión de ventas industriales de la empresa Ergon. "
            "A lo largo de los tres parciales resolvimos un problema concreto: Ergon comercializa aceites especializados en tres líneas, Omnigold, Hyvolt y Hyprene, "
            "pero no contaba con una base de datos centralizada para registrar pedidos B2B, clientes nacionales y de exportación, sucursales y envíos, lo que impedía calcular márgenes de utilidad en dólares y rastrear entregas. "
            "Nuestro sistema atiende a las áreas comercial, logística y financiera."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 1",
        "title": "Modelo Entidad–Relación (ER) Inicial",
        "image": PROPIO_IMG / "parcial-1" / "01-er.png",
        "highlight": "4 entidades base · Ventas B2B",
        "panel_title": "Diseño conceptual inicial",
        "bullets": [
            "Entidades iniciales: Producto, Cliente, Venta y Detalle de Venta.",
            "Permitió formalizar claves primarias, precios aplicados, costos unitarios y subtotales en dólares.",
            "Sirvió de punto de partida antes de incorporar sucursales, logística de envíos y especializaciones.",
        ],
        "caption": "Parcial 1 — Captura 1/4: Diagrama ER inicial (Diagrama-ER-E5.drawio.png).",
        "narration": (
            "En el primer parcial partimos del modelo Entidad-Relación inicial. "
            "Aquí definimos el núcleo transaccional de ventas B2B con cuatro entidades: Cliente, Producto, Venta y Detalle de Venta, "
            "estableciendo los precios aplicados, costos de producción y cálculo de utilidad en dólares."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 1",
        "title": "Modelo Entidad–Relación Extendido (EER)",
        "image": PROPIO_IMG / "parcial-1" / "02-eer.png",
        "highlight": "2 débiles · 1 ternaria · 3 jerarquías",
        "panel_title": "Requisitos ampliados del dominio",
        "bullets": [
            "Entidades débiles por identificación: Sucursal (depende de Cliente) y Detalle (depende de Pedido).",
            "Relación ternaria Envío: vincula Pedido, Transportista y Sucursal con guía y costo de flete.",
            "3 jerarquías: Cliente (disjunta/total), Producto (disjunta/total) y Transportista (solapada/total).",
        ],
        "caption": "Parcial 1 — Captura 2/4: Diagrama EER en notación Chen (eer-chen.png).",
        "narration": (
            "Al ampliar los requisitos de negocio construimos el modelo Entidad-Relación Extendido. "
            "Incorporamos dos entidades débiles por identificación: Sucursal, que depende de Cliente, y Detalle, que depende de Pedido. "
            "También modelamos la relación ternaria Envío entre Pedido, Transportista y Sucursal, y tres jerarquías de especialización: "
            "Cliente nacional y de exportación, que es disjunta y total; Producto en sus tres líneas, también disjunta y total; "
            "y Transportista nacional e internacional, que es solapada y total porque un transportista internacional también puede operar dentro del país."
        ),
    },
    {
        "layout": "wide",
        "badge": "PARCIAL 1 · 3",
        "title": "Modelo Relacional Final (10 Tablas en 3FN y BCNF)",
        "image": PROPIO_IMG / "parcial-1" / "03-relacional.jpg",
        "highlight": "Alineado 1:1 con DDL (000 → 003)",
        "bullets": [
            "3 jerarquías mapeadas a tabla única con discriminador/banderas y restricciones CHECK en PostgreSQL",
            "Llaves foráneas compuestas en envío: (folio, numeroCliente) y (numeroCliente, claveSucursal)",
            "Normalizado a 3FN/BCNF separando modelo_producto, ciudad_ubicacion y estado_ubicacion",
        ],
        "caption": "Parcial 1 y 3 — Modelo Relacional definitivo de 10 tablas exactamente igual al DDL ejecutado en PostgreSQL 17.",
        "narration": (
            "Este es el modelo relacional final corregido y alineado uno a uno con el DDL que ejecutamos en PostgreSQL 17. "
            "Las tres jerarquías del EER se implementaron mediante tabla única con discriminadores y restricciones CHECK que garantizan totalidad, disyunción o solapamiento directamente en el motor. "
            "En Envío reforzamos la integridad con llaves foráneas compuestas para impedir que un pedido se envíe a la sucursal de otro cliente. "
            "Además, en las prácticas seis a ocho eliminamos dependencias transitivas en Producto y Sucursal creando tres tablas catálogo: "
            "modelo_producto, ciudad_ubicacion y estado_ubicacion, alcanzando diez tablas en Tercera Forma Normal y Forma Normal de Boyce-Codd, "
            "respaldadas por dos mil setecientos dos registros cargados con COPY y trece consultas verificadas tanto en RelaX como en SQL."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 1",
        "title": "Landing Page Publicada en GitHub Pages",
        "image": PROPIO_IMG / "parcial-1" / "04-landing-publica.jpg",
        "highlight": "omarfloresiia.github.io/Proyecto-ORBON/",
        "panel_title": "Portada pública del proyecto",
        "bullets": [
            "Identifica claramente el proyecto ORBON, al equipo (3BV1) y el problema de ERGON.",
            "Ofrece acceso directo a los 4 diagramas legibles con visor ampliable.",
            "Enlaza al repositorio en GitHub, migraciones DDL (000 a 003) y documentación.",
        ],
        "caption": "Parcial 1 — Captura 4/4: Portada pública desplegada en GitHub Pages.",
        "narration": (
            "Publicamos la portada del proyecto en GitHub Pages, en omarfloresiia.github.io diagonal Proyecto guion ORBON. "
            "La página presenta el problema, a quién sirve el sistema, su alcance, acceso directo al repositorio y un visor interactivo con todos los diagramas legibles."
        ),
    },
    {
        "layout": "wide",
        "badge": "PARCIAL 2",
        "title": "Diagrama de Arquitectura y Despliegue Real",
        "image": PROPIO_IMG / "parcial-2" / "arquitectura.svg",
        "highlight": "Navegador → GitHub Pages → ngrok → Flask 3.1.0 → PostgreSQL 17",
        "bullets": [
            "SGBD aislado en red privada (Docker pg-ventas-expo, 127.0.0.1:5434 → 5432)",
            "API local en Python 3 + Flask 3.1.0 conectada como usuario_app con consultas parametrizadas (%s)",
            "Sin contraseñas ni cadenas de conexión expuestas al navegador",
        ],
        "caption": "Parcial 2 — Diagrama de arquitectura del despliegue real utilizado por el equipo.",
        "narration": (
            "Para el segundo parcial conectamos la página web con nuestra base de datos real siguiendo esta arquitectura. "
            "El navegador del usuario accede por HTTPS a GitHub Pages. Las peticiones JSON viajan hacia un túnel seguro de ngrok que reenvía el tráfico a nuestra API local en Python 3 con Flask 3.1.0, corriendo en el puerto 5001. "
            "La API se conecta al contenedor Docker pg-ventas-expo con PostgreSQL 17 en el puerto privado 5434, usando el rol de mínimo privilegio usuario_app, contraseñas en un archivo .env local fuera de Git y consultas cien por ciento parametrizadas para prevenir inyección SQL."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 2",
        "title": "Aplicación Pública Conectada en Tiempo Real",
        "image": PROPIO_IMG / "parcial-2" / "01-app-entrada.jpg",
        "highlight": "Estado: En línea · 83 / 500 / 452",
        "panel_title": "Conexión verificada desde Internet",
        "bullets": [
            "Indicador superior derecho en verde 'En línea' confirmando respuesta de /estado.",
            "KPIs en vivo consultados desde PostgreSQL: 83 clientes, 500 pedidos y 452 envíos.",
            "Acceso desde fuera de la red local apuntando a la URL pública de GitHub Pages.",
        ],
        "caption": "Parcial 2 — Captura 1/4: Pantalla inicial de la aplicación pública ya conectada al backend.",
        "narration": (
            "Al abrir la aplicación pública con el túnel activo, el indicador cambia a En línea y consulta en vivo los totales reales de PostgreSQL: "
            "ochenta y tres clientes registrados, quinientos pedidos y cuatrocientos cincuenta y dos envíos."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 2",
        "title": "Registro de Prueba Enviado desde la Web Pública",
        "image": PROPIO_IMG / "parcial-2" / "02-app-registro.png",
        "highlight": "Cliente #42 (elspd) · 83 → 84 clientes",
        "panel_title": "Flujo completo de inserción",
        "bullets": [
            "Se capturó el cliente de prueba #42 (elspd, tipo NACIONAL) con RFC, correo y régimen fiscal.",
            "Al enviar el formulario (POST /clientes), la API validó los dominios y restricciones CHECK.",
            "Confirmación verde inmediata y actualización automática del contador a 84 clientes.",
        ],
        "caption": "Parcial 2 — Captura 2/4: Registro completado del cliente de prueba #42 en la aplicación pública.",
        "narration": (
            "Probamos el flujo completo enviando el registro del cliente de prueba número cuarenta y dos desde el formulario público. "
            "La API insertó el registro en la tabla cliente, devolvió la confirmación verde y el contador en pantalla subió automáticamente de ochenta y tres a ochenta y cuatro."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 2",
        "title": "Conexión Backend–SGBD y Verificación con SELECT",
        "image": PROPIO_IMG / "parcial-2" / "04-select-registro.jpg",
        "highlight": "SELECT en pgAdmin → Clave #42 verificada",
        "panel_title": "Persistencia real en PostgreSQL 17",
        "bullets": [
            "El script iniciar.sh / iniciar.ps1 levanta pg-ventas-expo, verifica las 10 tablas e inicia Flask.",
            "En pgAdmin sobre ventas_industriales, el SELECT confirma exactamente el registro #42 (elspd).",
            "Coinciden clave primaria, razón social, correo, teléfono y tipo NACIONAL.",
        ],
        "caption": "Parcial 2 — Captura 4/4: Consulta SELECT en pgAdmin comprobando la persistencia del cliente #42.",
        "narration": (
            "Finalmente comprobamos la persistencia directamente en PostgreSQL con pgAdmin sobre la base ventas_industriales. "
            "La consulta SELECT devolvió exactamente la fila del cliente número cuarenta y dos con todos los datos enviados desde la web, confirmando el recorrido completo de extremo a extremo."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 3",
        "title": "Sistema Final: Seguimiento de Pedidos y Directorio",
        "image": PROPIO_IMG / "parcial-3" / "02-pedidos.jpg",
        "highlight": "500 pedidos · Filtros · Actualización PATCH",
        "panel_title": "Operación principal terminada",
        "bullets": [
            "Consulta en vivo de pedidos con fecha, cliente, estatus, guía de envío, transportista y total USD.",
            "Filtros combinados por texto y estatus, más modal de detalle con partidas y cambio de estatus.",
            "Directorio de clientes nacionales y de exportación con datos fiscales y enlace a sus pedidos.",
        ],
        "caption": "Parcial 3 — Operación principal de la versión final: Seguimiento de Pedidos y Envíos.",
        "narration": (
            "En la versión final del tercer parcial el sistema integra cuatro módulos completos: "
            "la portada con diagramas y scripts DDL, el seguimiento de pedidos y envíos con filtros, detalle de partidas y actualización de estatus en vivo, "
            "el directorio de clientes nacionales y de exportación, y el registro de nuevos clientes. "
            "Todo se reproduce en un solo comando con iniciar.ps1 en Windows o iniciar.sh en macOS. "
            "A continuación mostramos una breve demostración en vivo de la aplicación funcionando."
        ),
    },
]


SLIDES_ASIGNADO = [
    {
        "layout": "cover",
        "badge": "IPN · ESCOM · BASES DE DATOS · GRUPO 3BV1",
        "title": "Proyecto Asignado: Obra Pública Municipal (PublicMunicipalWorks_IJCOPI)",
        "subtitle": "Del almacén dimensional sintético al Lakehouse federal: análisis de artículos, álgebra relacional, normalización dimensional y dos mejoras implementadas y medidas.",
        "bullets": [
            "Equipo ORBON: Brenda Roa Venegas (@oatbrend) y Omar Flores Olivares (@OmarFloresIIA).",
            "Almacén asignado: Obra Pública Municipal — Data Warehouse en PostgreSQL + Lakehouse (Iceberg/DuckDB).",
            "Mejoras implementadas en el Parcial 3: Ajuste por inflación INPC en C1 (360f86a) y paginación segura en la API (df29e66).",
        ],
        "caption": "Fork con mejoras  ·  https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI",
        "narration": (
            "En este segundo video presentamos el trabajo realizado por el equipo ORBON, Brenda Roa Venegas y Omar Flores Olivares del grupo 3 B V 1, "
            "sobre el proyecto asignado: el almacén dimensional y lakehouse para el monitoreo de Obra Pública Municipal. "
            "Recorreremos los tres parciales, desde la lectura original y el levantamiento en Docker hasta las dos mejoras que implementamos y medimos en el tercer parcial."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 1",
        "title": "Lectura Original y Levantamiento Local en Docker",
        "image": ASIG_IMG / "parcial-1" / "03-carpeta-descargada.png",
        "highlight": "PublicMunicipalWorks_DWH · commit 7ecb6ea",
        "panel_title": "Punto de partida (Paper_37_1.pdf)",
        "bullets": [
            "Artículo original (González Casiano, Maldonado Mejía y Hurtado Avilés, 2026): caso Temascaltepec.",
            "Esquema en estrella en PostgreSQL: 2 tablas de hechos y 10 dimensiones (5 SCD Tipo 2).",
            "Semilla sintética inicial: 1,247 obras, 127.4 millones de pesos y 8,934 eventos de auditoría.",
            "Levantamos el contenedor en Docker y documentamos la correspondencia EER vs. DDL publicado.",
        ],
        "caption": "Parcial 1 — Levantamiento local del repositorio original en Docker Compose.",
        "narration": (
            "En el primer parcial clonamos el repositorio original PublicMunicipalWorks_DWH en la rama TestDefinitivo y estudiamos el artículo inicial. "
            "El sistema atiende la fragmentación de datos de obra pública en municipios como Temascaltepec, usando un esquema en estrella en PostgreSQL con dos tablas de hechos y diez dimensiones, cinco de ellas lentamente cambiantes tipo dos para preservar historial. "
            "Levantamos PostgreSQL y la semilla sintética en Docker y construimos la tabla de correspondencia entre el modelo EER y el esquema real."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 2",
        "title": "Manuscrito Extendido IJCOPI y Arquitectura Lakehouse",
        "image": ASIG_IMG / "parcial-2" / "01-articulo-actualizado.jpg",
        "highlight": "1,537,019 registros federales (2020–2025)",
        "panel_title": "Qué cambió respecto al Parcial 1",
        "bullets": [
            "De datos sintéticos locales a 9 archivos federales oficiales (SHCP, INEGI, CONEVAL) verificados con SHA-256.",
            "Nueva arquitectura Lakehouse: Bronce (SeaweedFS/S3), Plata (Apache Iceberg) y Oro (Parquet + DuckDB).",
            "C1 refinado por tipo de obra + regla C4: precisión 0.46 → 0.51 y recall 0.35 → 0.41.",
            "7 consultas pareadas: DuckDB más rápido en totales nacionales; PostgreSQL más rápido por municipio.",
        ],
        "caption": "Parcial 2 — Manuscrito actualizado Paper37_IJCOPI_v1_extendida.docx (Hurtado Avilés et al., 2026).",
        "narration": (
            "En el segundo parcial trabajamos sobre el manuscrito extendido para IJCOPI y su repositorio actualizado. "
            "El salto técnico fue pasar de datos sintéticos a nueve archivos oficiales de SHCP, INEGI y CONEVAL verificados con SHA-256, "
            "cargando un millón quinientos treinta y siete mil registros proyecto-año mediante un Lakehouse de capas Bronce, Plata y Oro con Apache Iceberg y DuckDB, sin alterar las treinta y cuatro tablas originales. "
            "Además, ambos integrantes creamos nuestros forks locales del repositorio actualizado."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 2",
        "title": "Modelo Relacional y Normalización de Dimensiones",
        "image": ASIG_IMG / "parcial-2" / "modelo-o-normalizacion.png",
        "highlight": "Esquema estrella · Desnormalización controlada",
        "panel_title": "Análisis de formas normales",
        "bullets": [
            "El esquema operacional separa catálogos e integridad referencial (en 3FN).",
            "Las dimensiones del Data Warehouse (dim_region, dim_obra) conservan dependencias transitivas de forma intencional.",
            "Esta desnormalización controlada evita múltiples JOINs en consultas OLAP y soporta versiones SCD Tipo 2.",
        ],
        "caption": "Parcial 2 — Esquema relacional y análisis de formas normales del almacén dimensional.",
        "narration": (
            "Analizamos las formas normales del almacén dimensional. Mientras las tablas operacionales siguen Tercera Forma Normal, "
            "en el esquema en estrella las dimensiones como dim_region y dim_obra conservan desnormalización controlada. "
            "Esta decisión es intencional en almacenes de datos porque reduce la cantidad de reuniones en consultas analíticas y permite guardar versiones históricas con dimensiones tipo dos."
        ),
    },
    {
        "layout": "side",
        "badge": "PARCIAL 2",
        "title": "Álgebra Relacional Ejecutada (Consultas 1 y 2)",
        "image": ASIG_IMG / "parcial-2" / "consulta-02.png",
        "highlight": "Operadores: γ, ⟕, ⋈, σ y π",
        "panel_title": "Consultas verificadas en PostgreSQL y RelaX",
        "bullets": [
            "Consulta 1 (γ): conteo de informes mensuales de avance por obra sobre public.informes.",
            "Consulta 2 (⟕ + σ + π + ⋈ + γ): participación ciudadana por región y año de convocatoria.",
            "Conserva propuestas con cero votos gracias a la reunión externa izquierda entre dim_propuesta y fact_eventos_auditoria.",
        ],
        "caption": "Parcial 2 — Ejecución real en obras_publicas de la Consulta 2 (Participación ciudadana por región).",
        "narration": (
            "Retomamos tres consultas clave del almacén y documentamos su pregunta, expresión en álgebra relacional, árbol de operadores, SQL equivalente y resultados reales en PostgreSQL. "
            "La primera aplica agrupación para contar informes por obra; la segunda, que vemos en pantalla, combina selección, proyección, reunión y reunión externa izquierda para calcular propuestas y votos por región sin perder las propuestas con cero votos."
        ),
    },
    {
        "layout": "wide",
        "badge": "PARCIAL 2",
        "title": "Álgebra Relacional Ejecutada (Consulta 3: Alertas de Auditoría)",
        "image": ASIG_IMG / "parcial-2" / "consulta-03.jpg",
        "highlight": "Esquema estrella: 3 reuniones (⋈) + σ + π",
        "bullets": [
            "Une fact_eventos_auditoria con dim_tiempo, dim_tipo_evento y dim_obra",
            "Filtra eventos que requieren atención inmediata o tienen nivel de importancia ≥ 8",
            "Proyecta fecha, código de evento, obra y monto del reporte de auditoría",
        ],
        "caption": "Parcial 2 — Ejecución real en obras_publicas de la Consulta 3 (Alertas críticas de auditoría).",
        "narration": (
            "La tercera consulta recorre el esquema en estrella uniendo fact_eventos_auditoria con las dimensiones de tiempo, tipo de evento y obra, "
            "filtrando mediante selección los eventos críticos que requieren atención o tienen nivel de importancia mayor o igual a ocho."
        ),
    },
    {
        "layout": "wide",
        "badge": "PARCIAL 3 · MEJORA 1",
        "title": "Mejora 1: Ajuste por Inflación (INPC INEGI) en el Criterio C1",
        "image": ASIG_IMG / "parcial-3" / "mejora-01.jpg",
        "highlight": "Commit 360f86a · 658 → 648 alertas (-15 falsos positivos en 2025)",
        "bullets": [
            "Nueva tabla warehouse.dim_inpc (INEGI 2020–2025, base julio 2018=100) y vista aditiva v_anomalias_c1_inpc",
            "Deflacta montos nominales a pesos constantes de 2025 antes de calcular |z-score| > 3 por tipo de obra",
            "Elimina 15 falsos positivos por inflación en 2025 (595→580) y revela 5 alertas reales en 2024 (63→68)",
        ],
        "caption": "Parcial 3 — Mejora 1 funcionando: catálogo INPC, comparativa por año y 15 obras reclasificadas (commit 360f86a).",
        "narration": (
            "Para el tercer parcial implementamos y medimos dos mejoras en nuestro fork del repositorio actualizado. "
            "La primera, en el commit 3 6 0 f 8 6 a, resuelve una limitación documentada en la sección 9.3 del artículo: el criterio de costo C1 mezclaba montos nominales de distintos años sin ajustar por inflación. "
            "Creamos el catálogo oficial del INPC del INEGI de 2020 a 2025 en warehouse.dim_inpc y la vista aditiva v_anomalias_c1_inpc que deflacta todos los montos a pesos constantes de 2025 sin tocar la vista original. "
            "Al comparar los veintinueve mil novecientos veintiocho registros antes y después, las alertas en 2025 bajaron de quinientas noventa y cinco a quinientas ochenta, eliminando quince falsos positivos provocados solo por la inflación, "
            "mientras que en 2024 surgieron cinco alertas reales que antes quedaban ocultas."
        ),
    },
    {
        "layout": "wide",
        "badge": "PARCIAL 3 · MEJORA 2",
        "title": "Mejora 2: Paginación Segura (limit / offset) en GET /api/public/obras",
        "image": ASIG_IMG / "parcial-3" / "mejora-02.jpg",
        "highlight": "Commit df29e66 · 773.73 ms → 47.91 ms (-93.8%) · -96.0% tamaño",
        "bullets": [
            "Antes: 1,247 filas de golpe (744.75 KB, 773.73 ms) · Después: 50 filas (29.72 KB, 47.91 ms)",
            "Consultas parametrizadas con metadatos pagination (total, limit, offset, has_more) y tope máximo 200",
            "Validación estricta anti-SQLi: limit=0 y limit=50;DROP TABLE obra devuelven 400 Bad Request",
        ],
        "caption": "Parcial 3 — Mejora 2 funcionando: tiempos, tamaños y rechazo 400 a intentos de inyección SQL (commit df29e66).",
        "narration": (
            "La segunda mejora, en el commit d f 2 9 e 6 6, atiende el cuello de botella señalado en la sección 7.2 del artículo: la ruta pública /api/public/obras devolvía las mil doscientas cuarenta y siete obras completas en cada petición, pesando setecientos cuarenta y cuatro kilobytes y tardando setecientos setenta y tres milisegundos. "
            "Implementamos paginación validada con limit y offset en backend/routes/public.py, consultas parametrizadas, tope de doscientos registros y metadatos de paginación retrocompatibles. "
            "En las mediciones reales, la respuesta bajó a cuarenta y siete punto noventa y un milisegundos, una reducción del noventa y tres punto ocho por ciento en latencia y del noventa y seis por ciento en tamaño de carga. "
            "Además, como se ve al final de la captura, entradas maliciosas como limit igual a cincuenta punto y coma DROP TABLE obra son rechazadas limpiamente con código 400 Bad Request."
        ),
    },
    {
        "layout": "cover",
        "badge": "CIERRE · PORTAFOLIO EQUIPO ORBON (3BV1)",
        "title": "Resultados Verificados y Reproducibles",
        "subtitle": "Ambos proyectos documentados de extremo a extremo, con evidencia comparable Antes vs. Después y listos en el repositorio grupal DB-Coursework-2027-1.",
        "bullets": [
            "Mejora 1 (commit 360f86a): INPC 2020–2025 integrado; -15 falsos positivos en 2025 y +5 alertas reales en 2024.",
            "Mejora 2 (commit df29e66): Paginación validada; ~16x más rápido (-93.8% latencia) y -96.0% payload.",
            "Todo reproducible con Docker Compose y verificable directamente en nuestro fork de GitHub.",
        ],
        "caption": "Brenda Roa Venegas · Omar Flores Olivares  |  IPN — ESCOM  |  Bases de Datos 2027-1",
        "narration": (
            "Con estas dos mejoras demostramos mejoras tangibles tanto en la precisión analítica del almacén como en el rendimiento y seguridad de la API pública, "
            "todo documentado con commits limpios y scripts reproducibles en Docker. "
            "A continuación mostramos la ejecución directa de las pruebas en terminal. Muchas gracias por su atención."
        ),
    },
]


def main() -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    build_video(
        name="01-video-proyecto-propio-orbon",
        project_tag="ORBON · PROYECTO PROPIO",
        voice="es-MX-JorgeNeural",
        slides=SLIDES_ORBON,
    )
    build_video(
        name="02-video-proyecto-asignado-ijcopi",
        project_tag="OBRA PÚBLICA · PROYECTO ASIGNADO",
        voice="es-MX-DaliaNeural",
        slides=SLIDES_ASIGNADO,
    )


if __name__ == "__main__":
    main()

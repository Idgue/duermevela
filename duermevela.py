import csv
import os
import re
from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 400, 560
DIR_SALIDA = "cartas_generadas"
DIR_IMAGENES = "imagenes"  # Ilustraciones opcionales: imagenes/<id>.png

# Crear el directorio si no existe
os.makedirs(DIR_SALIDA, exist_ok=True)

# Fondo de color segun tipo (los tipos que aparecen en cartas.csv)
COLORES = {
    "Sueño": (60, 120, 200),
    "Pesadilla": (140, 45, 45),
    "Conjuro": (120, 30, 160),
    "Instantáneo": (50, 150, 255),
    "Campo": (50, 160, 50),
}


def fuente(tamano):
    try:
        return ImageFont.truetype("arial.ttf", tamano)
    except OSError:
        return ImageFont.load_default()


def partir_texto(texto, font, ancho_max):
    """Divide el texto en lineas que quepan en ancho_max pixeles."""
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if font.getlength(prueba) <= ancho_max:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def generar_carta(datos):
    color_fondo = COLORES.get(datos["tipo"], (80, 80, 80))

    # Crear imagen base
    carta = Image.new("RGB", (ANCHO, ALTO), color_fondo)
    dibujar = ImageDraw.Draw(carta)

    fuente_titulo = fuente(26)
    fuente_texto = fuente(18)
    fuente_stats = fuente(24)

    # Pegar imagen de la carta (si existe): imagenes/<id>.png
    ruta_imagen = os.path.join(DIR_IMAGENES, f"{datos['id']}.png")
    try:
        ilustracion = Image.open(ruta_imagen).convert("RGB").resize((340, 220))
        carta.paste(ilustracion, (30, 60))
    except FileNotFoundError:
        # Si no existe la imagen, dibuja un rectangulo placeholder
        dibujar.rectangle([30, 60, 370, 280], fill=(50, 50, 50))
        dibujar.text((200, 170), "Sin imagen", font=fuente_texto, fill="white", anchor="mm")

    # Nombre de la carta (reduce la letra si no cabe junto al coste)
    ancho_nombre = ANCHO - 40 - (fuente_titulo.getlength(datos["coste"]) + 15 if datos["coste"] else 0)
    tamano = 26
    while tamano > 12 and fuente(tamano).getlength(datos["nombre"]) > ancho_nombre:
        tamano -= 1
    dibujar.text((20, 15 + (26 - tamano) // 2), datos["nombre"], font=fuente(tamano), fill="white")
    # Coste (esquina superior derecha)
    if datos["coste"]:
        dibujar.text((ANCHO - 20, 15), datos["coste"], font=fuente_titulo, fill="white", anchor="ra")

    # Linea de tipo: "Sueño - Ave Pirata"
    subtipos = " ".join(s for s in (datos["subtipo"], datos["subsubtipo"]) if s)
    linea_tipo = datos["tipo"] + (f" - {subtipos}" if subtipos else "")
    dibujar.text((20, 292), linea_tipo, font=fuente_texto, fill="white")

    # Reglas (con salto de linea automatico; reduce la letra si no cabe)
    y_ini, y_max = 325, 480
    for tamano in range(18, 10, -1):
        fuente_reglas = fuente(tamano)
        lineas = partir_texto(datos["reglas"], fuente_reglas, ANCHO - 40)
        alto_linea = tamano + 4
        if len(lineas) * alto_linea <= y_max - y_ini:
            break
    for i, linea in enumerate(lineas):
        dibujar.text((20, y_ini + i * alto_linea), linea, font=fuente_reglas, fill=(230, 230, 230))

    # Fuerza / resistencia (solo si la carta las tiene)
    if datos["fuerza"] or datos["resistencia"]:
        stats = f"{datos['fuerza'] or 0} / {datos['resistencia'] or 0}"
        dibujar.text((ANCHO - 20, 505), stats, font=fuente_stats, fill="yellow", anchor="ra")

    # Borde
    dibujar.rectangle([0, 0, ANCHO-1, ALTO-1], outline="gold", width=4)

    # Guardar (quitando caracteres no validos en nombres de archivo)
    nombre_limpio = re.sub(r'[\\/:*?"<>|]', "", datos["nombre"]).replace(" ", "_")
    nombre_archivo = f"{int(datos['id']):03d}_{nombre_limpio}.png"
    ruta_completa = os.path.join(DIR_SALIDA, nombre_archivo)
    carta.save(ruta_completa)
    print(f"Carta generada: {ruta_completa}")


# Leer el CSV (separado por ';') y generar una carta por fila
with open("cartas.csv", newline="", encoding="utf-8-sig") as f:
    lector = csv.DictReader(f, delimiter=";")
    for fila in lector:
        if not fila.get("id"):
            continue  # saltar filas vacias
        generar_carta({k: (v or "").strip() for k, v in fila.items()})

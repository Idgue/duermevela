import csv
import os
from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 400, 560
DIR_SALIDA = "cartas_generadas"

# Crear el directorio si no existe
os.makedirs(DIR_SALIDA, exist_ok=True)

def generar_carta(datos):
    # Fondo de color segun tipo
    colores = {
        "Actor": (180, 60, 60),
        "Prota": (255, 140, 40),
        "Objeto": (100, 180, 180),
        "Tesoro": (230, 200, 20),
        "Campo": (50, 200, 50),
        "Sugestion": (180, 50, 255),
        "Impacto": (50, 150, 255),
        "Actor-pesadilla": (140, 45, 45),
        "Prota-pesadilla": (200, 110, 35),
        "Objeto-pesadilla": (60, 100, 100),
        "Tesoro-pesadilla": (180, 200, 20),
        "Campo-pesadilla": (40, 160, 40),
        "Sugestion-pesadilla": (120, 30, 160),
        "Impacto-pesadilla": (30, 100, 180),
    }
    color_fondo = colores.get(datos["tipo"], (80, 80, 80))

    # Crear imagen base
    carta = Image.new("RGB", (ANCHO, ALTO), color_fondo)
    dibujar = ImageDraw.Draw(carta)

    # Pegar imagen de la carta (si existe)
    try:
        ilustracion = Image.open(datos["imagen"]).resize((340, 220))
        carta.paste(ilustracion, (30, 60))
    except FileNotFoundError:
        # Si no existe la imagen, dibuja un rectangulo placeholder
        dibujar.rectangle([30, 60, 370, 280], fill=(50, 50, 50))
        dibujar.text((150, 160), "Sin imagen", fill="white")
    
    # Fuentes (usa por defecto si no tienes .ttf)
    try:
        fuente_titulo = ImageFont.truetype("arial.ttf", 28)
        fuente_texto = ImageFont.truetype("arial.ttf", 18)
        fuente_stats = ImageFont.truetype("arial.ttf", 22)
    except:
        fuente_titulo = ImageFont.load_default()
        fuente_texto = fuente_titulo
        fuente_stats = fuente_titulo
    
    # Nombre de la carta
    dibujar.text((20, 15), datos["nombre"], font=fuente_titulo, fill="white")
    # Tipo
    dibujar.text((20, 300), f"Tipo: {datos['tipo']}", font=fuente_texto, fill=(220, 220, 220))
    # Descripcion
    dibujar.text((20, 330), datos["descripcion"], font=fuente_texto, fill=(220, 220, 220))
    # Estadisticas
    dibujar.text((20, 490), f"ATK: {datos['ataque']}", font=fuente_stats, fill="yellow")
    dibujar.text((200, 490), f"DEF: {datos['defensa']}", font=fuente_stats, fill="cyan")
    # Borde
    dibujar.rectangle([0, 0, ANCHO-1, ALTO-1], outline="gold", width=4)

    # Guardar
    nombre_archivo = datos["nombre"].replace(" ", "_") + ".png"
    ruta_completa = os.path.join(DIR_SALIDA, nombre_archivo)
    carta.save(ruta_completa)
    print(f"Carta generada: {ruta_completa}")

# Leer el CSV y generar una carta por fila
with open("cartas.csv", newline="", encoding="utf-8") as f:
    lector = csv.DictReader(f)
    for fila in lector:
        generar_carta(fila)

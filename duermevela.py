import csv
from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 400, 560

def generar_carta(datos):
    # Fondo de color segun tipo
    colores = {
        "Criatura": (180, 60, 60),
        "Objeto": (60, 100, 100),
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
    carta.save(nombre_archivo)
    print(f"Carta generada: {nombre_archivo}")

# Leer el CSV y generar una carta por fila
with open("cartas.csv", newline="", encoding="utf-8") as f:
    lector = csv.DictReader(f)
    for fila in lector:
        generar_carta(fila)

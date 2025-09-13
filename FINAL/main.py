import discord
from discord.ext import commands
import random
import sqlite3
from googleapiclient.discovery import build  

# --- Configuración del bot ---#
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# --- Configuración de la base de datos SQLite ---#
conn = sqlite3.connect("usuarios.db")
cursor = conn.cursor()

# Crear tabla si no existe
cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario TEXT PRIMARY KEY,
    metas_cumplidas INTEGER
)
""")
conn.commit()

# --- Configuración de YouTube API ---#
API_KEY = "AIzaSyBm974fw1X7dr2Ypu_fGLXvL1w3f1ds4Wc"  
YOUTUBE_API_SERVICE_NAME = "youtube"
YOUTUBE_API_VERSION = "v3"
youtube = build(YOUTUBE_API_SERVICE_NAME, YOUTUBE_API_VERSION, developerKey=API_KEY)

def buscar_video_youtube(query):
    """Busca videos en YouTube y devuelve un link aleatorio"""
    request = youtube.search().list(
        q=query,
        part="snippet",
        type="video",
        maxResults=10
    )
    response = request.execute()
    videos = []
    for item in response["items"]:
        video_id = item["id"]["videoId"]
        url = f"https://www.youtube.com/watch?v={video_id}"
        videos.append(url)
    return random.choice(videos)

# --- Listas del código ---#
metas = [
    "no botes basura en la calle",
    "no malgastes agua y usa solo lo que necesitas",
    "usa solo las luces que necesites"
]

tips = [
    "Recicla tus residuos correctamente ♻️",
    "Apaga las luces cuando no las necesites 💡",
    "Usa transporte público o bicicleta 🚴"
]

llamados = [
    "hola (para saludar al bot)",
    "meta (para invocar una meta)",
    "tip (para recibir un tip ecológico)",
    "cumpli (para marcar meta como cumplida)",
    "puntos (para ver tus metas completadas)",
    "video (para recibir un video de YouTube sobre ecología)"
]

curiosidades = [
    "Un árbol adulto puede absorber más de 20 kg de CO₂ al año.",
    "El reciclaje de una lata de aluminio ahorra la energía necesaria para encender una TV durante 3 horas.",
    "Las abejas polinizan más del 70% de los cultivos que consumimos.",
    "Apagar una bombilla que no se usa puede ahorrar hasta 15 kg de CO₂ al año.",
    "El vidrio es 100% reciclable y puede reciclarse infinitamente sin perder calidad."
]

trivia_preguntas = [
    {
        "pregunta": "¿Cuál es la fuente de energía renovable más usada en el mundo?",
        "opciones": ["A) Solar", "B) Hidroeléctrica", "C) Eólica"],
        "respuesta": "B"
    },
    {
        "pregunta": "¿Qué animal es clave para la polinización?",
        "opciones": ["A) Perros", "B) Abejas", "C) Tortugas"],
        "respuesta": "B"
    },
    {
        "pregunta": "¿Cuánto tarda en degradarse una botella de plástico?",
        "opciones": ["A) 50 años", "B) 100 años", "C) 450 años"],
        "respuesta": "C"
    }
]


# Guardar preguntas activas por usuario
trivia_activa = {}

# --- Comandos del bot ---#
@bot.event
async def on_ready():
    print("Bot conectado 👌")

@bot.command()
async def hola(ctx):
    await ctx.send("¡Hola! Soy tu bot ecológico 🌱, si necesitas ayuda puedes esribir el comando ayuda =)")

@bot.command()
async def meta(ctx):
    meta_aleatoria = random.choice(metas)
    await ctx.send(f"Tu meta ecológica de hoy es: {meta_aleatoria}")

@bot.command()
async def tip(ctx):
    tip_aleatorio = random.choice(tips)
    await ctx.send(f"💡 Tip ecológico del día: {tip_aleatorio}")

@bot.command()
async def cumpli(ctx):
    id_usuario = str(ctx.author)
    cursor.execute("SELECT metas_cumplidas FROM usuarios WHERE id_usuario = ?", (id_usuario,))
    resultado = cursor.fetchone()
    
    if resultado:
        nuevas_metas = resultado[0] + 1
        cursor.execute("UPDATE usuarios SET metas_cumplidas = ? WHERE id_usuario = ?", (nuevas_metas, id_usuario))
    else:
        cursor.execute("INSERT INTO usuarios (id_usuario, metas_cumplidas) VALUES (?, ?)", (id_usuario, 1))
    
    conn.commit()
    cursor.execute("SELECT metas_cumplidas FROM usuarios WHERE id_usuario = ?", (id_usuario,))
    metas_total = cursor.fetchone()[0]
    await ctx.send(f"¡Bien hecho {ctx.author.name}! Has completado {metas_total} metas.")

@bot.command()
async def puntos(ctx):
    id_usuario = str(ctx.author)
    cursor.execute("SELECT metas_cumplidas FROM usuarios WHERE id_usuario = ?", (id_usuario,))
    resultado = cursor.fetchone()
    
    if resultado:
        await ctx.send(f"{ctx.author.name}, has completado {resultado[0]} metas.")
    else:
        await ctx.send(f"{ctx.author.name}, aún no has completado ninguna meta.")

@bot.command()
async def video(ctx):
    link = buscar_video_youtube("ecología tips")
    await ctx.send(f"🎥 Mira este video ecológico: {link}")

@bot.command()
async def ayuda(ctx):
    comandos = """
Comandos del bot:
!hola → para saludar al bot
!meta → para recibir una meta ecológica
!tip → para recibir un tip ecológico
!cumpli → marcar meta como cumplida
!puntos → ver tus metas completadas
!video → recibir un video de YouTube sobre ecología
!dato → te da un dato curioso 
!trivia → comienza una trivia!
!respuesta → para responder la tribia
"""
    await ctx.send(comandos)

@bot.command()
async def dato(ctx):
    dato_random = random.choice(curiosidades)
    await ctx.send(f"🌍 Dato ecológico: {dato_random}")

@bot.command()
async def trivia(ctx):
    pregunta = random.choice(trivia_preguntas)
    trivia_activa[ctx.author.id] = pregunta
    opciones_texto = "\n".join(pregunta["opciones"])
    await ctx.send(f"❓ {pregunta['pregunta']}\n{opciones_texto}\n\nResponde con !respuesta <opción>")

@bot.command()
async def respuesta(ctx, opcion: str):
    if ctx.author.id not in trivia_activa:
        await ctx.send("⚠️ No tienes ninguna trivia activa. Usa !trivia para empezar.")
        return
    
    pregunta = trivia_activa[ctx.author.id]
    correcta = pregunta["respuesta"]

    if opcion.upper() == correcta:
        await ctx.send("✅ ¡Correcto! 🌱 Ganaste un punto ecológico.")
       
    else:
        await ctx.send(f"❌ Incorrecto. La respuesta correcta era {correcta}.")
    
    # borrar la trivia activa para ese usuario
    del trivia_activa[ctx.author.id]

# --- Ejecutar el bot ---#
bot.run("TOQUEN AQUI")
# academia.py
import discord
from discord import app_commands
from discord.ext import commands
import json
import os
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("TOKEN")

# ----------------------------
# CONFIGURACIÓN
# ----------------------------
GUILD_ID = 1372516378795573380  # Tu servidor
TOKEN = os.environ.get("TOKEN")
ROL_ID = 1372560435458347028  # ID del rol para que mencione a "Opositante a Guardia Civil"
ID_CANAL_SANCIONES = 1402357352325447822  # canal donde se publican las sanciones
ROL_GC_ID = 1372560427158081610
# Roles de denegación
ROLES_DENEGADO = {
    1: 1410910094966784031,  # Rechazado 1/3
    2: 1372560436679020585,  # Rechazado 2/3
    3: 1373664204212666399,  # Rechazado 3/3
    4: 1373664204212666399,   # Vetado
}

DB_FILE = "denegaciones.json"

# ----------------------------
# INTENTS Y BOT
# ----------------------------
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ----------------------------
# CARGAR BASE DE DATOS
# ----------------------------
if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        db_denegaciones = json.load(f)
else:
    db_denegaciones = {}

# ----------------------------
# MODAL PARA FECHA, HORA Y NOMBRE DEL INSTRUCTOR
# ----------------------------
class ConvocatoriaModal(discord.ui.Modal, title="Convocatoria Oposiciones GC"):
    fecha = discord.ui.TextInput(label="Fecha (DD/MM/AAAA)", placeholder="12/12/2025")
    hora = discord.ui.TextInput(label="Hora (HH:MM)", placeholder="17:00")
    instructor = discord.ui.TextInput(label="Nombre del instructor", placeholder="Tu nombre aquí")

    def __init__(self, channel: discord.TextChannel):
        super().__init__()
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🚨 CONVOCATORIA DE OPOSICIONES A LA GUARDIA CIVIL 🚨",
            description="¡OPOSICIONES A LA GUARDIA CIVIL!",
            color=discord.Color.green()
        )
        embed.add_field(name="🗓 Fecha y Hora", value=f"{self.fecha.value} | {self.hora.value}", inline=False)
        embed.add_field(name="📍 Ubicación", value="Comisaría GC y CNP (al norte, sheriff)", inline=False)
        embed.add_field(
            name="📚 Contenido",
            value="─ Teoría básica policial. Estudiar: códigos\n"
                  "─ Práctica: patrullas, robos, atracos, secuestros, tráfico…",
            inline=False
        )
        embed.add_field(name="💠 Especialidades", value="UEI | ATGC | GRS | Policía Judicial", inline=False)
        embed.add_field(name="👥 Asistentes", value=f"<@&{ROL_ID}>", inline=False)
        embed.add_field(name="📢 Anunciado por", value=f"Instructor | {self.instructor.value}", inline=False)

        # Enviar embed
        await self.channel.send(embed=embed)
        await self.channel.send("Reaccione con un ✅ si va a asistir.")

        await interaction.response.send_message("Convocatoria publicada correctamente ✅", ephemeral=True)

# ----------------------------
# SLASH COMMAND CONVOCAR OPOSICIONES
# ----------------------------
@bot.tree.command(
    name="convocar_oposiciones",
    description="Convocar una oposición a la Guardia Civil",
    guild=discord.Object(id=GUILD_ID)
)
async def convocar_oposiciones(interaction: discord.Interaction):
    modal = ConvocatoriaModal(interaction.channel)
    await interaction.response.send_modal(modal)

# ----------------------------
# MODAL PARA INICIAR OPOSICIONES
# ----------------------------
class IniciarOposicionesModal(discord.ui.Modal, title="Inicio de Oposiciones GC"):
    iniciador = discord.ui.TextInput(label="Nombre de quien inicia", placeholder="Tu nombre aquí")

    def __init__(self, channel: discord.TextChannel):
        super().__init__()
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        # Reemplaza con el ID de tu canal
        CANAL_OPOSICIONES_ID = 1372552022846341200
        canal = interaction.guild.get_channel(CANAL_OPOSICIONES_ID)

        embed = discord.Embed(
            title="🚨 INICIO INMINENTE DE OPOSICIONES 🚨",
            description=(
                "Las pruebas darán comienzo en breve.\n"
                "━━━━━━━━━━━━━━━━━━\n"
                f"👉 **Únanse a {canal.mention}**"
            ),
            color=discord.Color.orange()
        )

        embed.add_field(name="👥 Asistentes", value=f"<@&{ROL_ID}>", inline=False)
        embed.add_field(name="📢 Iniciado por", value=self.iniciador.value, inline=False)

        await self.channel.send(embed=embed)
        await interaction.response.send_message("Inicio de oposiciones enviado ✅", ephemeral=True)

# ----------------------------
# SLASH COMMAND INICIAR OPOSICIONES
# ----------------------------
@bot.tree.command(
    name="iniciar_oposiciones",
    description="Enviar mensaje de inicio de las oposiciones",
    guild=discord.Object(id=GUILD_ID)
)
async def iniciar_oposiciones(interaction: discord.Interaction):
    modal = IniciarOposicionesModal(interaction.channel)
    await interaction.response.send_modal(modal)

# =====================================================
# 🔹 GRUPO /resultado
# =====================================================
class Resultado(app_commands.Group):
    def __init__(self):
        super().__init__(name="resultado", description="Gestión de resultados")

resultado = Resultado()
bot.tree.add_command(resultado, guild=discord.Object(id=GUILD_ID))

# -----------------------------
# /resultado plantilla
# -----------------------------

@bot.tree.command(
    name="resultado_plantilla",
    description="Enviar resultado de plantilla",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    user="Usuario al que se le da el resultado (@mención o ID)",
    resultado="Resultado: Aceptada o Denegada",
    motivo="Motivo del resultado",
    sugerencia="Sugerencia para mejorar"
)
@app_commands.choices(resultado=[
    app_commands.Choice(name="Aceptada", value="Aceptada"),
    app_commands.Choice(name="Denegada", value="Denegada")
])
async def resultado_plantilla(
    interaction: discord.Interaction,
    user: str,
    resultado: app_commands.Choice[str],
    motivo: str,
    sugerencia: str
):
    try:
        if user.isdigit():
            user_id = int(user)
        elif user.startswith("<@") and user.endswith(">"):
            user_id = int(user.strip("<@!>"))
        else:
            await interaction.response.send_message("❌ Usuario inválido.", ephemeral=True)
            return
    except:
        await interaction.response.send_message("❌ Usuario inválido.", ephemeral=True)
        return

    member = interaction.guild.get_member(user_id)
    if member is None:
        await interaction.response.send_message("❌ No se pudo encontrar al usuario.", ephemeral=True)
        return

    embed = discord.Embed(
        title="📄 RESULTADO DE PLANTILLA",
        description=f"Resultado de las pruebas para {member.mention}",
        color=discord.Color.green() if resultado.value == "Aceptada" else discord.Color.red()
    )
    embed.add_field(name="✅ Resultado", value=resultado.value, inline=False)
    embed.add_field(name="💡 Motivo", value=motivo, inline=False)
    embed.add_field(name="📝 Sugerencia", value=sugerencia, inline=False)

    # ✅ Enviar solo UNA vez
    await interaction.response.send_message(embed=embed)


# -----------------------------
# /resultado oposiciones
# -----------------------------
@resultado.command(name="oposiciones")
@app_commands.choices(resultado=[
    app_commands.Choice(name="Aceptada", value="Aceptada"),
    app_commands.Choice(name="Denegada", value="Denegada")
])
async def resultado_oposiciones(
    interaction: discord.Interaction,
    user: str,
    resultado: app_commands.Choice[str],
    motivo: str,
    sugerencia: str
):
    user_id = int(user.strip("<@!>")) if not user.isdigit() else int(user)
    member = interaction.guild.get_member(user_id)

    embed = discord.Embed(
        title="📄 RESULTADO DE OPOSICIONES",
        color=discord.Color.green() if resultado.value == "Aceptada" else discord.Color.red()
    )
    embed.add_field(name="Usuario", value=member.mention)
    embed.add_field(name="Resultado", value=resultado.value)
    embed.add_field(name="Motivo", value=motivo)
    embed.add_field(name="Sugerencia", value=sugerencia)

    if resultado.value == "Aceptada":
        role = interaction.guild.get_role(ROL_GC_ID)
        if role:
            await member.add_roles(role)

    await interaction.response.send_message(embed=embed)

# ----------------------------
# MODAL PARA CANCELAR OPOSICIONES
# ----------------------------
class CancelarOposicionesModal(discord.ui.Modal, title="Cancelar Oposiciones GC"):
    cancelador = discord.ui.TextInput(label="Nombre de quien cancela", placeholder="Tu nombre aquí")
    motivo = discord.ui.TextInput(label="Motivo de la cancelación", placeholder="Explica por qué se cancelan las oposiciones")

    def __init__(self, channel: discord.TextChannel):
        super().__init__()
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="❌ CANCELACIÓN DE OPOSICIONES ❌",
            description="Las oposiciones han sido canceladas.",
            color=discord.Color.red()
        )
        embed.add_field(name="👥 Asistentes afectados", value=f"<@&{ROL_ID}>", inline=False)
        embed.add_field(name="💡 Motivo", value=self.motivo.value, inline=False)
        embed.add_field(name="📢 Cancelado por", value=self.cancelador.value, inline=False)

        await self.channel.send(embed=embed)
        await interaction.response.send_message("Oposiciones canceladas correctamente ✅", ephemeral=True)

# ----------------------------
# SLASH COMMAND CANCELAR OPOSICIONES
# ----------------------------
@bot.tree.command(
    name="cancelar_oposiciones",
    description="Cancelar la convocatoria de oposiciones",
    guild=discord.Object(id=GUILD_ID)
)
async def cancelar_oposiciones(interaction: discord.Interaction):
    modal = CancelarOposicionesModal(interaction.channel)
    await interaction.response.send_modal(modal)

# ----------------------------
# SLASH COMMAND MENSAJE
# ----------------------------
@bot.tree.command(
    name="mensaje",
    description="El bot envía un mensaje personalizado",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    texto="Mensaje que enviará el bot"
)
async def mensaje(interaction: discord.Interaction, texto: str):
    await interaction.channel.send(texto)
    await interaction.response.send_message(
        "Mensaje enviado correctamente ✅",
        ephemeral=True
    )

# ----------------------------
# MODAL ANUNCIO
# ----------------------------
class AnuncioModal(discord.ui.Modal, title="📢 Anuncio Oficial"):
    titulo = discord.ui.TextInput(
        label="Título del anuncio",
        placeholder="Ej: Aviso importante"
    )
    mensaje = discord.ui.TextInput(
        label="Mensaje",
        style=discord.TextStyle.paragraph,
        placeholder="Escribe aquí el anuncio completo"
    )

    def __init__(self, channel: discord.TextChannel):
        super().__init__()
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"📢 {self.titulo.value}",
            description=self.mensaje.value,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Anunciado por {interaction.user}")

        await self.channel.send(embed=embed)
        await interaction.response.send_message(
            "✅ Anuncio enviado correctamente",
            ephemeral=True
        )

# ----------------------------
# SLASH COMMAND ANUNCIO
# ----------------------------
@bot.tree.command(
    name="anuncio",
    description="Enviar un anuncio oficial",
    guild=discord.Object(id=GUILD_ID)
)
async def anuncio(interaction: discord.Interaction):
    modal = AnuncioModal(interaction.channel)
    await interaction.response.send_modal(modal)

# ----------------------------
# SLASH COMMAND SANCIONES
# ----------------------------
class SancionModal(discord.ui.Modal, title="📄 Nueva Sanción"):
    instructor = discord.ui.TextInput(
        label="¿A qué instructor se le pone sanción?",
        placeholder="Nombre del instructor",
        required=True
    )

    tipo = discord.ui.TextInput(
        label="Tipo (Leve / Grave / Muy Grave)",
        placeholder="Leve",
        required=True
    )

    motivo = discord.ui.TextInput(
        label="Motivo",
        style=discord.TextStyle.paragraph,
        required=True
    )

    numero = discord.ui.TextInput(
        label="Nº de sanción (ej: 1/3)",
        placeholder="1/3",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        canal_sanciones = interaction.guild.get_channel(ID_CANAL_SANCIONES)

        embed = discord.Embed(
            title="🚨 SANCIÓN",
            color=discord.Color.red()
        )
        embed.add_field(name="👤 Instructor", value=self.instructor.value, inline=False)
        embed.add_field(name="⚖️ Tipo", value=self.tipo.value, inline=True)
        embed.add_field(name="🔢 Nº de sanción", value=self.numero.value, inline=True)
        embed.add_field(name="📝 Motivo", value=self.motivo.value, inline=False)
        embed.set_footer(text=f"Sanción puesta por {interaction.user}")

        await canal_sanciones.send(embed=embed)
        await interaction.response.send_message("✅ Sanción registrada correctamente.", ephemeral=True)



# ----------------------------
# ON_READY Y SINCRONIZACIÓN
# ----------------------------
@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")
    try:
        guild = discord.Object(id=GUILD_ID)
        synced = await bot.tree.sync(guild=guild)
        print(f"Comandos sincronizados correctamente en el servidor: {len(synced)}")
    except Exception as e:
        print(f"Error al sincronizar comandos: {e}")

# ----------------------------
# RUN BOT
# ----------------------------
bot.run(TOKEN)
import discord
from datetime import datetime, timezone

intents = discord.Intents.default()
intents.message_content = True
intents.reactions = True
client = discord.Client(intents=intents)

SALON_ID = 1578844299729313922          # ID du salon #ton-sapin-2026
CLOTURE = datetime(2026, 12, 24, 22, 59, tzinfo=timezone.utc)  # 23h59 heure de Paris (UTC+1)
EMOJI_ROYAL = "🎄"
EMOJI_GALERE = "💀"


def est_photo(message):
    return any(
        a.content_type and a.content_type.startswith("image")
        for a in message.attachments
    )


@client.event
async def on_message(message):
    if message.author.bot or message.channel.id != SALON_ID:
        return

    # Réactions automatiques sous chaque photo (si les participations sont ouvertes)
    if est_photo(message):
        if datetime.now(timezone.utc) > CLOTURE:
            return
        await message.add_reaction(EMOJI_ROYAL)
        await message.add_reaction(EMOJI_GALERE)
        return

    # Commande réservée aux admins
    if message.content == "!resultats" and message.author.guild_permissions.administrator:
        await afficher_resultats(message)


async def compter_votes(message, emoji):
    """Nombre de votes pour un emoji, sans le vote de l'auteur ni ceux des bots."""
    for reaction in message.reactions:
        if str(reaction.emoji) == emoji:
            votants = [u async for u in reaction.users()]
            return sum(1 for u in votants if not u.bot and u.id != message.author.id)
    return 0


async def afficher_resultats(ctx_message):
    salon = ctx_message.channel
    participations = []

    async for msg in salon.history(limit=None):
        if msg.author.bot or not est_photo(msg):
            continue
        royal = await compter_votes(msg, EMOJI_ROYAL)
        galere = await compter_votes(msg, EMOJI_GALERE)
        participations.append((msg, royal, galere))

    if not participations:
        await salon.send("Aucune participation trouvée.")
        return

    top_royal = sorted(participations, key=lambda p: p[1], reverse=True)[:3]
    top_galere = sorted(participations, key=lambda p: p[2], reverse=True)[:3]

    def formater(titre, classement, index):
        lignes = [titre]
        medailles = ["🥇", "🥈", "🥉"]
        for i, p in enumerate(classement):
            msg = p[0]
            lignes.append(
                f"{medailles[i]} {msg.author.mention} : {p[index]} votes — [voir la photo]({msg.jump_url})"
            )
        return "\n".join(lignes)

    texte = (
        formater(f"**{EMOJI_ROYAL} Le Sapin Royal**", top_royal, 1)
        + "\n\n"
        + formater(f"**{EMOJI_GALERE} Le Sapin de la Galère**", top_galere, 2)
    )
    await salon.send(texte)

@client.event
async def on_ready():
    salon = client.get_channel(SALON_ID)
    async for msg in salon.history(limit=200):
        if msg.author.bot or not est_photo(msg) or msg.created_at > CLOTURE:
            continue
        deja = {str(r.emoji) for r in msg.reactions if r.me}
        if EMOJI_ROYAL not in deja:
            await msg.add_reaction(EMOJI_ROYAL)
        if EMOJI_GALERE not in deja:
            await msg.add_reaction(EMOJI_GALERE)
import os

TOKEN = (
    os.environ.get("DISCORD_TOKEN")
    or os.environ.get("BOT_TOKEN")
    or os.environ.get("TOKEN")
)
client.run(TOKEN)

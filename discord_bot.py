import os
import discord
from dotenv import load_dotenv
from brain import ask_ai, reset_session

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if not TOKEN:
    raise ValueError("DISCORD_BOT_TOKEN is missing in .env")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"Online as {client.user} (ID: {client.user.id})")


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = client.user in message.mentions

    if not (is_dm or is_mentioned):
        return

    content = (
        message.content.replace(f"<@{client.user.id}>", "")
        .replace(f"<@!{client.user.id}>", "")
        .strip()
    )
    session_id = f"discord_{message.author.id}"

    if content.lower() in {"!reset", "/reset"}:
        reset_session(session_id)
        await message.reply("Memory reset කළා.")
        return

    if not content:
        await message.reply("Tag කරලා ප්‍රශ්නයත් ලියන්න.")
        return

    async with message.channel.typing():
        reply = ask_ai(session_id, content)

    for i in range(0, len(reply), 2000):
        await message.reply(reply[i : i + 2000])


client.run(TOKEN)

import discord
import asyncio
from discord.ext import commands

import os

from config import TOKEN, PREFIX, COMMANDS
from utils.embed_messages import command_not_found
from services.openai_engine import KimikoOpenAI
from database.connection import Base, engine
from database.models import Conversations, Messages

Base.metadata.create_all(bind=engine)

kimiko_openai = KimikoOpenAI()

class Bot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix=PREFIX,
            intents=intents
        )

        self.ai_available = None
        self.remove_command("help")

    async def setup_hook(self):
        self.ai_available = await kimiko_openai.verify_credentials()

        for root, dirs, files in os.walk("commands"):
            for file in files:
                if file.endswith(".py") and not file.startswith("__"):
                    path = os.path.join(root, file)

                    extension = (
                        path.replace("./", "")
                        .replace("/", ".")
                        .replace("\\", ".")
                        .removesuffix(".py")
                    )
                    await self.load_extension(extension)
                    cog = self.get_cog(file.removesuffix(".py").capitalize())

                    COMMANDS.append({
                        "name": cog.name,
                        "description": cog.description,
                        "type": cog.type,
                        "path": extension,
                    })

    async def on_ready(self):
        print(f"Logged as {self.user}")

        presences = [
            discord.Game(f"Send {PREFIX} help for more info!"),
            discord.Activity(type=discord.ActivityType.watching, name=f"{len(self.guilds)} servers")
        ]
        count = 0
        while True:
            await self.change_presence(status=discord.Status.idle, activity=presences[count])
            await asyncio.sleep(4)
            count = (count + 1) % len(presences)
            

    async def on_message(self, message):
        if message.author.bot:
            return

        if message.reference:
            replied = message.reference.resolved

            if replied.author == bot.user and self.ai_available:
                response = await kimiko_openai.ask_kimiko(message=message, reply=replied.content)
                await message.reply(response)

        if self.user.mention in message.content:
            message_ = message.content
            if len(message_.split()) > 1 and self.ai_available:
                response = await kimiko_openai.ask_kimiko(message=message)
                await message.reply(response)
            else:
                await message.channel.send(
                    f"Hi, send `{PREFIX}help` for commands."
                )

        await self.process_commands(message)

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return await command_not_found(ctx)
        else:
            raise error

bot = Bot()
bot.run(TOKEN)
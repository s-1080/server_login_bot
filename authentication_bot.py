import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))
ROLE_ID = int(os.getenv("ROLE_ID"))
ADMIN_ROLE_ID = int(os.getenv("ADMIN_ROLE_ID"))
EMOJI = "✅"  # ✅

# Setup bot
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"[READY] Bot is online as {bot.user}")

@bot.event
async def on_raw_reaction_add(payload):
    print(f"[EVENT] Reaction added: emoji={payload.emoji.name}, user_id={payload.user_id}, message_id={payload.message_id}, channel_id={payload.channel_id}")

    if payload.guild_id != GUILD_ID:
        print("[SKIP] Reaction is from another guild")
        return

    if str(payload.emoji.name) != EMOJI:
        print("[SKIP] Emoji does not match")
        return

    guild = bot.get_guild(GUILD_ID)
    if guild is None:
        print("[ERROR] Guild not found")
        return

    member = guild.get_member(payload.user_id)
    if member is None:
        print("[ERROR] Reacting member not found")
        return

    if not any(role.id == ADMIN_ROLE_ID for role in member.roles):
        print(f"[SKIP] {member} does not have admin role")
        return

    channel = guild.get_channel(payload.channel_id)
    if channel is None:
        print("[ERROR] Channel not found")
        return

    try:
        message = await channel.fetch_message(payload.message_id)
    except discord.NotFound:
        print("[ERROR] Message not found")
        return
    except discord.Forbidden:
        print("[ERROR] Missing permissions to fetch message")
        return

    if message.author.bot:
        print("[SKIP] Message author is a bot")
        return

    target = guild.get_member(message.author.id)
    if target is None:
        print("[ERROR] Target member not found")
        return

    role = guild.get_role(ROLE_ID)
    if role is None:
        print("[ERROR] Role not found")
        return

    try:
        await target.add_roles(role)
        print(f"[SUCCESS] Added role to {target}")
        await channel.send(
            f"✅ {target.mention} さん\n""認証とロール付与が完了しました！✨️\n"
            f"「認証が終わった」からチャンネルを閉じ、<#{1408799908307271724}> の手順を確認してください！"
        )
    except discord.Forbidden:
        print("[ERROR] Missing permissions to add role")
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")

bot.run(TOKEN)

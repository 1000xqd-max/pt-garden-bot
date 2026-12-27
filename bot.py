
import os
import asyncio
import discord
import requests
from bs4 import BeautifulSoup

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "1586739590302142595"))

URL = "https://ggtradegame.com/vi/game/play-together/stock"

intents = discord.Intents.default()
client = discord.Client(intents=intents)

previous = {}

def get_stock():
    response = requests.get(URL, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    result = {"🌱 HẠT GIỐNG": [], "🛠️ NÔNG CỤ": [], "🌦️ THỜI TIẾT": []}

    sections = {
        "Seed": "🌱 HẠT GIỐNG",
        "Tool": "🛠️ NÔNG CỤ",
        "Thời tiết": "🌦️ THỜI TIẾT"
    }

    current = None

    for tag in soup.find_all(["h2", "h3"]):
        title = tag.get_text(" ", strip=True)

        if title in sections:
            current = sections[title]
        elif current:
            result[current].append(title)

    return result

async def monitor():
    await client.wait_until_ready()

    channel = client.get_channel(CHANNEL_ID)

    if channel is None:
        channel = await client.fetch_channel(CHANNEL_ID)

    while not client.is_closed():
        try:
            stock = get_stock()

            for category, items in stock.items():
                old_items = previous.get(category)

                if old_items is not None and items != old_items:
                    new_items = [x for x in items if x not in old_items]

                    if new_items:
                        embed = discord.Embed(
                            title=category,
                            description="\n".join(
                                f"• {item}" for item in new_items
                            ),
                            color=0x2ECC71
                        )
                        embed.set_footer(
                            text="Play Together • PT Garden Bot"
                        )
                        await channel.send(embed=embed)

                previous[category] = items

        except Exception as error:
            print("Lỗi:", error)

        await asyncio.sleep(60)

@client.event
async def on_ready():
    print(f"Bot online: {client.user}")
    if not hasattr(client, "monitor_started"):
        client.monitor_started = True
        asyncio.create_task(monitor())

if not TOKEN:
    raise RuntimeError("Thiếu DISCORD_TOKEN")

client.run(TOKEN)

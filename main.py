import asyncio
from datetime import datetime

from telebot.async_telebot import AsyncTeleBot
from src.core.config import bot
from src.services.jobs_apibr.apibr import Services


# =========================
# UTIL FORMATADOR
# =========================

def format_job_message(job: dict) -> str:
    date = (
        job["lastIssue_at"].strftime("%d/%m/%Y")
        if isinstance(job["lastIssue_at"], datetime)
        else "N/A"
    )

    description = job.get("description", {})

    return (
        f"📌 <b>Autor:</b> {description.get('author', 'N/A')}\n"
        f"🧾 <b>Descrição:</b> {description.get('info_job', 'N/A')}\n"
        f"👤 <b>Publicado por:</b> {job.get('by', 'N/A')}\n"
        f"📅 <b>Data:</b> {date}\n"
        f"🔗 <b>Link:</b> {job.get('url', 'N/A')}\n"
    )


# =========================
# ROTAS
# =========================

@bot.message_handler(commands=["start"])
async def start_handler(message):
    text = (
        "🚀 <b>DeepSearchJobs Bot</b>\n\n"
        "Use os comandos:\n"
        "/github - Listar vagas recentes\n"
        "/status - Verificar API\n"
        "/help - Ajuda\n"
    )
    await bot.send_message(message.chat.id, text, parse_mode="HTML")


@bot.message_handler(commands=["help"])
async def help_handler(message):
    text = (
        "📚 <b>Comandos disponíveis</b>\n\n"
        "/vagas → Lista até 10 vagas\n"
        "/status → Status da API\n"
    )
    await bot.send_message(message.chat.id, text, parse_mode="HTML")


@bot.message_handler(commands=["status"])
async def status_handler(message):
    api = Services()
    status = api.status()

    if status["flag"]:
        text = "✅ API está ativa."
    else:
        text = f"❌ Erro: {status['message']}"

    await bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["github"])
async def vagas_handler(message):
    api = Services()
    jobs = api.github()

    if not isinstance(jobs, list):
        await bot.send_message(
            message.chat.id,
            "❌ Erro ao buscar vagas."
        )
        return

    if not jobs:
        await bot.send_message(
            message.chat.id,
            "⚠️ Nenhuma vaga encontrada."
        )
        return

    for job in jobs:
        text = format_job_message(job)

        # Envia imagem + legenda
        if job.get("avatar_url"):
            await bot.send_photo(
                message.chat.id,
                job["avatar_url"],
                caption=text,
                parse_mode="HTML"
            )
        else:
            await bot.send_message(
                message.chat.id,
                text,
                parse_mode="HTML"
            )


# =========================
# RUN
# =========================

asyncio.run(bot.polling())

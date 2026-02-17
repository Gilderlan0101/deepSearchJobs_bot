import os
from telebot.async_telebot import AsyncTeleBot
from dotenv import load_dotenv

# ENV
load_dotenv()
# TOKEN
bot = AsyncTeleBot(os.getenv('TOKEN_TELEGRAM'))
# REDIS | CACHE
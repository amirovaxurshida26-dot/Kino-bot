from aiogram import Bot, Dispatcher, types
from aiogram.types import InputFile
from aiogram.utils import executor
import json, os
from config import TOKEN, ADMIN_ID

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

CODES_FILE = "codes.json"
MOVIE_FOLDER = "movies"

def load_codes():
    if not os.path.exists(CODES_FILE):
        return {}
    with open(CODES_FILE, "r") as f:
        return json.load(f)

def save_codes(codes):
    with open(CODES_FILE, "w") as f:
        json.dump(codes, f, indent=4)

@dp.message_handler(commands=["start"])
async def start(message: types.Message):
    await message.reply("🎬 Film olish uchun kodni kiriting.\n\nAdmin uchun: avval film yuboring, keyin nom va tavsif yuboring.")

film_data = {}

@dp.message_handler(lambda msg: msg.from_user.id == ADMIN_ID and msg.document)
async def handle_admin_upload(message: types.Message):
    file_name = message.document.file_name
    code = file_name.split(".")[0]

    file = await bot.get_file(message.document.file_id)
    save_path = f"{MOVIE_FOLDER}/{file_name}"
    await bot.download_file(file.file_path, save_path)

    film_data[message.from_user.id] = {"file": file_name, "code": code}
    await message.reply("✅ Kino yuklandi. Endi nomini va tavsifini bitta xabarda yuboring:\n\nFormat: nom - tavsif")

@dp.message_handler(lambda msg: msg.from_user.id == ADMIN_ID and msg.from_user.id in film_data)
async def handle_title_description(message: types.Message):
    if "-" not in message.text:
        await message.reply("❌ Format noto‘g‘ri. To‘g‘ri format: nom - tavsif")
        return

    title, description = map(str.strip, message.text.split("-", 1))
    code = film_data[message.from_user.id]["code"]
    file_name = film_data[message.from_user.id]["file"]

    codes = load_codes()
    codes[code] = {
        "file": file_name,
        "title": title,
        "description": description
    }
    save_codes(codes)

    await message.reply(f"✅ Saqlandi. Kod: {code}")
    del film_data[message.from_user.id]

@dp.message_handler()
async def handle_code(message: types.Message):
    code = message.text.strip()
    codes = load_codes()

    if code in codes:
        info = codes[code]
        file_path = os.path.join(MOVIE_FOLDER, info["file"])
        if os.path.exists(file_path):
            caption = f"🎬 <b>{info['title']}</b>\n📝 {info['description']}"
            await message.reply_document(InputFile(file_path), caption=caption, parse_mode="HTML")
        else:
            await message.reply("❌ Fayl topilmadi.")
    else:
        await message.reply("❌ Bunday kod topilmadi.")

import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile
import yt_dlp

BOT_TOKEN = "8620904959:AAHGFon3j5ljc94ZLdYhZ73HaFyIlM_fG-E"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# YouTube o'rniga SoundCloud va umumiy qidiruvdan foydalanamiz (blokka tushmaydi)
ydl_opts = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'default_search': 'scsearch1',  # YouTube emas, SoundCloud ishlatiladi
    'nocheckcertificate': True,
    'outtmpl': '%(title)s.%(ext)s',
}

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer("Salom! Musiqa nomini yuboring, topib beraman 🎵")

@dp.message()
async def download_music(message: types.Message):
    query = message.text
    msg = await message.answer("🔍 Musiqa qidirilmoqda...")

    loop = asyncio.get_event_loop()
    
    def search_and_download():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=True)
            if 'entries' in info and len(info['entries']) > 0:
                info = info['entries'][0]
            filename = ydl.prepare_filename(info)
            return filename, info.get('title', 'Audio')

    try:
        filename, title = await loop.run_in_executor(None, search_and_download)
        
        audio_file = FSInputFile(filename)
        await message.answer_audio(audio=audio_file, caption=title)
        
        await msg.delete()
        if os.path.exists(filename):
            os.remove(filename)
            
    except Exception as e:
        await msg.edit_text("❌ Musiqani yuklashda xatolik yuz berdi. Boshqa nom bilan qayta urinib ko'ring.")
        print(f"Xatolik: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

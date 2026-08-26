import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import ChatJoinRequest, Message, FSInputFile
import yt_dlp

BOT_TOKEN = "8620904959:AAHGFon3j5ljc94ZLdYhZ73HaFyIlM_fG-E"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# 1. Kanaldagi zayavkani avtomatik qabul qilish
@dp.chat_join_request()
async def auto_approve(request: ChatJoinRequest):
    await request.approve()
    try:
        await bot.send_message(
            chat_id=request.from_user.id,
            text="Obuna so'rovingiz qabul qilindi! Musiqa nomini yuboring."
        )
    except Exception:
        pass

# 2. Musiqani topish va yuborish
@dp.message(F.text)
async def search_and_send_music(message: Message):
    if message.text == "/start":
        await message.answer("Salom! Musiqa nomini yuboring, topib beraman 🎵")
        return

    status_msg = await message.answer("🔍 Musiqa qidirilmoqda...")
    
    # Yuklab olish sozlamalari
    filename = f"downloads/{message.from_user.id}.m4a"
    ydl_opts = {
        'format': 'm4a/bestaudio/best',
        'outtmpl': filename,
        'quiet': True,
        'no_warnings': True,
    }

    try:
        # YouTube'dan qidirish va yuklab olish
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{message.text}", download=True)
            if 'entries' not in info or not info['entries']:
                await status_msg.edit_text("❌ Hech narsa topilmadi.")
                return
            
            title = info['entries'][0]['title']

        await status_msg.edit_text("📤 Musiqa yuborilmoqda...")
        
        # Audio faylni foydalanuvchiga yuborish
        audio = FSInputFile(filename)
        await message.answer_audio(audio=audio, caption=f"🎵 {title}")

        # Yuklangan faylni kompyuterdan o'chirish
        if os.path.exists(filename):
            os.remove(filename)
            
        await status_msg.delete()

    except Exception as e:
        await status_msg.edit_text("❌ Musiqani yuklashda xatolik yuz berdi.")
        if os.path.exists(filename):
            os.remove(filename)

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
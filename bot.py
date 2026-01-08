import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from gtts import gTTS
import speech_recognition as sr
from pydub import AudioSegment

API_TOKEN = '8463429474:AAGESIe9vrwykwou6LdHiTB22vttPRVL6Hg'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
recognizer = sr.Recognizer()

# Ovozli xabarni matnga aylantirish funksiyasi
def voice_to_text(file_path):
    # OGG ni WAV ga o'tkazish
    audio = AudioSegment.from_ogg(file_path)
    audio.export("temp.wav", format="wav")
    
    with sr.AudioFile("temp.wav") as source:
        audio_data = recognizer.record(source)
        try:
            return recognizer.recognize_google(audio_data, language="en-US")
        except:
            return None

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer("Salom! Menga matn yuboring yoki inglizcha ovozli xabar qoldiring. Men uni chiroyli talaffuzda qaytaraman! 🎙")

# OVOZLI XABARLAR UCHUN (Voice)
@dp.message(F.voice)
async def handle_voice(message: types.Message):
    status_msg = await message.answer("Ovozingiz tahlil qilinmoqda... 🎧")
    
    file_id = message.voice.file_id
    file = await bot.get_file(file_id)
    file_on_disk = f"voice_{message.from_user.id}.ogg"
    await bot.download_file(file.file_path, destination=file_on_disk)

    # Ovozni matnga aylantiramiz
    text = voice_to_text(file_on_disk)
    
    if text:
        await status_msg.edit_text(f"Siz aytdingiz: \"{text}\"\nEndi uni toza talaffuzda o'qiyman...")
        # Matnni qayta ovozga aylantirish (gTTS)
        tts = gTTS(text=text, lang='en')
        output_audio = f"clean_{message.from_user.id}.mp3"
        tts.save(output_audio)
        
        await message.answer_voice(voice=types.FSInputFile(output_audio))
        os.remove(output_audio)
    else:
        await status_msg.edit_text("Kechirasiz, gapingizni tushuna olmadim. Iltimos, aniqroq gapiring.")
    
    os.remove(file_on_disk)
    if os.path.exists("temp.wav"): os.remove("temp.wav")

# MATNLI XABARLAR UCHUN
@dp.message(F.text)
async def handle_text(message: types.Message):
    tts = gTTS(text=message.text, lang='en')
    file_path = f"text_voice_{message.from_user.id}.mp3"
    tts.save(file_path)
    await message.answer_voice(voice=types.FSInputFile(file_path))
    os.remove(file_path)

async def main():
    print("Bot tayyor...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

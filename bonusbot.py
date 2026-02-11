import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command, Regexp
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

# Bot token'ı (BotFather'dan aldığın token'ı buraya yapıştır)
BOT_TOKEN = "8249757007:AAES3lCd21_YyNHcUcDXNsdxqPPCj0Xs33w"

# Admin ID (senin Telegram ID'n - /myid yazınca öğren)
ADMIN_ID =8470368136   # Buraya kendi ID'ni yaz

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Veritabanı bağlantısı
conn = sqlite3.connect('bot.db', check_same_thread=False)
cursor = conn.cursor()

# Tabloları oluştur
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS numaralar (
        gsm TEXT PRIMARY KEY,
        tc TEXT,
        ad TEXT,
        soyad TEXT,
        il TEXT,
        ilce TEXT
    )
''')
conn.commit()

# Kullanıcı ekle/güncelle
async def add_user(user: types.User):
    cursor.execute('''
        INSERT OR REPLACE INTO users (user_id, username, first_name, last_seen)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
    ''', (user.id, user.username, user.first_name))
    conn.commit()

@dp.message(CommandStart())
async def start(message: types.Message):
    await add_user(message.from_user)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Bonus Al 🔥", callback_data="bonus")],
        [InlineKeyboardButton(text="Kanalımız 📢", url="https://t.me/BonusAvcisiTR")]
    ])
    await message.answer(
        "Merhaba! Günlük bahis bonusları ve freebet kodları burada 🔥\n\n"
        "/bonus → Bugünün en iyi bonusları\n"
        "/kanal → Bonus kanalına katıl\n\n"
        "Bedava bonus kodları için kanala katılmayı unutma!",
        reply_markup=keyboard
    )

@dp.message(Command("bonus"))
@dp.callback_query(lambda query: query.data == "bonus")
async def bonus(message: types.Message | types.CallbackQuery):
    await add_user(message.from_user)
    cevap = """
Bugünün 🔥 En İyi Bonusları 🔥

1. Cloudbet → 100% 5 BTC + 200 Free Spin
   Link: https://cloudbet.com/r/SENIN_LINKIN
   Kod: METSIZIM

2. Stake → İlk yatırıma 2000$ bonus
   Link: https://stake.com/?c=SENIN_REF_KODUN
   Kod: METSIZIM

3. BC.Game → 360% 20.000$ bonus
   Link: https://bc.game/i?referrer=SENIN_ID

Daha fazla bonus için kanala katıl: @BonusAvcisiTR
Her gün yeni fırsatlar!
    """
    if isinstance(message, types.CallbackQuery):
        await message.answer()
        await message.message.edit_text(cevap, disable_web_page_preview=True)
    else:
        await message.answer(cevap, disable_web_page_preview=True)

@dp.message(Command("kanal"))
async def kanal(message: types.Message):
    await add_user(message.from_user)
    await message.answer("Bonus ve freebet kanalımız: @BonusAvcisiTR\nKatıl, kaçırma!")

@dp.message(Command("myid"))
async def myid(message: types.Message):
    await message.answer(f"ID'n: {message.from_user.id}")

@dp.message(Command("stat"))
async def stat(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Bu komut sadece admin için!")
        return
    cursor.execute("SELECT COUNT(*) FROM users")
    toplam = cursor.fetchone()[0]
    cursor.execute("SELECT user_id, first_name, username FROM users")
    kullanicilar = cursor.fetchall()
    cevap = f"Toplam kullanıcı: {toplam}\n\nKullanıcı Listesi:\n"
    for user in kullanicilar:
        cevap += f"ID: {user[0]} - Ad: {user[1]} (@{user[2] if user[2] else 'yok'})\n"
    await message.answer(cevap)

@dp.message(Command("broadcast"))
async def broadcast(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Bu komut sadece admin için!")
        return
    if not message.reply_to_message:
        await message.answer("Duyuru mesajını yanıtla!")
        return
    duyuru = message.reply_to_message.text
    cursor.execute("SELECT user_id FROM users")
    kullanicilar = cursor.fetchall()
    gonderilen = 0
    for user in kullanicilar:
        try:
            await bot.send_message(user[0], duyuru)
            gonderilen += 1
            await asyncio.sleep(0.3)
        except:
            pass
    await message.answer(f"Duyuru {gonderilen} kişiye gönderildi!")

async def main():
    print("Bot çalışıyor...")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())

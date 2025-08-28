import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, CallbackQueryHandler, filters
import cv2
import numpy as np
import io

# --- Token del Bot (coloca tu token aquí) ---
TOKEN = "8293288957:AAEz4t3NRPJgdJcpJtBDoVFUzhtNstheS9U"

# --- Logs ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# --- Comando /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("😂 Filtro divertido", callback_data="funny")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Hola 👋! Envíame una foto y elige un filtro:", reply_markup=reply_markup)

# --- Distorsiones ---
def filtro_funny(img_bytes):
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    rows, cols = img.shape[:2]
    map_y, map_x = np.indices((rows, cols), dtype=np.float32)

    # Distorsión divertida tipo cara chistosa
    map_x = map_x + 20 * np.sin(map_y / 20.0)
    map_y = map_y + 20 * np.cos(map_x / 20.0)

    distorted = cv2.remap(img, map_x, map_y, cv2.INTER_LINEAR)

    _, buffer = cv2.imencode(".jpg", distorted)
    return io.BytesIO(buffer)

# --- Al recibir foto ---
async def foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await update.message.photo[-1].get_file()
    img_bytes = await file.download_as_bytearray()

    salida = filtro_funny(img_bytes)

    await update.message.reply_photo(photo=salida, caption="Aquí está tu foto con efecto 🤪")

# --- Botón callback ---
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "funny":
        await query.edit_message_text("Perfecto 👍, ahora mándame una foto para aplicar el filtro 😂")

# --- MAIN ---
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.PHOTO, foto))

    print("🤖 Bot corriendo...")
    app.run_polling()

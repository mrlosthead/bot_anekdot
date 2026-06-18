import os
import random
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Импортируем анекдоты
from jokes import JOKES

# Токен бота из .env
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    raise ValueError("❌ TELEGRAM_BOT_TOKEN не найден в .env файле!")

# Категории анекдотов
CATEGORIES = {
    "all": "🎲 Все подряд",
    "funny": "😂 Смешные",
    "dad": "👨 Папины",
    "smart": "🧠 Умные",
    "short": "📝 Короткие"
}

def get_random_joke(category="all"):
    """Возвращает случайный анекдот из выбранной категории"""
    if category == "all":
        jokes = JOKES
    else:
        jokes = JOKES.get(category, JOKES["all"])
    
    if not jokes:
        jokes = JOKES["all"]
    
    return random.choice(jokes)

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Приветственное сообщение с выбором категории"""
    user = update.effective_user
    
    keyboard = [
        [
            InlineKeyboardButton("🎲 Случайный", callback_data="all"),
            InlineKeyboardButton("😂 Смешной", callback_data="funny")
        ],
        [
            InlineKeyboardButton("👨 Папин", callback_data="dad"),
            InlineKeyboardButton("🧠 Умный", callback_data="smart")
        ],
        [
            InlineKeyboardButton("📝 Короткий", callback_data="short")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"👋 Привет, {user.first_name}!\n\n"
        f"Я — бот с анекдотами! 🤖\n"
        f"Выбери категорию или просто напиши /joke\n\n"
        f"Доступные команды:\n"
        f"/start - показать это меню\n"
        f"/joke - случайный анекдот\n"
        f"/category - выбрать категорию",
        reply_markup=reply_markup
    )

# Команда /joke
async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет случайный анекдот"""
    category = context.user_data.get('category', 'all')
    joke_text = get_random_joke(category)
    await update.message.reply_text(joke_text)

# Команда /category - показать категории
async def category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает меню выбора категории"""
    keyboard = [
        [
            InlineKeyboardButton("🎲 Все подряд", callback_data="all"),
            InlineKeyboardButton("😂 Смешные", callback_data="funny")
        ],
        [
            InlineKeyboardButton("👨 Папины", callback_data="dad"),
            InlineKeyboardButton("🧠 Умные", callback_data="smart")
        ],
        [
            InlineKeyboardButton("📝 Короткие", callback_data="short")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    current_category = context.user_data.get('category', 'all')
    current_name = CATEGORIES.get(current_category, "Все подряд")
    
    await update.message.reply_text(
        f"📂 Выбери категорию анекдотов:\n\n"
        f"Текущая категория: {current_name}",
        reply_markup=reply_markup
    )

# Обработка нажатия на кнопки категорий
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает выбор категории и отправляет анекдот"""
    query = update.callback_query
    await query.answer()
    
    category = query.data
    context.user_data['category'] = category
    
    joke_text = get_random_joke(category)
    category_name = CATEGORIES.get(category, "Все подряд")
    
    await query.edit_message_text(
        f"📂 Категория: {category_name}\n\n"
        f"{joke_text}\n\n"
        f"Чтобы получить ещё, нажми /joke или выбери другую категорию."
    )

# Обработка текстовых сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает текстовые сообщения"""
    text = update.message.text.lower()
    
    if text in ['привет', 'здарова', 'hi', 'hello']:
        await update.message.reply_text("Привет! Хочешь анекдот? Напиши /joke")
    elif text in ['спасибо', 'благодарю', 'thx']:
        await update.message.reply_text("Всегда пожалуйста! 🤗")
    else:
        await update.message.reply_text(
            "Я не понимаю этот запрос 😅\n"
            "Используй /joke для анекдота или /category для выбора категории."
        )

# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Помощь"""
    help_text = """
    🤖 <b>Бот с анекдотами</b>
    
    <b>Команды:</b>
    /start - показать приветствие
    /joke - получить случайный анекдот
    /category - выбрать категорию
    /help - показать эту справку
    
    <b>Категории анекдотов:</b>
    🎲 Все подряд
    😂 Смешные
    👨 Папины
    🧠 Умные
    📝 Короткие
    
    <b>Совет:</b> Нажми на кнопку с категорией, чтобы выбрать!
    """
    await update.message.reply_text(help_text, parse_mode='HTML')

def main():
    """Запуск бота"""
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()

    # Регистрируем команды
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("joke", joke))
    application.add_handler(CommandHandler("category", category))
    application.add_handler(CommandHandler("help", help_command))
    
    # Обработчик кнопок
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Обработчик текстовых сообщений (все, что не команды)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Запускаем бота
    print("✅ Бот запущен! Нажмите Ctrl+C для остановки.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()

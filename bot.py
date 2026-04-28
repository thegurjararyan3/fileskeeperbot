"""
Telegram Book Bot - The Course Guy
Run this on your laptop, bot stays alive until you close terminal
"""
import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ========== CONFIGURATION ==========
# Your storage channel (private)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
STORAGE_CHANNEL_ID = int(os.environ.get("STORAGE_CHANNEL_ID"))

PUBLIC_CHANNEL = "@thecourseguy1"

# Books data: message_id (from storage channel) maps to book details
# Message ID 2 = Book 1, Message ID 3 = Book 2, etc. (you confirmed order matches)
BOOKS = {
    1: {"msg_id": 2, "title": "Ananda Happiness Without Reason", "author": "Acharya Prashant", "category": "spirituality", "tags": "happiness, spirituality, self-awareness, indian philosophy"},
    2: {"msg_id": 3, "title": "Be the Worst You Can Be", "author": "Charles Saatchi", "category": "psychology", "tags": "human nature, philosophy, dark humor, behavior"},
    3: {"msg_id": 4, "title": "Becoming Supernatural", "author": "Joe Dispenza", "category": "selfhelp", "tags": "manifestation, neuroscience, meditation, consciousness"},
    4: {"msg_id": 5, "title": "Deep Nutrition", "author": "Catherine Shanahan", "category": "health", "tags": "nutrition, traditional food, genetics, wellness"},
    5: {"msg_id": 6, "title": "Atomic Habits", "author": "James Clear", "category": "selfhelp", "tags": "habits, productivity, discipline, improvement"},
    6: {"msg_id": 7, "title": "The Brothers Karamazov", "author": "Fyodor Dostoevsky", "category": "literature", "tags": "russian literature, philosophy, morality, psychology"},
    7: {"msg_id": 8, "title": "Hunting Adeline", "author": "H. D. Carlton", "category": "darkromance", "tags": "thriller, romance, suspense, psychological"},
    8: {"msg_id": 9, "title": "I'll Make You an Offer You Can't Refuse", "author": "Michael Franzese", "category": "business", "tags": "mafia, business, entrepreneurship, real stories"},
    9: {"msg_id": 10, "title": "Karma", "author": "Acharya Prashant", "category": "spirituality", "tags": "karma, philosophy, spirituality, self-awareness"},
    10: {"msg_id": 11, "title": "Main Mrityu Sikhata Hu", "author": "Osho", "category": "spirituality", "tags": "death, meditation, consciousness, philosophy"},
    11: {"msg_id": 12, "title": "Quiet", "author": "Susan Cain", "category": "psychology", "tags": "introverts, personality, psychology, social behavior"},
    12: {"msg_id": 13, "title": "Shekhar Ek Jeevani Part-1", "author": "Agyeya", "category": "literature", "tags": "hindi literature, existentialism, classic, indian novel"},
    13: {"msg_id": 14, "title": "Siddhartha", "author": "Hermann Hesse", "category": "philosophy", "tags": "enlightenment, spirituality, journey, buddhism"},
    14: {"msg_id": 15, "title": "Sophie Ka Sansar", "author": "Jostein Gaarder", "category": "philosophy", "tags": "western philosophy, education, fiction, philosophy history"},
    15: {"msg_id": 16, "title": "The 30-Second Seduction", "author": "Unknown", "category": "dating", "tags": "attraction, seduction, psychology, relationships"},
    16: {"msg_id": 17, "title": "The Alchemist", "author": "Paulo Coelho", "category": "literature", "tags": "dreams, journey, spirituality, inspiration"},
    17: {"msg_id": 18, "title": "The Almanack of Naval Ravikant", "author": "Eric Jorgenson", "category": "selfhelp", "tags": "wealth, happiness, startups, philosophy"},
    18: {"msg_id": 19, "title": "The Secret of Joyful Relationships", "author": "Acharya Prashant", "category": "relationships", "tags": "relationships, awareness, spirituality, emotions"},
    19: {"msg_id": 20, "title": "Your Heart's Deepest Desire", "author": "Acharya Prashant", "category": "spirituality", "tags": "inner peace, desire, self-discovery, consciousness"},
    20: {"msg_id": 21, "title": "Gunahon Ka Devta", "author": "Dharamvir Bharati", "category": "literature", "tags": "hindi literature, romance, tragedy, classic"},
}

# Categories for browsing
CATEGORIES = {
    "spirituality": [1, 9, 10, 18, 19],
    "selfhelp": [3, 5, 17],
    "literature": [6, 12, 16, 20],
    "psychology": [2, 11],
    "philosophy": [13, 14],
    "health": [4],
    "business": [8],
    "dating": [15],
    "darkromance": [7],
    "relationships": [18],
}

# ========== BOT HANDLERS ==========
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message when /start is issued."""
    keyboard = [
        [InlineKeyboardButton("📚 All Free Books", callback_data='free')],
        [InlineKeyboardButton("🔍 Search Book", callback_data='search')],
        [InlineKeyboardButton("📂 Browse by Category", callback_data='browse')],
        [InlineKeyboardButton("ℹ️ About", callback_data='about')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"📖 *Welcome to The Course Guy Library*\n\n"
        f"🎉 *20 Books Available — ALL FREE* 🎉\n\n"
        f"• Literature • Self-Help • Spirituality • Psychology\n"
        f"• Philosophy • Hindi Classics • And more\n\n"
        f"Join our channel: {PUBLIC_CHANNEL}\n\n"
        f"👇 *Get started:*",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def free_books(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all free books."""
    query = update.callback_query
    if query:
        await query.answer()
    
    book_list = []
    for idx, book in BOOKS.items():
        book_list.append(f"*{idx}.* {book['title']} — {book['author']} (_{book['category']}_)\n   `/get {idx}`")
    
    message = f"📚 *All Free Books ({len(BOOKS)} titles)*\n\n" + "\n".join(book_list) + "\n\n📝 *Usage:* Type `/get [number]` to download\nExample: `/get 5` for Atomic Habits"
    
    if query:
        await query.edit_message_text(message, parse_mode='Markdown')
    else:
        await update.message.reply_text(message, parse_mode='Markdown')

async def get_book(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send the requested book from storage channel."""
    if not context.args:
        await update.message.reply_text("Usage: `/get [book_number]`\nExample: `/get 5`", parse_mode='Markdown')
        return
    
    try:
        book_num = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Please provide a valid number.\nExample: `/get 5`", parse_mode='Markdown')
        return
    
    if book_num not in BOOKS:
        await update.message.reply_text(f"Book number {book_num} not found. Use `/free` to see available books.", parse_mode='Markdown')
        return
    
    book = BOOKS[book_num]
    
    # Send "sending" message
    await update.message.reply_text(f"📚 *{book['title']}*\nby {book['author']}\n\nSending file...", parse_mode='Markdown')
    
    try:
        # Forward the file from storage channel to user
        await context.bot.forward_message(
            chat_id=update.effective_chat.id,
            from_chat_id=STORAGE_CHANNEL_ID,
            message_id=book['msg_id']
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error sending file. Please try again or contact @thecourseguy1.\n\nError: {str(e)}")

async def search_books(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Search books by title, author, category, or tags."""
    if not context.args:
        await update.message.reply_text("🔍 *Search*\n\nUsage: `/search [keyword]`\nExample: `/search habits`", parse_mode='Markdown')
        return
    
    query = " ".join(context.args).lower()
    results = []
    
    for idx, book in BOOKS.items():
        if (query in book['title'].lower() or 
            query in book['author'].lower() or 
            query in book['category'].lower() or 
            query in book['tags'].lower()):
            results.append(f"*{idx}.* {book['title']} — {book['author']} (_{book['category']}_)\n   `/get {idx}`")
    
    if results:
        await update.message.reply_text(f"🔍 *Search results for:* '{query}'\n\n" + "\n".join(results[:10]), parse_mode='Markdown')
    else:
        await update.message.reply_text(f"❌ No results for '{query}'. Try `/free` to see all books.", parse_mode='Markdown')

async def browse_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show category selection menu."""
    query = update.callback_query
    if query:
        await query.answer()
    
    keyboard = []
    for cat in CATEGORIES.keys():
        keyboard.append([InlineKeyboardButton(f"📁 {cat.capitalize()}", callback_data=f"cat_{cat}")])
    keyboard.append([InlineKeyboardButton("« Back", callback_data='back_to_start')])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if query:
        await query.edit_message_text("📂 *Browse by Category*\n\nSelect a category:", reply_markup=reply_markup, parse_mode='Markdown')
    else:
        await update.message.reply_text("📂 *Browse by Category*\n\nSelect a category:", reply_markup=reply_markup, parse_mode='Markdown')

async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show books in selected category."""
    query = update.callback_query
    await query.answer()
    
    category = query.data.replace("cat_", "")
    book_ids = CATEGORIES.get(category, [])
    
    if not book_ids:
        await query.edit_message_text(f"No books found in {category}.")
        return
    
    book_list = []
    for idx in book_ids:
        book = BOOKS[idx]
        book_list.append(f"*{idx}.* {book['title']} — {book['author']}\n   `/get {idx}`")
    
    message = f"📁 *Category: {category.capitalize()}*\n\n" + "\n".join(book_list) + "\n\n📝 Use `/get [number]` to download"
    
    # Add back button
    keyboard = [[InlineKeyboardButton("« Back to Categories", callback_data='browse')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(message, parse_mode='Markdown', reply_markup=reply_markup)

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """About the bot."""
    query = update.callback_query
    if query:
        await query.answer()
    
    message = (
        f"ℹ️ *About This Bot*\n\n"
        f"📚 *The Course Guy Library*\n"
        f"• 20+ free books\n"
        f"• Literature, Self-Help, Spirituality\n"
        f"• Hindi & English titles\n\n"
        f"🔮 *Coming Soon:*\n"
        f"• Premium courses (₹99-499)\n"
        f"• Concierge service (find any book)\n"
        f"• Software & tools\n\n"
        f"📢 *Join updates:* {PUBLIC_CHANNEL}\n"
        f"👤 *Contact:* @thecourseguy1\n\n"
        f"📝 *Usage:* `/free` to see all books\n"
        f"`/search [keyword]` to find\n"
        f"`/get [number]` to download"
    )
    
    keyboard = [[InlineKeyboardButton("« Back", callback_data='back_to_start')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if query:
        await query.edit_message_text(message, parse_mode='Markdown', reply_markup=reply_markup)
    else:
        await update.message.reply_text(message, parse_mode='Markdown')

async def back_to_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Return to main menu."""
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("📚 All Free Books", callback_data='free')],
        [InlineKeyboardButton("🔍 Search Book", callback_data='search')],
        [InlineKeyboardButton("📂 Browse by Category", callback_data='browse')],
        [InlineKeyboardButton("ℹ️ About", callback_data='about')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        f"📖 *Welcome to The Course Guy Library*\n\n"
        f"🎉 *20 Books Available — ALL FREE* 🎉\n\n"
        f"• Literature • Self-Help • Spirituality • Psychology\n"
        f"• Philosophy • Hindi Classics • And more\n\n"
        f"Join our channel: {PUBLIC_CHANNEL}\n\n"
        f"👇 *Get started:*",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def handle_search_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle search button - prompt user for search term."""
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "🔍 *Search Books*\n\n"
        "Type `/search [your keyword]`\n\n"
        "Examples:\n"
        "• `/search habits`\n"
        "• `/search dostoevsky`\n"
        "• `/search spirituality`\n\n"
        "Or type your keyword below:",
        parse_mode='Markdown'
    )

# ========== MAIN ==========
def main():
    """Start the bot."""
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("free", free_books))
    app.add_handler(CommandHandler("get", get_book))
    app.add_handler(CommandHandler("search", search_books))
    
    # Callback handlers for inline buttons
    app.add_handler(CallbackQueryHandler(free_books, pattern='^free$'))
    app.add_handler(CallbackQueryHandler(handle_search_callback, pattern='^search$'))
    app.add_handler(CallbackQueryHandler(browse_categories, pattern='^browse$'))
    app.add_handler(CallbackQueryHandler(about, pattern='^about$'))
    app.add_handler(CallbackQueryHandler(back_to_start, pattern='^back_to_start$'))
    app.add_handler(CallbackQueryHandler(show_category, pattern='^cat_'))
    
    print("🤖 Bot is running... Press Ctrl+C to stop")
    print(f"📚 Bot username: @thefileskeeperbot")
    print(f"📢 Public channel: @thecourseguy1")
    print(f"💾 Storage channel ID: {STORAGE_CHANNEL_ID}")
    print(f"📖 Loaded {len(BOOKS)} books")
    
    app.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == "__main__":
    main()

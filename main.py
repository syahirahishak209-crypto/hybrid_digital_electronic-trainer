import PyPDF2
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from openai import OpenAI
import os
import asyncio

# 🧠 Load notes from the PDF file
def load_notes_from_pdf(pdf_path):
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        notes_text = "\n".join([page.extract_text() for page in reader.pages])
    return notes_text

notes_text = load_notes_from_pdf("WITCH DEBOUNCE.pdf")

# 🔐 API keys from environment variables
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
BOT_TOKEN = os.getenv("BOT_TOKEN")

# 🧠 Set up Groq client
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# 💬 AI answer function
def ask_question(question):
    messages = [
        {"role": "system", "content": "You are a helpful digital trainer. Use the following notes to answer student questions."},
        {"role": "user", "content": f"Notes:\n{notes_text}\n\nQuestion: {question}"}
    ]
    response = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=messages
    )
    return response.choices[0].message.content

# /start command handler
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Haii everyone! 👋 I'm your hybrid digital trainer 🤖\n\n"
        "You can ask me anything based on our module. Just type your question below!"
    )

# Handle regular messages
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_question = update.message.text
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    await asyncio.sleep(1.5)
    answer = ask_question(user_question)
    await update.message.reply_text(answer)

# Main entry point for bot
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
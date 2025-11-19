import requests
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# ==========================================
ADMIN_ID = 6281757332   # <-- Replace with your Telegram User ID
API_URL = "https://demon.taitanx.workers.dev/?mobile="

APPROVED_FILE = "approved_users.txt"
APPROVED_USERS = set()
# ==========================================


def load_users():
    if os.path.exists(APPROVED_FILE):
        with open(APPROVED_FILE, "r") as f:
            for line in f:
                uid = line.strip()
                if uid.isdigit():
                    APPROVED_USERS.add(int(uid))


def save_users():
    with open(APPROVED_FILE, "w") as f:
        for uid in APPROVED_USERS:
            f.write(str(uid) + "\n")


def is_allowed(user_id):
    return user_id == ADMIN_ID or user_id in APPROVED_USERS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_allowed(user_id):
        await update.message.reply_text("Access Denied.\nWait for approval.")
        return

    await update.message.reply_text("Welcome.\nSend any number to search.")


async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id != ADMIN_ID:
        await update.message.reply_text("Only owner can approve users.")
        return

    if len(context.args) == 0:
        await update.message.reply_text("Usage: /approve <user_id>")
        return

    uid = int(context.args[0])
    APPROVED_USERS.add(uid)
    save_users()

    await update.message.reply_text(f"User {uid} approved permanently.")


async def remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id != ADMIN_ID:
        await update.message.reply_text("Only owner can remove users.")
        return

    if len(context.args) == 0:
        await update.message.reply_text("Usage: /remove <user_id>")
        return

    uid = int(context.args[0])

    if uid in APPROVED_USERS:
        APPROVED_USERS.remove(uid)
        save_users()
        await update.message.reply_text(f"User {uid} removed permanently.")
    else:
        await update.message.reply_text("User was not approved.")


async def search_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_allowed(user_id):
        await update.message.reply_text("Access Denied.")
        return

    number = update.message.text.strip()

    if not number.isdigit():
        await update.message.reply_text("Send only numbers.")
        return

    await update.message.reply_text("Searching...")

    try:
        api_response = requests.get(API_URL + number).json()

        if "data" not in api_response or not api_response["data"]:
            await update.message.reply_text("No data found.")
            return

        for item in api_response["data"]:
            text = f"""
Mobile: {item.get('mobile','N/A')}
Name: {item.get('name','N/A')}
Father: {item.get('fname','N/A')}
Address: {item.get('address','N/A')}
Alternate: {item.get('alt','N/A')}
Circle: {item.get('circle','N/A')}
ID: {item.get('id','N/A')}

Made by @Atinnn_00
"""
            await update.message.reply_text(text)

    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


def main():
    load_users()

    app = ApplicationBuilder().token("8271388990:AAEkq1gfMoFXvVftA-SJAb4ZeTF7K873lWo").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CommandHandler("remove", remove))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_number))

    print("Bot Running...")
    app.run_polling()


if __name__ == "__main__":
    main()

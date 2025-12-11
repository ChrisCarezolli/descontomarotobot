import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# === CONFIGURAÇÕES ===
TOKEN = os.getenv("8366050335:AAHDmU1CfGdPXtDeCs_ox-MXE_TlW8EZ3uE")
CANAL_MONITORADO = "@descontomaroto"  # seu canal público
ARQUIVO = "monitoramento.json"

# === BANCO DE DADOS ===
def carregar_dados():
    if not os.path.exists(ARQUIVO):
        return {}
    with open(ARQUIVO, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_dados(dados):
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

dados = carregar_dados()

# === COMANDOS ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Olá! Eu sou o bot de monitoramento do canal Desconto Maroto.\n\n"
        "Quando você cadastrar palavras, eu te aviso no privado sempre que elas "
        "aparecerem no canal @descontomaroto.\n\n"
        "📌 Comandos disponíveis:\n"
        "/add palavra — Registrar palavra para monitorar\n"
        "/remove palavra — Remover palavra\n"
        "/listar — Ver suas palavras cadastradas\n"
        "/help — Ajuda"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def add_palavra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)

    if len(context.args) == 0:
        return await update.message.reply_text("❗ Use: /add palavra")

    palavra = " ".join(context.args).lower()
    if user_id not in dados:
        dados[user_id] = []

    if palavra in dados[user_id]:
        return await update.message.reply_text("⚠ Essa palavra já foi cadastrada.")

    dados[user_id].append(palavra)
    salvar_dados(dados)
    await update.message.reply_text(f"✅ Palavra registrada: *{palavra}*", parse_mode="Markdown")

async def remove_palavra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)

    if len(context.args) == 0:
        return await update.message.reply_text("❗ Use: /remove palavra")

    palavra = " ".join(context.args).lower()
    if user_id not in dados or palavra not in dados[user_id]:
        return await update.message.reply_text("🔍 Essa palavra não está cadastrada.")

    dados[user_id].remove(palavra)
    salvar_dados(dados)
    await update.message.reply_text(f"🗑 Palavra removida: *{palavra}*", parse_mode="Markdown")

async def listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    if user_id not in dados or len(dados[user_id]) == 0:
        return await update.message.reply_text("📭 Você não cadastrou nenhuma palavra ainda.")

    lista = "\n".join([f"• {p}" for p in dados[user_id]])
    await update.message.reply_text(f"📌 *Suas palavras cadastradas:*\n{lista}", parse_mode="Markdown")

# === MONITORAMENTO DE MENSAGENS DO CANAL ===
async def monitorar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    chat = update.effective_chat

    # Garante monitoramento SOMENTE do seu canal
    if chat.username != CANAL_MONITORADO.replace("@", ""):
        return

    texto = msg.text.lower() if msg.text else ""
    for user_id, palavras in dados.items():
        for palavra in palavras:
            if palavra in texto:
                try:
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=(
                            f"🔔 *Alerta!*\n"
                            f"A palavra **{palavra}** apareceu no canal {CANAL_MONITORADO}:\n\n"
                            f"💬 _{msg.text}_"
                        ),
                        parse_mode="Markdown"
                    )
                except:
                    pass  # usuário não iniciou o bot no PV

# === INICIAR BOT ===
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("add", add_palavra))
    app.add_handler(CommandHandler("remove", remove_palavra))
    app.add_handler(CommandHandler("listar", listar))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), monitorar))

    print("Bot iniciado...")
    app.run_polling()
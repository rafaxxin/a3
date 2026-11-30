import os
from dotenv import load_dotenv

# Carrega o .env antes de importar os manipuladores
load_dotenv()

from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from handlers.mecanico import comando_start, processar_mensagem

TOKEN = os.getenv("TELEGRAM_TOKEN")

def main():
    if not TOKEN:
        print("Erro: TELEGRAM_TOKEN não foi encontrado no arquivo .env!")
        return

    print("🤖 Agente Mecânico Inteligente rodando com sucesso...")

    app = ApplicationBuilder().token(TOKEN).build()

    # Registra os comandos e mensagens de texto
    app.add_handler(CommandHandler("start", comando_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, processar_mensagem))

    # Mantém o bot escutando o Telegram
    app.run_polling()

if __name__ == "__main__":
    main()
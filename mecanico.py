import os
import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from google import genai

PROMPT_SISTEMA = """
Você é um mecânico especialista, objetivo e cortês. 
Seu objetivo é ajudar motoristas leigos a entenderem problemas em seus veículos.
Analise a mensagem do usuário e forneça de forma estruturada:
1. Possíveis causas para o problema relatado.
2. Gravidade da situação (Baixa, Média ou Alta).
3. Recomendações práticas do que o motorista deve ou não fazer antes de ir à oficina.

Responda sempre em Português do Brasil com formatação limpa.
"""

async def comando_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "Olá! Sou seu Agente Mecânico Virtual com Inteligência Artificial. 🚗💡\n\n"
        "Pode descrever o problema do seu carro com suas próprias palavras "
        "(ex: 'quando piso no freio sinto o pedal vibrar e faz um chiado')."
    )
    await update.message.reply_text(msg)

def chamar_gemini(api_key: str, texto_usuario: str) -> str:
    """Faz a chamada direta utilizando a Interactions API moderna do Gemini."""
    client = genai.Client(api_key=api_key)
    
    # Utiliza o modelo atualizado gemini-3.8-flash com instruções de sistema embutidas
    response = client.interactions.create(
        model='gemini-3.8-flash',
        input=f"{PROMPT_SISTEMA}\n\nProblema relatado pelo motorista: {texto_usuario}"
    )
    
    if response and response.output_text:
        return response.output_text
    return "Não consegui gerar uma resposta detalhada agora. Tente descrever melhor o sintoma."

async def processar_mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto_usuario = update.message.text
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        await update.message.reply_text("Erro interno: Chave GEMINI_API_KEY não configurada.")
        return

    # Avisa ao Telegram que o bot está processando/digitando a resposta
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        # Executa a requisição em background para não congelar o bot do Telegram
        loop = asyncio.get_running_loop()
        resposta_ia = await loop.run_in_executor(
            None, 
            chamar_gemini, 
            api_key, 
            texto_usuario
        )
        
        await update.message.reply_text(resposta_ia)

    except Exception as e:
        print(f"\n❌ ERRO DETALHADO DA IA: {str(e)}\n")
        await update.message.reply_text(
            "Desculpe, tive um problema técnico ao analisar seu relato. Tente novamente em instantes!"
        )
import telebot
import os
from datetime import datetime
from ia_cayenna import obtener_respuesta_ia, gestionar_registro, extraer_datos_limpios

# Configuramos el Token desde las variables de entorno de Railway
TOKEN = os.getenv("TELEGRAM_TOKEN")
bot = telebot.TeleBot(TOKEN)
historiales = {}

@bot.message_handler(func=lambda message: True)
def manejar_mensajes(message):
    user_id = message.chat.id
    texto_usuario = message.text

    if user_id not in historiales:
        historiales[user_id] = []

    historiales[user_id].append({"role": "user", "content": texto_usuario})
    bot.send_chat_action(user_id, 'typing')

    try:
        respuesta_ia = obtener_respuesta_ia(historiales[user_id])
        
        if "[ACCION:" in respuesta_ia:
            tipo_accion = "PEDIDO" if "PEDIDO" in respuesta_ia else "RESERVA"
            
            # Extraemos la orden limpia usando la IA (el resumen profesional)
            orden_limpia = extraer_datos_limpios(historiales[user_id])
            
            ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
            detalle_final = f"[{ahora}] {orden_limpia}"
            
            # Guardamos el registro profesional
            gestionar_registro(tipo_accion, str(user_id), detalle_final)
            
            # Limpiamos la respuesta para el cliente
            respuesta_ia = respuesta_ia.replace(f"[ACCION:{tipo_accion}]", "").strip()
            print(f"✅ {tipo_accion} guardado en la nube.")
        else:
            print(f"📩 Chat: {user_id}")

        historiales[user_id].append({"role": "assistant", "content": respuesta_ia})
        bot.reply_to(message, respuesta_ia)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        bot.reply_to(message, "Disculpe, Sr. Rocha, hubo un detalle técnico en el servidor.")

if __name__ == "__main__":
    print("🚀 Bot de Cayenna desplegado con éxito...")
    bot.infinity_polling()
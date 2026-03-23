from rivescript import RiveScript
import os

bot = RiveScript(utf8=True)
archivo = "conversacion.riv"

if os.path.exists(archivo):
    bot.load_file(archivo)
    bot.sort_replies()
    print("✅ Reglas cargadas.")
else:
    print(f"❌ No se encuentra: {archivo}")

def obtener_respuesta(mensaje):
    return bot.reply("localuser", mensaje)

if __name__ == "__main__":
    while True:
        user_input = input("Usted: ")
        if user_input.lower() == "salir":
            break
        print(f"Rosh: {obtener_respuesta(user_input)}")
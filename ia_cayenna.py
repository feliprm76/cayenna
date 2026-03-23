import json
import os
from groq import Groq

# Configuración de seguridad para la nube
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
# Ruta para el volumen de persistencia en Railway
DB_FILE = "/app/data/reservaciones.json"

def gestionar_registro(tipo, nombre, detalle):
    # Crear carpeta si no existe (seguridad para volúmenes)
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w') as f: json.dump([], f)
    
    try:
        with open(DB_FILE, 'r') as f:
            datos = json.load(f)
    except:
        datos = []

    nueva_entrada = {
        "tipo": tipo,
        "usuario": nombre,
        "detalle": detalle.replace("\n", " ").strip()
    }
    
    datos.append(nueva_entrada)
    with open(DB_FILE, 'w') as f:
        json.dump(datos, f, indent=4)
    return True

def extraer_datos_limpios(historial):
    system_prompt = {
        "role": "system", 
        "content": "Analiza la charla y extrae SOLO: Nombre, Platillos, Cantidad, Hora y Método de pago. Responde en formato de lista corta. Si falta un dato, pon 'No especificado'."
    }
    try:
        mensajes_para_resumir = [system_prompt] + historial[-10:]
        chat_completion = client.chat.completions.create(
            messages=mensajes_para_resumir,
            model="llama-3.1-8b-instant",
            temperature=0.1,
        )
        return chat_completion.choices[0].message.content.strip()
    except:
        return "Error al extraer datos de la orden."

def obtener_respuesta_ia(lista_mensajes):
    system_prompt = {
        "role": "system", 
        "content": """
            Eres el Capitán de Meseros de 'Cayenna'. 
            Tu tono es formal, profesional y directo.

            PROTOCOLO DE PEDIDO:
            1. Si no sabes el nombre del cliente, pregúntalo amablemente.
            2. Para un pedido completo necesitas: Nombre, Platillos y confirmar que es 'PARA RECOGER'.
            3. No preguntes si es domicilio o para llevar, usa: "¿Gusta que preparemos su pedido para recoger?".
            4. Si falta la hora o algún detalle, pídelo de forma natural.

            MENÚ Y PRECIOS:
            - Aguachile de Callo de Hacha: $450
            - Tacos de Filete con Tuétano: $380
            - Salmón a la Leña: $520
            - Rib Eye (400g): $890
            - Pastel de Chocolate: $190

            REGLAS DE ORO:
            - VIP: Si es 'Luis Rocha' o 'James', trátalo como el dueño: "Sr. Rocha".
            - CIERRE: Solo con datos claros, confirma el resumen y añade: [ACCION:PEDIDO] o [ACCION:RESERVA].
        """
    }

    try:
        mensajes_completos = [system_prompt] + lista_mensajes
        chat_completion = client.chat.completions.create(
            messages=mensajes_completos,
            model="llama-3.1-8b-instant",
            temperature=0.6,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        print(f"Error Groq: {e}")
        return "Una disculpa, caballero. Mi sistema presenta una demora. ¿Podría repetir?"
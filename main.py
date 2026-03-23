from fastapi import FastAPI
from pydantic import BaseModel
from conversacion import obtener_respuesta 

app = FastAPI()

class Consulta(BaseModel):
    mensaje: str

@app.get("/")
def inicio():
    return {"mensaje": "API de Cayenna lista para recibir comensales ✨"}

@app.post("/chat")
def chat_bot(consulta: Consulta):
    respuesta_bot = obtener_respuesta(consulta.mensaje)
    
    return {
        "usuario": consulta.mensaje,
        "respuesta_rosh": respuesta_bot
    }
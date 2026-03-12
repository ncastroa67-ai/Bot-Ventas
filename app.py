# ============================================================
# app.py — Servidor Flask + Webhook Twilio
# ============================================================
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from models import crear_tablas
from bot import procesar_mensaje_cliente

app = Flask(__name__)

# Inicializar BD al arrancar
crear_tablas()

@app.route("/whatsapp", methods=["POST"])
def webhook():
    """Recibe mensajes de Twilio WhatsApp"""
    telefono = request.values.get("From", "")
    mensaje  = request.values.get("Body", "").strip()

    # Ignorar multimedia
    if int(request.values.get("NumMedia", 0)) > 0:
        resp = MessagingResponse()
        resp.message("Lo siento, solo proceso mensajes de texto. Escribe *hola* para ver el catálogo.")
        return str(resp)

    print(f"📩 Mensaje de {telefono}: {mensaje}")

    respuesta = procesar_mensaje_cliente(telefono, mensaje)

    resp = MessagingResponse()
    resp.message(respuesta)
    return str(resp)

@app.route("/", methods=["GET"])
def health():
    return "🤖 Bot de Ventas activo", 200

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 Bot de ventas corriendo en puerto {port}")
    app.run(host="0.0.0.0", port=port)

# ============================================================
# config.py — Configuración central del sistema
# ============================================================
import os

# Twilio (mismas credenciales que el bot de agenda)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN  = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_NUMBER      = os.getenv("TWILIO_NUMBER", "whatsapp:+14155238886")  # Número Twilio

# Tu número personal (recibirá las alertas de compra)
VENDEDOR_WHATSAPP  = os.getenv("VENDEDOR_WHATSAPP", "whatsapp:+56912345678")

# Token para verificar el webhook (cualquier texto)
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "mi_token_secreto")

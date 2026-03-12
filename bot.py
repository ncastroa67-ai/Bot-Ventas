# ============================================================
# bot.py — Lógica del bot: conversación, detección de compra
# ============================================================
from twilio.rest import Client
from datetime import datetime
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_NUMBER, VENDEDOR_WHATSAPP
from database import obtener_productos, obtener_producto_por_id, obtener_o_crear_cliente, registrar_interes

# Sesiones en memoria: { telefono: { "estado": ..., "producto_id": ... } }
sesiones = {}

# ── Envío de mensajes ────────────────────────────────────────

def enviar_mensaje_whatsapp(telefono, texto):
    """Envía un mensaje usando Twilio WhatsApp"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(
            from_=TWILIO_NUMBER,
            to=f"whatsapp:{telefono}" if not telefono.startswith("whatsapp:") else telefono,
            body=texto
        )
        return True
    except Exception as e:
        print(f"⚠️ Error al enviar mensaje: {e}")
        return False

# ── Detección de intención de compra ────────────────────────

def detectar_intencion_compra(mensaje):
    """Retorna True si el mensaje indica intención de compra"""
    palabras_clave = ["sí", "si", "quiero", "comprar", "lo quiero", "dale", "ok", "1"]
    return any(p in mensaje.strip().lower() for p in palabras_clave)

# ── Menú de productos ────────────────────────────────────────

def generar_menu_productos():
    """Genera el texto del menú con los productos de la BD"""
    productos = obtener_productos()
    if not productos:
        return "Lo sentimos, no hay productos disponibles en este momento."

    numeros = ["1️⃣","2️⃣","3️⃣","4️⃣","5️⃣","6️⃣","7️⃣","8️⃣","9️⃣"]
    menu = "👋 Hola, gracias por escribir.\n\nEstos son nuestros productos disponibles:\n\n"
    for i, p in enumerate(productos):
        emoji = numeros[i] if i < len(numeros) else f"{i+1}."
        menu += f"{emoji} {p['nombre']} — ${p['precio']:,.0f}\n".replace(",", ".")
    menu += "\nResponde con el *número* del producto que te interesa."
    return menu

# ── Procesamiento principal del mensaje ─────────────────────

def procesar_mensaje_cliente(telefono, mensaje):
    """Maneja toda la lógica de conversación del bot"""
    mensaje      = mensaje.strip()
    sesion       = sesiones.get(telefono, {"estado": "inicio", "producto_id": None})
    estado_actual = sesion["estado"]

    # ── inicio → mostrar catálogo ────────────────────────────
    if estado_actual == "inicio":
        sesiones[telefono] = {"estado": "esperando_seleccion", "producto_id": None}
        return generar_menu_productos()

    # ── esperando selección de producto ─────────────────────
    elif estado_actual == "esperando_seleccion":
        productos = obtener_productos()
        if mensaje.isdigit():
            indice = int(mensaje) - 1
            if 0 <= indice < len(productos):
                producto = productos[indice]
                sesiones[telefono] = {"estado": "esperando_confirmacion", "producto_id": producto["id"]}
                precio_fmt = f"${producto['precio']:,.0f}".replace(",", ".")
                return (
                    f"📦 *{producto['nombre']}*\n"
                    f"💰 Precio: {precio_fmt}\n"
                    f"📝 {producto['descripcion']}\n\n"
                    f"¿Quieres comprar?\n"
                    f"1️⃣ Sí, quiero comprar\n"
                    f"2️⃣ Tengo una pregunta"
                )
        return "Por favor responde con el *número* del producto.\n\n" + generar_menu_productos()

    # ── esperando confirmación de compra ─────────────────────
    elif estado_actual == "esperando_confirmacion":
        producto_id = sesion.get("producto_id")
        producto    = obtener_producto_por_id(producto_id) if producto_id else None

        if detectar_intencion_compra(mensaje):
            cliente_id = obtener_o_crear_cliente(telefono)
            registrar_interes(cliente_id, producto_id)
            nombre_producto = producto["nombre"] if producto else "desconocido"
            notificar_vendedor(telefono, nombre_producto)
            sesiones[telefono] = {"estado": "inicio", "producto_id": None}
            return (
                "¡Excelente! 🎉\n\n"
                "Un vendedor se pondrá en contacto contigo en breve.\n\n"
                "¡Gracias por tu interés! 😊"
            )

        elif "2" in mensaje or "pregunta" in mensaje.lower():
            sesiones[telefono] = {"estado": "inicio", "producto_id": None}
            return (
                "Con gusto te ayudamos. 😊\n\n"
                "Un vendedor te contactará pronto.\n\n"
                "Escribe *hola* para ver el catálogo de nuevo."
            )

        return "Por favor responde *1* para comprar o *2* si tienes una pregunta."

    # ── estado desconocido → reiniciar ───────────────────────
    else:
        sesiones[telefono] = {"estado": "inicio", "producto_id": None}
        return generar_menu_productos()

# ── Notificación al vendedor ─────────────────────────────────

def notificar_vendedor(telefono_cliente, nombre_producto):
    """Avisa al vendedor por consola y por WhatsApp"""
    hora = datetime.now().strftime("%d/%m/%Y %H:%M")
    mensaje = (
        f"🔔 *NUEVO CLIENTE INTERESADO*\n\n"
        f"📱 Número: {telefono_cliente}\n"
        f"📦 Producto: {nombre_producto}\n"
        f"🕐 Hora: {hora}\n\n"
        f"Entra a WhatsApp y continúa la conversación."
    )
    print(f"\n{'='*40}\n{mensaje}\n{'='*40}\n")

    if VENDEDOR_WHATSAPP and "56912345678" not in VENDEDOR_WHATSAPP:
        enviar_mensaje_whatsapp(VENDEDOR_WHATSAPP, mensaje)

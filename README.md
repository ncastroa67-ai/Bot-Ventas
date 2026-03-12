# Bot de Ventas WhatsApp

Bot automático que atiende clientes y notifica al vendedor cuando alguien quiere comprar.

---

## Instalación

```bash
pip install -r requirements.txt
```

---

## Configuración

Edita `config.py` con tus credenciales de Meta:

```python
WHATSAPP_TOKEN    = "tu_token"          # Token temporal de Meta
PHONE_NUMBER_ID   = "tu_phone_id"       # ID del número de WhatsApp
VERIFY_TOKEN      = "mi_token_secreto"  # Cualquier texto (tú lo inventas)
VENDEDOR_WHATSAPP = "56912345678"       # Tu número sin "+"
```

---

## Correr el servidor

```bash
python app.py
```

Para exponer al exterior (pruebas locales) usa **ngrok**:
```bash
ngrok http 5000
```
Copia la URL que te da ngrok (ej: `https://abc123.ngrok.io`)

---

## Configurar Webhook en Meta

1. Ve a [developers.facebook.com](https://developers.facebook.com)
2. Tu App → WhatsApp → Configuración → Webhooks
3. URL del webhook: `https://abc123.ngrok.io/webhook`
4. Token de verificación: el mismo que pusiste en `VERIFY_TOKEN`
5. Suscribirse a: `messages`

---

## Probar con curl

**Simular mensaje de cliente:**
```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "entry": [{
      "changes": [{
        "value": {
          "messages": [{
            "from": "56912345678",
            "type": "text",
            "text": {"body": "hola"}
          }]
        }
      }]
    }]
  }'
```

**Probar verificación del webhook:**
```bash
curl "http://localhost:5000/webhook?hub.mode=subscribe&hub.verify_token=mi_token_secreto&hub.challenge=test123"
```

---

## Flujo del bot

```
Cliente escribe → Bot muestra catálogo
Cliente elige número → Bot muestra producto + precio
Cliente dice "sí" → Se registra en BD + Vendedor recibe alerta
```

---

## Estructura del proyecto

```
project/
├── app.py          # Servidor Flask + Webhook
├── bot.py          # Lógica de conversación
├── database.py     # Funciones de base de datos
├── models.py       # Creación de tablas y datos iniciales
├── config.py       # Credenciales y configuración
├── requirements.txt
└── ventas.db       # SQLite (se crea automáticamente)
```

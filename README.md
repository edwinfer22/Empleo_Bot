# 🚀 Buscador de Empleos Junior - Notificador Multi-Plataforma

Este proyecto es una herramienta avanzada de automatización diseñada para encontrar vacantes de tecnología nivel **Junior** y **Remoto** en múltiples plataformas, notificando al usuario en tiempo real vía **Telegram** y **Correo Electrónico**.

## 🛠️ Funcionalidades

- **Búsqueda Multi-Portal:** Escanea simultáneamente en:
  - **Locales:** El Empleo y Computrabajo (enfocado en Bogotá/Colombia).
  - **Globales:** LinkedIn, Indeed, Glassdoor y GetOnBrd.
- **Programación Estratégica:** El bot realiza búsquedas automáticas en los horarios de mayor afluencia de vacantes (8:30 AM, 11:30 AM, 2:30 PM y 5:30 PM).
- **Filtro de Duplicados:** Evita notificaciones repetidas mediante un historial local (`seen_jobs.json`).
- **Doble Notificación:** Recibe alertas en tu chat de Telegram y un resumen detallado en tu correo electrónico.

## 📋 Requisitos Previos

Instala las dependencias necesarias:

```bash
pip install requests beautifulsoup4 schedule python-jobspy pandas
```

## ⚙️ Configuración Inicial

Edita las siguientes variables en `script.py`:

1.  **Telegram:**
    - `TELEGRAM_TOKEN`: Obtenido de [@BotFather](https://t.me/botfather).
    - `CHAT_ID`: Tu ID numérico de [@userinfobot](https://t.me/userinfobot).
2.  **Correo Electrónico:**
    - `USER_EMAIL`: Tu correo de destino (`edwinf.aldanaa@gmail.com`).
    - `EMAIL_SENDER`: Tu correo de Gmail emisor.
    - `EMAIL_PASSWORD`: **Contraseña de Aplicación** de Google (16 dígitos).
3.  **Personalización:**
    - `KEYWORDS`: Lista de términos de búsqueda (Python, Java, React, etc.).

## 🚀 Ejecución

1.  Asegúrate de haberle dado a **"Iniciar"** a tu bot en Telegram.
2.  Inicia el script desde la terminal:
    ```bash
    python script.py
    ```
3.  **Importante:** Mantén PyCharm o la terminal abierta para que el bot pueda ejecutar las búsquedas programadas.

## 📂 Estructura

- `script.py`: Núcleo del bot con lógica de scraping y notificaciones.
- `seen_jobs.json`: Base de datos local de ofertas ya enviadas.
- `README.md`: Documentación del proyecto.

---
*Optimizado para la búsqueda de talento Junior en el mercado de Bogotá y Remoto.*

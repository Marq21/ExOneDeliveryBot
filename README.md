# ExOneDeliveryBot

> Telegram bot for logistics: automates Ozon / Wildberries pickup code collection.
> Processes codes from photos and forwards them to delivery team chats.
> **A commercial product in daily use by ExOne delivery team.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-2CA5E0?logo=telegram&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

🔗 **Sibling project:** [ExOneDel_MAX_Bot](https://github.com/Marq21/ExOneDel_MAX_Bot) — the MAX messenger version (webhooks + Caddy).

## Problem → Solution

**Before:** customers send photos of pickup labels; a dispatcher reads each code,
retypes it and forwards it to the right chat — manual, slow, error-prone.

**After:** the bot extracts the code from the photo, validates it and routes it
to the correct team chat automatically.

The bot receives about two thousand codes a day. It generates barcodes or QR codes and distributes them across twenty chats.

## Features

- 📷 Code recognition from photos (OpenCV pipeline)
- 🔀 Chat routing — each code goes to the right team chat
- 📤 `send_code` flow with validation and user feedback
- ⏱ Grace-time handling for submissions
- 🏬 Pickup-point (office) processing flows
- 🗄 MySQL persistence
- ✅ pytest test suite (`pytest.ini`)
- 🐳 Docker / Docker Compose deployment

## Tech stack

Python · aiogram · OpenCV · MySQL · Docker · pytest

## How it works

```
photo → Telegram update → recognition (OpenCV) → validation
      → routing rules → team chat message → stored in MySQL
```

## Tests

```bash
pytest
```

## Project layout

```
src/            # bot instance, handlers, recognition, routing
tests/          # pytest suite
static/images/  # example photos
```

## Related

- [ExOneDel_MAX_Bot](https://github.com/Marq21/ExOneDel_MAX_Bot) — same domain, MAX messenger, webhook architecture

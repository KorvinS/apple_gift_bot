# 🚀 Развёртывание бота на сервере

## Вариант 1: Развёртывание на VPS (Ubuntu/Debian)

### 1. Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python и зависимостей
sudo apt install python3 python3-pip python3-venv git -y

# Создание директории для бота
mkdir -p ~/bots
cd ~/bots
```

### 2. Установка бота

```bash
# Копирование файлов бота (или git clone)
scp -r apple_gift_bot user@your_server:~/bots/

# На сервере
cd ~/bots/apple_gift_bot

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 3. Настройка переменных окружения

```bash
cp .env.example .env
nano .env
```

Заполните все необходимые поля.

### 4. Создание systemd сервиса

```bash
sudo nano /etc/systemd/system/apple-gift-bot.service
```

Содержимое:

```ini
[Unit]
Description=Apple Gift Cards Telegram Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/home/your_username/bots/apple_gift_bot
Environment=PATH=/home/your_username/bots/apple_gift_bot/venv/bin
ExecStart=/home/your_username/bots/apple_gift_bot/venv/bin/python run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 5. Запуск сервиса

```bash
sudo systemctl daemon-reload
sudo systemctl enable apple-gift-bot
sudo systemctl start apple-gift-bot

# Проверка статуса
sudo systemctl status apple-gift-bot

# Просмотр логов
sudo journalctl -u apple-gift-bot -f
```

## Вариант 2: Развёртывание на Heroku

### 1. Подготовка

```bash
# Установка Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Логин
heroku login

# Создание приложения
heroku create your-bot-name
```

### 2. Настройка

Создайте `Procfile`:

```
worker: python run.py
```

Создайте `runtime.txt`:

```
python-3.11.0
```

### 3. Деплой

```bash
# Установка переменных окружения
heroku config:set BOT_TOKEN=your_token
heroku config:set ADMIN_IDS=your_id
heroku config:set YOOKASSA_SHOP_ID=your_shop_id
heroku config:set YOOKASSA_SECRET_KEY=your_secret_key

# Деплой
git add .
git commit -m "Initial commit"
git push heroku main

# Запуск worker
heroku ps:scale worker=1
```

## Вариант 3: Развёртывание на PythonAnywhere

### 1. Регистрация

Зарегистрируйтесь на [pythonanywhere.com](https://www.pythonanywhere.com)

### 2. Загрузка файлов

```bash
# В консоли PythonAnywhere
git clone https://github.com/your-repo/apple_gift_bot.git
# или загрузите файлы через Files
```

### 3. Настройка окружения

```bash
cd apple_gift_bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Настройка .env

```bash
nano .env
# Заполните переменные
```

### 5. Создание задачи

Перейдите в **Tasks** и создайте новую задачу:

```bash
cd ~/apple_gift_bot && source venv/bin/activate && python run.py
```

## Вариант 4: Docker

### 1. Создание Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "run.py"]
```

### 2. Создание docker-compose.yml

```yaml
version: '3.8'

services:
  bot:
    build: .
    container_name: apple-gift-bot
    restart: always
    env_file:
      - .env
    volumes:
      - ./database:/app/database
```

### 3. Запуск

```bash
# Сборка и запуск
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

## 🔒 Безопасность

1. **Никогда не публикуйте `.env` файл!**
2. Используйте сложные пароли
3. Ограничьте доступ к серверу по SSH
4. Настройте firewall (ufw)
5. Регулярно обновляйте зависимости

## 📊 Мониторинг

### Логи

```bash
# systemd
sudo journalctl -u apple-gift-bot -f

# Docker
docker-compose logs -f
```

### Проверка работы

```bash
# Проверка процесса
ps aux | grep python

# Проверка сетевых соединений
netstat -tulpn | grep python
```

## 🔄 Обновление бота

```bash
cd ~/bots/apple_gift_bot
source venv/bin/activate

# Остановка сервиса
sudo systemctl stop apple-gift-bot

# Обновление кода
git pull  # или загрузка новых файлов

# Обновление зависимостей
pip install -r requirements.txt

# Запуск
sudo systemctl start apple-gift-bot
```

## 🆘 Решение проблем

### Бот не запускается

```bash
# Проверьте логи
sudo journalctl -u apple-gift-bot -n 50

# Проверьте права
ls -la ~/bots/apple_gift_bot/

# Проверьте .env
cat ~/bots/apple_gift_bot/.env
```

### Ошибки базы данных

```bash
# Удаление и пересоздание БД (осторожно!)
rm ~/bots/apple_gift_bot/database/bot.db
sudo systemctl restart apple-gift-bot
```

### Проблемы с платежами

- Проверьте настройки ЮKassa
- Убедитесь, что webhook настроен правильно
- Проверьте логи на наличие ошибок API

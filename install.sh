#!/usr/bin/env bash
# Установка «Журнала репетитора» на чистый сервер Ubuntu одной командой:
#   sudo bash install.sh
# Скрипт ставит Docker, задаёт несколько вопросов, записывает настройки и запускает сайт с HTTPS.
# Повторный запуск безопасен: данные в папке data/ сохраняются, обновляется только код.
set -euo pipefail
cd "$(dirname "$0")"

say()  { printf "\n\033[1;35m▶ %s\033[0m\n" "$*"; }
warn() { printf "\033[1;33m⚠ %s\033[0m\n" "$*"; }

[ "$(id -u)" = 0 ] || { echo "Запустите от root: sudo bash install.sh"; exit 1; }

say "1/5 Docker"
if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
else
  echo "Docker уже установлен"
fi

say "2/5 Адрес сайта"
IP=$(curl -fsS4 https://api.ipify.org 2>/dev/null || curl -fsS4 https://ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')
DEF_DOMAIN="${IP//./-}.sslip.io"
CUR_DOMAIN=$( [ -f .env ] && sed -n 's/^DOMAIN=//p' .env || true )
echo "IP сервера: $IP"
echo "Если своего домена ещё нет, нажмите Enter: сайт заработает по бесплатному адресу $DEF_DOMAIN (HTTPS тоже будет)."
read -r -p "Домен [${CUR_DOMAIN:-$DEF_DOMAIN}]: " DOMAIN
DOMAIN=${DOMAIN:-${CUR_DOMAIN:-$DEF_DOMAIN}}
echo "DOMAIN=$DOMAIN" > .env

say "3/5 Настройки"
ENVF=server/.env
if [ -f "$ENVF" ]; then
  echo "Файл настроек $ENVF уже есть — оставляю его (поменять: nano $ENVF)."
  sed -i "s#^PUBLIC_URL=.*#PUBLIC_URL=https://$DOMAIN#" "$ENVF"
else
  echo "ИИ для генерации уроков и заданий. Ключ YandexGPT можно добавить и позже (nano $ENVF)."
  read -r -p "YANDEX_API_KEY (Enter — пропустить): " YKEY
  YFOLDER=""
  if [ -n "$YKEY" ]; then read -r -p "YANDEX_FOLDER_ID: " YFOLDER; fi
  PROVIDER=yandexgpt
  if [ -z "$YKEY" ]; then PROVIDER=mock; warn "Ключа нет — генерация будет выдавать тестовые заготовки, пока вы не добавите ключ."; fi
  cat > "$ENVF" <<EOF
PUBLIC_URL=https://$DOMAIN
PORT=8080
DATA_DIR=/data
TRUST_PROXY=1

PRICE_MONTH=299
PRICE_YEAR=2490
PRICE_ULTIMA_MONTH=599
PRICE_ULTIMA_YEAR=4990
# пробный период в днях; 0 — без пробного периода (Pro выдаёте сами)
TRIAL_DAYS=0

AI_PROVIDER=$PROVIDER
YANDEX_API_KEY=$YKEY
YANDEX_FOLDER_ID=$YFOLDER
AI_PER_MINUTE=20
AI_CONCURRENT=2

# Оплата появится, когда впишете ключи ЮKassa (см. README, п. 5)
YOOKASSA_SHOP_ID=
YOOKASSA_SECRET_KEY=
YOOKASSA_RECEIPT=1
YOOKASSA_VAT_CODE=1
EOF
  chmod 600 "$ENVF"
fi

say "4/5 Запуск"
mkdir -p data && chown -R 1000:1000 data
docker compose up -d --build

say "5/5 Проверка"
for i in $(seq 1 30); do
  if curl -fsS "https://$DOMAIN/api/health" >/dev/null 2>&1; then
    printf "\n\033[1;32m✅ Готово! Сайт работает: https://%s\033[0m\n" "$DOMAIN"
    echo "Откройте адрес, нажмите «Регистрация» и создайте свой аккаунт."
    echo "Выдать себе Pro:  docker compose exec app node src/cli.js grant-pro ВАША@ПОЧТА 365"
    exit 0
  fi
  sleep 4
done
warn "Сайт пока не ответил по HTTPS. Частые причины:"
echo " • у домена нет A-записи на $IP (для своего домена её надо добавить у регистратора и подождать до часа);"
echo " • в панели хостинга закрыты порты 80 и 443;"
echo "Логи: docker compose logs --tail=50 caddy app"
exit 1

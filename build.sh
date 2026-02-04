#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

cd project
python manage.py collectstatic --no-input
python manage.py migrate

# 環境変数から管理者ユーザーを作成（設定されている場合のみ）
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    python manage.py create_admin "$DJANGO_SUPERUSER_USERNAME" "$DJANGO_SUPERUSER_PASSWORD" --update
fi

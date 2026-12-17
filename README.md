# Блогикум

Учебный сайт для публикации личных дневников на Django 5.1.1. Пользователи могут зарегистрироваться, изменить профиль, публиковать записи с изображениями, планировать публикации и общаться в комментариях. Автор видит свои отложенные и скрытые записи в профиле. Категории и места добавляются в панели администратора.

## Локальный запуск

Используйте Python 3.12. Выполните команды из корня репозитория.

```bash
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py runserver
```

В Windows PowerShell для активации используйте `.\venv\Scripts\Activate.ps1`. Сайт откроется по адресу http://127.0.0.1:8000/. Для загрузки демонстрационных данных выполните `python blogicum/manage.py loaddata db.json`. Для создания администратора выполните `python blogicum/manage.py createsuperuser`.

Письма для восстановления пароля сохраняются в `blogicum/sent_emails/`. Изображения загружаются в `blogicum/media/`. Настройки рассчитаны на локальную разработку. Для своего окружения задайте переменную `DJANGO_SECRET_KEY`.

## Проверка

```bash
python -m pytest
python -m flake8 blogicum
python blogicum/manage.py check
```

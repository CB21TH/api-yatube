# CRUD для Yatube — практическая работа №2

REST API для публикаций, групп и комментариев на Django REST Framework.
Исходный шаблон: https://github.com/yandex-praktikum/api-yatube (MIT).
Архив является самостоятельной реконструкцией структуры шаблона; исходные
тесты и коллекция Postman не включены. Включены дополнительные тесты API.

## Запуск на Windows (Python 3.12)

Из корня репозитория в PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe yatube_api/manage.py migrate
.\.venv\Scripts\python.exe yatube_api/manage.py createsuperuser
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe yatube_api/manage.py runserver
```

Админка: http://127.0.0.1:8000/admin/ — здесь можно создать группу и второго пользователя.
API: http://127.0.0.1:8000/api/v1/

## Запросы

| Метод | URL | Назначение |
|---|---|---|
| POST | /api/v1/api-token-auth/ | Получить токен по username и password |
| GET, POST | /api/v1/posts/ | Список и создание постов |
| GET, PUT, PATCH, DELETE | /api/v1/posts/{id}/ | Работа с постом |
| GET | /api/v1/groups/ | Список групп |
| GET | /api/v1/groups/{id}/ | Группа |
| GET, POST | /api/v1/posts/{post_id}/comments/ | Комментарии к посту |
| GET, PUT, PATCH, DELETE | /api/v1/posts/{post_id}/comments/{id}/ | Комментарий |

Передавайте заголовок `Authorization: Token <токен>`. Автор определяется
сервером; изменять и удалять чужой контент нельзя. Группы доступны только
на чтение. Комментарий привязывается к посту из URL.

## Как использовать оригинальный шаблон (рекомендуется для сдачи)

1. Создайте свой репозиторий через Use this template на странице исходного проекта.
2. Клонируйте свой репозиторий. Из этого архива скопируйте в него только
   `yatube_api/api/`, `yatube_api/yatube_api/settings.py` и
   `yatube_api/yatube_api/urls.py` с заменой файлов настроек и маршрутов.
   Не заменяйте оригинальные модели, миграции, зависимости, тесты и Postman.
3. Выполните команды запуска и `pytest` из корня своего репозитория.
4. Выполните `git add .`, `git commit -m "Implement Yatube CRUD API"`, `git push`.

Для самостоятельного варианта можно загрузить все файлы архива в пустой
репозиторий. Не загружайте виртуальное окружение, БД или токены.

## Проверка

Дополнительные тесты проверяют токены, доступ гостя, создание, чтение,
изменение, удаление, ограничения групп, подмену автора/поста, 403 и 404.
В среде подготовки архива Django/DRF отсутствовали и сетевое клонирование
было недоступно; проведена только синтаксическая проверка Python-файлов.
Результат выполнения pytest следует проверить локально.

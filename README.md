# notes-gitlab-ci

Учебный проект: полный конвейер GitLab CI на собственном GitLab и runner в Docker. Приложение — небольшой API заметок на FastAPI. Конвейер работает в локальном GitLab, на GitHub лежит копия кода.

![Конвейер](docs/pipeline.png)

## Конвейер

| Стадия | Что делает |
|---|---|
| `lint` | `ruff check` и `ruff format --check` |
| `test` | `pytest`, отчёты о тестах и покрытии, кэш pip |
| `build` | собирает образ и кладёт в реестр GitLab с тегом коммита |
| `staging` | выкладывает на порт 8001 и ждёт healthcheck |
| `production` | то же на порт 8002, запускается вручную |

![Окружения](docs/environments.png)

Откат: Operate → Environments → production → предыдущая выкладка → Rollback.

## Запуск стенда

1. Добавить `127.0.0.1 gitlab.test` в `/etc/hosts`.
2. В `/etc/docker/daemon.json` указать `{"insecure-registries": ["gitlab.test:5050"]}` и перезапустить Docker.
3. `cd infra && docker compose up -d`.
4. Создать проект и runner в GitLab, затем зарегистрировать его:

```bash
docker compose exec runner gitlab-runner register --non-interactive \
  --url http://gitlab.test:8929 --token "$TOKEN" \
  --executor docker --docker-image alpine:3 \
  --docker-helper-image gitlab/gitlab-runner-helper:x86_64-v19.7.0 \
  --docker-network-mode pipeline-lab_default \
  --docker-volumes /cache \
  --docker-volumes /var/run/docker.sock:/var/run/docker.sock
```

## Ограничения

- Задачи получают `docker.sock`, то есть почти права root на машине. Это годится только для личного стенда.
- Нет HTTPS, реестр работает по обычному HTTP.
- Заметки хранятся в памяти и пропадают при перевыкладке.

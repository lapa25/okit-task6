# ДЗ 6. Статический анализ и CI

Для запуска нужны Python 3.12, Java 17+ и Bash. Выполните из корня проекта.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-analysis.txt
bash .github/scripts/static-analysis.sh
```

Команда последовательно запускает шесть анализаторов и pytest. Black и остальные обязательные проверки анализируют `src/`. Два системных теста запускают поставляемый Java-сервер на порту 7000 с базой во временной папке. Для запуска с уже работающим тестовым сервером можно задать его адрес в `SERVER_URL`.

Результаты запуска записываются в `static-analysis.md`. На GitHub успешный запуск публикует этот файл в сводке задачи и загружает его как артефакт `static-analysis`. Разбор замечаний находится в [отчёте](report.md).

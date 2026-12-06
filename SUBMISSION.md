# Окно практикума · проверка работы

Откройте **[таблицу и ссылки на два конкретных запуска](https://github.com/67sanechka67/OknoPracticuma/blob/reports/SUBMISSION.md)**. Этот файл в ветке `reports` создаёт Project CI. Он содержит SHA проверенного кода, ссылку на входные данные, журнал Quality CI, журнал Project CI, артефакт и полный список найденных окон.

Для первой публикации кода `6372654` доступны [успешный Quality CI](https://github.com/67sanechka67/OknoPracticuma/actions/runs/47659459717), [успешный Project CI](https://github.com/67sanechka67/OknoPracticuma/actions/runs/47659478281) и [отчёт именно этих запусков](https://github.com/67sanechka67/OknoPracticuma/blob/23b1299609cb8fa6373b61807284da4ec0d6c41d/SUBMISSION.md).

| Что проверить | Где открыть |
| --- | --- |
| Правила подбора и сквозные тесты, независимый поминутный календарь | [Запуски Quality CI](https://github.com/67sanechka67/OknoPracticuma/actions/workflows/quality.yml) · [конфигурация](.github/workflows/quality.yml) |
| Пересчёт по тому же SHA и публикация | [Запуски Project CI](https://github.com/67sanechka67/OknoPracticuma/actions/workflows/project.yml) · [конфигурация](.github/workflows/project.yml) |
| Результат в браузере | [Таблица и рекомендация в репозитории](https://github.com/67sanechka67/OknoPracticuma/blob/reports/SUBMISSION.md) |
| Файлы результата | [Машиночитаемый JSON](https://github.com/67sanechka67/OknoPracticuma/blob/reports/windows.json) · [HTML для скачивания](https://github.com/67sanechka67/OknoPracticuma/blob/reports/report.html) |
| Локальное воспроизведение и исходные данные | [README](README.md) · [расписание](data/workshop.json) · [декларация моделей](AI_MODELS.md) |

На контрольном расписании ожидаются 6 окон и занятие в «Спектре» с 09:30 до 10:45. В JSON у первого окна `latest_start` равен `09:30`. Во втором окне, в «Атласе», можно начать до `09:45` включительно.

Для проверки конкретной версии откройте успешный запуск Project CI. В его **Summary** есть ссылка на таблицу по идентификатору коммита публикации. Под **Artifacts** доступен архив с HTML и JSON. У GitHub скачивание артефакта требует входа. Копии в ветке `reports` доступны читателям репозитория и после истечения срока хранения артефакта.

"""Write the teacher's index using actual run URLs supplied by GitHub Actions."""

import json
from html import escape
import os
from pathlib import Path


def main():
    folder = Path("build")
    result = json.loads((folder / "windows.json").read_text(encoding="utf-8"))
    repo = os.environ["REPO_URL"]
    sha = os.environ["SOURCE_SHA"]
    rows = [
        "# Проверка проекта «Окно практикума»", "",
        f'Данные за {result["date"]}. Источником для обоих процессов служит '
        f'[коммит {sha[:12]}]({repo}/commit/{sha}).', "",
        f'- [Quality CI · журнал проверок]({os.environ["QUALITY_URL"]})',
        f'- [Project CI · журнал сборки и публикации]({os.environ["PROJECT_URL"]})',
        f'- [Скачать артефакт этого запуска]({os.environ["ARTIFACT_URL"]})',
        '- [Открыть JSON](windows.json) · [Файл HTML для скачивания](report.html)',
        f'- [Исходное расписание]({repo}/blob/{sha}/data/workshop.json)', "",
        f'Группа — {result["group"]} человек. Длительность — {result["duration"]} мин. '
        f'Подходящих по оснащению и вместимости аудиторий — {result["rooms_eligible"]} '
        f'из {result["rooms_total"]}. Свободных окон — {len(result["windows"])}.', "",
    ]
    # HTML tables display room names literally, including Markdown punctuation.
    if rec := result["recommendation"]:
        rows.extend([
            f'<p>Ближайшее занятие — <strong>{rec["start"]}–{rec["end"]}, '
            f'{escape(rec["room"])}</strong>.</p>', "",
            "<table><thead><tr><th>Аудитория</th><th>Свободна</th>"
            "<th>Минут</th><th>Поздний старт</th></tr></thead><tbody>",
        ])
        for window in result["windows"]:
            rows.append(f'<tr><td>{escape(window["room"])}</td><td>{window["start"]}–{window["end"]}</td>'
                        f'<td>{window["minutes"]}</td><td>{window["latest_start"]}</td></tr>')
        rows.append("</tbody></table>")
    else:
        rows.append("Для заданных условий доступных окон нет.")
    rows.extend(["", f'SHA-256 исходного JSON — `{result["input_sha256"]}`.', ""])
    (folder / "SUBMISSION.md").write_text("\n".join(rows), encoding="utf-8")


if __name__ == "__main__":
    main()

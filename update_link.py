import re
import shutil
from pathlib import Path

# Папка проекта, в которой лежит этот скрипт (final/)
BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "assets" / "docs"

SOURCES = [
    {
        "filename": "istoriya_10.pdf",
        "rel_url": "assets/docs/istoriya_10.pdf",
        "old_label_regex": r'Издательство\s*[«"]Просвещение[»"]',
        "new_label": "Открыть PDF (учебник)",
        "isbn": "978-5-09-037952-6",
    },
    {
        "filename": "moskva_prifrontovaya.pdf",
        "rel_url": "assets/docs/moskva_prifrontovaya.pdf",
        "old_label_regex": r'Электронная\s+библиотека\s+РИО',
        "new_label": "Открыть PDF (сборник)",
        "isbn": "5-7228-0092-9",
    },
]

def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Ищем файлы рядом со скриптом (в final/) и копируем их в final/assets/docs/
    for item in SOURCES:
        root_file = BASE_DIR / item["filename"]
        target_file = DOCS_DIR / item["filename"]

        if root_file.exists():
            shutil.copy2(root_file, target_file)
            print(f"[OK] Скопирован из корня в папку docs: {item['rel_url']}")
        elif target_file.exists():
            print(f"[OK] Файл уже находится в папке docs: {item['rel_url']}")
        else:
            print(f"[!] Не найден файл {item['filename']} ни в {BASE_DIR}, ни в {DOCS_DIR}")

    # 2. Обновляем ссылки во всех .html и .js файлах проекта
    files_to_check = list(BASE_DIR.rglob("*.html")) + list(BASE_DIR.rglob("*.js"))
    updated_files = 0

    for file_path in files_to_check:
        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        new_content = content

        for item in SOURCES:
            # Вариант А: замена в HTML-разметке (<a href="...">...</a>)
            html_pattern = re.compile(
                rf'(<a\b[^>]*?\bhref=["\'])([^"\']*)(["\'][^>]*?>\s*)({item["old_label_regex"]})',
                re.IGNORECASE | re.DOTALL,
            )
            if html_pattern.search(new_content):
                new_content = html_pattern.sub(
                    rf'\g<1>{item["rel_url"]}\g<3>{item["new_label"]}',
                    new_content,
                )
                print(f"[OK] Обновлена HTML-ссылка ({item['new_label']}) в {file_path.name}")

            # Вариант Б: замена в JS-массиве объектов по ISBN
            elif item["isbn"] in new_content:
                js_block_pattern = re.compile(
                    rf'({re.escape(item["isbn"])}.*?(?:url|href|link)\s*:\s*["\'])https?://[^"\']+(["\'])',
                    re.DOTALL,
                )
                if js_block_pattern.search(new_content):
                    new_content = js_block_pattern.sub(
                        rf'\g<1>{item["rel_url"]}\g<2>',
                        new_content,
                        count=1,
                    )
                    new_content = re.sub(item["old_label_regex"], item["new_label"], new_content)
                    print(f"[OK] Обновлена JS-ссылка (ISBN {item['isbn']}) в {file_path.name}")

        if new_content != content:
            file_path.write_text(new_content, encoding="utf-8")
            updated_files += 1

    if updated_files == 0:
        print("[!] Ссылки в коде не найдены. Пришли фрагмент HTML/JS, где описан ИСТОЧНИК 01.")
    else:
        print("Готово! Обнови страницу в браузере (Ctrl + F5).")

if __name__ == "__main__":
    main()

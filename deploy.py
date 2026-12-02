import subprocess
import sys
from pathlib import Path

# Вставь сюда ссылку на свой пустой репозиторий GitHub
REPO_URL = "https://github.com/antyufeev2009-source/History_project"

BASE_DIR = Path(__file__).resolve().parent

def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    print(f"> {' '.join(cmd)}")
    return subprocess.run(cmd, cwd=BASE_DIR, check=check)

def check_large_files():
    """Проверяет файлы больше 95 МБ (жёсткий лимит GitHub — 100 МБ)."""
    too_big = []
    for file in BASE_DIR.rglob("*"):
        if file.is_file() and ".git" not in file.parts:
            size_mb = file.stat().st_size / (1024 * 1024)
            if size_mb > 95:
                too_big.append((file.relative_to(BASE_DIR), round(size_mb, 1)))
    if too_big:
        print("[ОШИБКА] Найдены файлы больше 95 МБ, GitHub их отклонит:")
        for path, size in too_big:
            print(f"  - {path} ({size} МБ)")
        sys.exit(1)

def main():
    if "USERNAME/REPO_NAME" in REPO_URL:
        print("[!] Сначала укажи свою ссылку REPO_URL в файле deploy.py")
        sys.exit(1)

    check_large_files()

    # Инициализируем git-репозиторий, если ещё не создан
    if not (BASE_DIR / ".git").exists():
        run(["git", "init"])
        run(["git", "branch", "-M", "main"])
        run(["git", "remote", "add", "origin", REPO_URL])

    # Добавляем все файлы проекта (с учётом .gitignore)
    run(["git", "add", "."])

    # Проверяем, есть ли изменения для коммита
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
    )
    if not status.stdout.strip():
        print("[OK] Новых изменений нет, всё уже актуально.")
        return

    commit_msg = input("Введи описание обновления (Enter — по умолчанию): ").strip()
    if not commit_msg:
        commit_msg = "Update site content"

    run(["git", "commit", "-m", commit_msg])
    run(["git", "push", "-u", "origin", "main"])
    print("\n[OK] Файлы отправлены на GitHub!")
    print("Если деплоишь впервые: зайди в Settings -> Pages репозитория,")
    print("выбери Branch: main / (root) и нажми Save. Через 1-2 минуты сайт откроется.")

if __name__ == "__main__":
    main()

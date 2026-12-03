from pathlib import Path
import shutil

TARGET_DIR = Path.home() / "Desktop" / "test_downloads"
DRY_RUN = True # only print what would happen. False would actually move files

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".heic", ".webp"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".pptx"],
    "Spreadsheets": [".xlsx", ".xls", ".csv"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Installers": [".exe", ".msi", ".dmg", ".pkg"],
    "Audio_Video": [".mp3", ".wav", ".mp4", ".mov"],
}

def get_category(file_path):
    '''Return the category name for a file based on its extension'''
    ext = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"


def unique_destination(dest):
    '''If a file iwth this name already exists, add (1), (2), ... to avoid overwriting'''
    counter = 1
    new_dest = dest
    while new_dest.exists():
        new_dest = dest.with_name(f"{dest.stem} ({counter}){dest.suffix}")
        counter +=1
    return new_dest



def organize(folder):
    count = 0
    for item in folder.iterdir():
        # Skip folders and hidden files like .DS_Store
        if not item.is_file() or item.name.startswith("."):
            continue

        category = get_category(item)
        target_folder = folder / category
        destination = unique_destination(target_folder / item.name)

        if DRY_RUN:
            print(f"[DRY RUN] {item.name} -> {category}/")
        else:
            target_folder.mkdir(exist_ok=True)
            shutil.move(str(item), str(destination))
            print(f"Moved {item.name} -> {category}/")
        count += 1

    action = "would be" if DRY_RUN else "were"
    print(f"\nDone. {count} file(s) {action} organized.")


if __name__ == "__main__":
    organize(TARGET)
import os
import shutil
import logging
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- CONFIGURATION ---
# Define your folder structure and file types here
SOURCE_FOLDER = os.path.expanduser("~/Downloads")  # Default folder to watch
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".bmp", ".ico"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx", ".csv"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".flv"],
    "Music": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".json"],
    "Executables": [".exe", ".msi", ".dmg", ".app"],
}

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def get_category(extension):
    """Returns the folder name based on file extension."""
    extension = extension.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"  # Default folder for unknown types

def organize_file(file_path):
    """Moves a single file to its appropriate category folder."""
    if not os.path.exists(file_path):
        return

    filename = os.path.basename(file_path)
    _, extension = os.path.splitext(filename)

    if not extension:  # Skip folders or files without extensions
        return

    category = get_category(extension)
    destination_dir = os.path.join(os.path.dirname(file_path), category)

    # Create directory if it doesn't exist
    if not os.path.exists(destination_dir):
        os.makedirs(destination_dir)
        logging.info(f"Created directory: {destination_dir}")

    destination_path = os.path.join(destination_dir, filename)

    # Handle Duplicates: Rename if file already exists
    counter = 1
    while os.path.exists(destination_path):
        name, ext = os.path.splitext(filename)
        new_filename = f"{name}_{counter}{ext}"
        destination_path = os.path.join(destination_dir, new_filename)
        counter += 1

    try:
        shutil.move(file_path, destination_path)
        logging.info(f"Moved: {filename} -> {category}/")
    except Exception as e:
        logging.error(f"Error moving {filename}: {e}")

class OrganizeHandler(FileSystemEventHandler):
    """Event Handler for Watchdog."""
    def on_created(self, event):
        if not event.is_directory:
            organize_file(event.src_path)
            
    def on_modified(self, event):
        if not event.is_directory:
            # Optional: Check if file is in root (not already organized)
            # This prevents loops if the folder modification triggers the event
            parent_dir = os.path.basename(os.path.dirname(event.src_path))
            if parent_dir not in CATEGORIES and parent_dir != "Others":
                 organize_file(event.src_path)

def clean_existing_files(folder_path):
    """Organizes files that are already in the folder when script starts."""
    logging.info(f"Organizing existing files in {folder_path}...")
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            organize_file(file_path)
    logging.info("Initial organization complete.")

def main():
    # 1. Clean existing files first
    clean_existing_files(SOURCE_FOLDER)

    # 2. Setup the Watcher
    event_handler = OrganizeHandler()
    observer = Observer()
    observer.schedule(event_handler, SOURCE_FOLDER, recursive=False)
    
    logging.info(f"Watching for changes in: {SOURCE_FOLDER}")
    logging.info("Press Ctrl+C to stop the script.")
    
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
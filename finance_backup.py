# finance_backup.py
import shutil
import os
import threading
import time
from datetime import datetime

class BackupManager:
    def __init__(self, db_path="finance_tracker.db", backup_dir="backups"):
        self.db_path = db_path
        self.backup_dir = backup_dir
        os.makedirs(self.backup_dir, exist_ok=True)

    def create_backup(self, target_path=None):
        if not os.path.exists(self.db_path):
            raise FileNotFoundError("Database file not found")
        if not target_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target_path = os.path.join(self.backup_dir, f"backup_{timestamp}.db")
        shutil.copy2(self.db_path, target_path)
        return target_path

    def restore(self, backup_file):
        if not os.path.exists(backup_file):
            raise FileNotFoundError("Backup file not found")
        shutil.copy2(backup_file, self.db_path)

class AutoSaveService:
    def __init__(self, db: object, interval_minutes: int = 10):
        self.db = db
        self.interval = interval_minutes * 60
        self.running = False
        self._thread = None

    def _loop(self):
        while self.running:
            time.sleep(self.interval)
            try:
                # call a lightweight checkpoint/commit
                self.db.conn.commit()
            except Exception:
                pass

    def start(self):
        if not self.running:
            self.running = True
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()

    def stop(self):
        self.running = False

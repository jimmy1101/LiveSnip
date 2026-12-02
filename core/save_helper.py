import os
from datetime import datetime
from typing import Optional
from PySide6.QtCore import QSettings, QStandardPaths
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFileDialog, QWidget


def get_default_save_dir() -> str:
    """Return the last used save directory, or the system Pictures/home folder."""
    settings = QSettings("LiveSnip", "Settings")
    last_dir = settings.value("last_save_dir", "", type=str)
    if last_dir and os.path.isdir(last_dir):
        return last_dir

    for loc in (
        QStandardPaths.StandardLocation.PicturesLocation,
        QStandardPaths.StandardLocation.DesktopLocation,
        QStandardPaths.StandardLocation.HomeLocation,
    ):
        candidate = QStandardPaths.writableLocation(loc)
        if candidate and os.path.isdir(candidate):
            return candidate

    return os.path.expanduser("~")


def build_default_save_path(prefix: str = "LiveSnip", ext: str = "png") -> str:
    """Build a unique timestamped default file path in the default save directory."""
    save_dir = get_default_save_dir()
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    base_name = f"{prefix}_{stamp}"
    candidate = os.path.join(save_dir, f"{base_name}.{ext}")

    counter = 1
    while os.path.exists(candidate):
        candidate = os.path.join(save_dir, f"{base_name}_{counter}.{ext}")
        counter += 1

    return candidate


def save_pixmap_with_dialog(
    parent: Optional[QWidget],
    pixmap: QPixmap,
    title: str = "保存截图",
    prefix: str = "LiveSnip",
) -> Optional[str]:
    """Prompt user with a pre-filled filename/directory and save the pixmap."""
    if pixmap.isNull():
        return None

    default_path = build_default_save_path(prefix=prefix, ext="png")
    file_filter = "PNG Image (*.png);;JPEG Image (*.jpg);;BMP Image (*.bmp)"
    path, _ = QFileDialog.getSaveFileName(parent, title, default_path, file_filter)
    if not path:
        return None

    saved = pixmap.save(path)
    save_dir = os.path.dirname(path)
    if saved and save_dir and os.path.isdir(save_dir):
        QSettings("LiveSnip", "Settings").setValue("last_save_dir", save_dir)

    return path if saved else None

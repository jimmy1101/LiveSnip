import os
import sys
import tempfile
from unittest.mock import patch

from PySide6.QtCore import QSettings
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import QApplication

from core.save_helper import build_default_save_path, get_default_save_dir, save_pixmap_with_dialog


def test_save_helper():
    app = QApplication.instance() or QApplication(sys.argv)
    settings = QSettings("LiveSnip", "Settings")
    had_prev = settings.contains("last_save_dir")
    prev_val = settings.value("last_save_dir", "", type=str)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            # 1. Non-existent last_save_dir falls back cleanly to an existing directory
            settings.setValue("last_save_dir", os.path.join(tmpdir, "does_not_exist"))
            default_dir = get_default_save_dir()
            assert os.path.isdir(default_dir), f"Expected existing directory, got {default_dir}"

            # 2. Valid last_save_dir is respected and default filename starts with prefix and ends with .png
            settings.setValue("last_save_dir", tmpdir)
            default_path = build_default_save_path(prefix="LiveSnip", ext="png")
            assert os.path.dirname(default_path) == tmpdir
            assert os.path.basename(default_path).startswith("LiveSnip_")
            assert default_path.endswith(".png")

            # 3. Collision fallback appends _1 if same-second file already exists
            with open(default_path, "wb") as f:
                f.write(b"existing")
            second_path = build_default_save_path(prefix="LiveSnip", ext="png")
            if os.path.basename(second_path).startswith(os.path.splitext(os.path.basename(default_path))[0]):
                assert second_path != default_path
                assert not os.path.exists(second_path)

            # 4. save_pixmap_with_dialog passes non-empty default path and remembers new directory
            sub_dir = os.path.join(tmpdir, "saved_here")
            os.makedirs(sub_dir, exist_ok=True)
            chosen_file = os.path.join(sub_dir, "custom_capture.png")

            pix = QPixmap(64, 64)
            pix.fill(QColor(0, 122, 255))

            captured_args = {}

            def fake_get_save_file_name(parent, title, dir_path, file_filter):
                captured_args["title"] = title
                captured_args["dir_path"] = dir_path
                captured_args["file_filter"] = file_filter
                return chosen_file, "PNG Image (*.png)"

            with patch("core.save_helper.QFileDialog.getSaveFileName", side_effect=fake_get_save_file_name):
                res = save_pixmap_with_dialog(None, pix, title="保存截图", prefix="LiveSnip")

            assert res == chosen_file
            assert os.path.isfile(chosen_file)
            assert os.path.basename(captured_args["dir_path"]).startswith("LiveSnip_")
            assert captured_args["dir_path"].endswith(".png")
            assert settings.value("last_save_dir", "", type=str) == sub_dir

            # 5. Cancelled dialog returns None without error
            with patch("core.save_helper.QFileDialog.getSaveFileName", return_value=("", "")):
                res_cancel = save_pixmap_with_dialog(None, pix)
            assert res_cancel is None

        print("ALL SAVE HELPER TESTS PASSED!")
    finally:
        if had_prev:
            settings.setValue("last_save_dir", prev_val)
        else:
            settings.remove("last_save_dir")


if __name__ == "__main__":
    test_save_helper()

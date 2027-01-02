import os
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest


@pytest.fixture(params=["recogn", "recogn2", "role"])
def panel(request, monkeypatch):
    import PySide6
    if isinstance(PySide6, MagicMock):
        pytest.skip("Real PySide6 widgets are required")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QTableWidget, QLabel
    from videotrans.component._danspmixin import DanspMixin
    from videotrans.component.onlyone_set_recogn import EditRecognResultDialog
    from videotrans.component.onlyone_set_recogn2 import EditRecognResultDialog2
    from videotrans.component.onlyone_set_role import SpeakerAssignmentDialog
    from videotrans.configure.config import app_cfg

    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(app_cfg, "onlyone_voice_role", "No")
    rows = [
        {"line": 1, "start_time": 250, "end_time": 1250,
         "startraw": "00:00:00,250", "endraw": "00:00:01,250", "text": "First",
         "spk": "", "origin_text": ""},
        {"line": 2, "start_time": 6250, "end_time": 7250,
         "startraw": "00:00:06,250", "endraw": "00:00:07,250", "text": "Second",
         "spk": "", "origin_text": ""},
    ]

    class Panel(DanspMixin):
        # Exercise the actual row rendering and its play-button signal.
        # Stand in only for the media-playing method, checked separately.
        def __init__(self, ncol):
            self.table = QTableWidget(2, ncol)
            self.display_data = rows
            self.video_status = QLabel()
            self._play_segment = Mock()

    kind = request.param
    p = Panel(10 if kind == "role" else 6)
    if kind == "role":
        SpeakerAssignmentDialog._batch_fill_table(p, 0, 2)
        start_col, end_col, play_col = 5, 6, 7
    else:
        cls = EditRecognResultDialog if kind == "recogn" else EditRecognResultDialog2
        cls._batch_fill(p, 0, 2)
        start_col, end_col, play_col = 2, 3, 4
    yield SimpleNamespace(p=p, start=start_col, end=end_col, play=play_col)
    p.table.close()
    app.processEvents()


def test_preview_reads_current_times_after_edit(panel):
    p = panel.p
    p.table.cellWidget(0, panel.play).click()
    p._play_segment.assert_called_with(250, 1250)

    p.table.item(0, panel.start).setText("4.25")
    p.table.item(0, panel.end).setText("5.25")
    p.table.cellWidget(0, panel.play).click()
    p._play_segment.assert_called_with(4250, 5250)

    p.table.cellWidget(1, panel.play).click()
    p._play_segment.assert_called_with(6250, 7250)


@pytest.mark.parametrize("start,end", [
    ("x", "1.25"), ("nan", "1.25"), ("0.25", "inf"), ("1.25", "0.25"),
])
def test_preview_does_not_play_an_invalid_edit(panel, start, end):
    p = panel.p
    p.table.item(0, panel.start).setText(start)
    p.table.item(0, panel.end).setText(end)
    p.table.cellWidget(0, panel.play).click()
    p._play_segment.assert_not_called()
    assert p.video_status.text()

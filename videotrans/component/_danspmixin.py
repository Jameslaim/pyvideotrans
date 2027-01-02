from PySide6.QtCore import QSettings


class DanspMixin:
    table_style_css="""
                QTableWidget {
                    color: #cccccc;
                    border: 1px solid #333;
                    gridline-color: #333;
                }
                QTableWidget::item {
                    padding: 1px 3px;
                }
                QTableWidget::item:selected {
                    background-color: #0066cc;
                }
                QHeaderView::section {
                    background-color: #252525;
                    color: #aaa;
                    border: none;
                    border-right: 1px solid #3e3e3e;
                    padding: 2px;
                }
                QPushButton#playBtn {
                    background-color: transparent;
                    color: white;
                    border: none;
                    border-radius: 2px;
                    padding: 1px 4px;
                    min-width: 20px;
                    max-width: 24px;
                }
            """

    def _play_current_subtitle(self, row, start_col):
        """试听时使用用户当前编辑的时间，与保存字幕时一致。"""
        from videotrans.configure.config import tr

        try:
            start_ms = max(0, int(float(self.table.item(row, start_col).text().strip()) * 1000))
            end_ms = max(0, int(float(self.table.item(row, start_col + 1).text().strip()) * 1000))
            if end_ms <= start_ms:
                raise ValueError
        except (AttributeError, ValueError, OverflowError):
            self.video_status.setText(f"{tr('error')}: {tr('Start Time')} / {tr('End Time')}")
            return
        self._play_segment(start_ms, end_ms)

        # --- 字号调整函数 ---
    def change_table_font_size(self, delta: int):
        # 1. 统一获取当前 pointSize
        font = self.table.font()
        current_pt = font.pointSize()

        # 容错：如果获取不到 pointSize，给一个合理的默认值（如 10）
        if current_pt <= 0:
            current_pt = 10

        # 计算新字号，限制最小为 6pt
        new_pt = max(6, current_pt + delta)
        font.setPointSize(new_pt)

        # 2. 统一将 QFont 应用给表格和表头
        self.table.setFont(font)
        if self.table.horizontalHeader():
            self.table.horizontalHeader().setFont(font)
        if self.table.verticalHeader():
            self.table.verticalHeader().setFont(font)

        # 3. 如果之前有单元格通过 item.setFont() 单独设置过字体，同步更新
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item_font = item.font()
                    item_font.setPointSize(new_pt)
                    item.setFont(item_font)

        # 4. 保存设置到 QSettings
        sets = QSettings("pyvideotrans", "settings")
        sets.setValue("danshipin_table_fontsize", new_pt)

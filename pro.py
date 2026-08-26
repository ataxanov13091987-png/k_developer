import sys
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QFont, QColor, QPen, QBrush, QPainter, QPolygonF
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, 
    QPushButton, QTextEdit, QVBoxLayout, QHBoxLayout, 
    QGroupBox, QMessageBox, QDialog, QLineEdit, 
    QComboBox, QListWidget, QSplitter, QFrame, 
    QTabWidget, QTableWidget, QTableWidgetItem
)

STANDARD_FUNCTIONS = {
    "sys_print": "Matnni chiqarish",
    "sys_move_forward": "Vertikal oldinga harakat",
    "sys_move_back": "Vertikal orqaga harakat",
    "sys_go_horizon": "Gorizontal yurish (go)",
    "sys_turn_left": "Chapga burilish",
    "sys_turn_right": "O'ngga burilish",
    "sys_change_color": "Dron rangini o'zgartirish",
    "sys_speed_boost": "Tezlikni oshirish",
    "sys_pulse_scan": "Pulslash va skanerlash",
    "sys_wait_delay": "Kutish (Pauza)",
    "sys_reset_pos": "Boshlang'ich nuqtaga qaytish"
}

class FunctionDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("⚡ Funksiyani Sozlash" if data else "⚡ Create New Function")
        self.setFixedSize(450, 420)
        self.setStyleSheet("""
            QDialog { background-color: #0d1117; color: #00ffcc; font-family: Consolas; }
            QLabel { color: #00ffcc; font-size: 11pt; font-weight: bold; }
            QLineEdit, QComboBox { background-color: #161b22; color: #ffffff; border: 1px solid #30363d; padding: 6px; border-radius: 4px; }
            QPushButton { background-color: #238636; color: white; border: none; padding: 8px; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #2ea043; }
        """)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("FUNKSIYA NOMI:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Masalan: multi_vector_scan")
        layout.addWidget(self.name_input)
        
        layout.addWidget(QLabel("FUNKSIYA TURI:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "⚡ Tobe bo'lmagan (Top-level / Independent)", 
            "🔗 Quyi tobe bo'lgan (Dependent / Low-level)"
        ])
        layout.addWidget(self.type_combo)
        
        layout.addWidget(QLabel("TAYANCH STANDART FUNKSIYA:"))
        self.std_combo = QComboBox()
        self.std_combo.addItems(list(STANDARD_FUNCTIONS.keys()))
        layout.addWidget(self.std_combo)
        
        self.desc_label = QLabel(f"Izoh: {list(STANDARD_FUNCTIONS.values())[0]}")
        self.desc_label.setStyleSheet("color: #8b949e; font-size: 9pt;")
        self.std_combo.currentIndexChanged.connect(self.update_desc)
        layout.addWidget(self.desc_label)
        
        save_btn = QPushButton("💾 SAQLASH VA YANGILASH")
        save_btn.clicked.connect(self.accept)
        layout.addWidget(save_btn)

        # Agar tahrirlash uchun ma'lumot kelgan bo'lsa, ularni to'ldirish
        if data:
            self.name_input.setText(data.get("name", ""))
            if data.get("type") == "dependent":
                self.type_combo.setCurrentIndex(1)
            else:
                self.type_combo.setCurrentIndex(0)
            
            base_val = data.get("base", "")
            idx = self.std_combo.findText(base_val)
            if idx >= 0:
                self.std_combo.setCurrentIndex(idx)

    def update_desc(self, idx):
        key = list(STANDARD_FUNCTIONS.keys())[idx]
        self.desc_label.setText(f"Izoh: {STANDARD_FUNCTIONS[key]}")

    def get_data(self):
        return {
            "name": self.name_input.text().strip() or "unnamed_func",
            "type": "independent" if "Tobe bo'lmagan" in self.type_combo.currentText() else "dependent",
            "base": self.std_combo.currentText()
        }

class ModuleDialog(QDialog):
    def __init__(self, available_funcs, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("🛡️ Modulni Sozlash" if data else "🛡️ Create Multi-Function Module")
        self.setFixedSize(520, 500)
        self.setStyleSheet("""
            QDialog { background-color: #0d1117; color: #58a6ff; font-family: Consolas; }
            QLabel { color: #58a6ff; font-size: 11pt; font-weight: bold; }
            QLineEdit, QComboBox, QTextEdit { background-color: #161b22; color: #ffffff; border: 1px solid #30363d; padding: 6px; border-radius: 4px; }
            QPushButton { background-color: #1f6feb; color: white; border: none; padding: 8px; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #388bfd; }
        """)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("MODUL NOMI:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Masalan: TacticalProtocol_v2")
        layout.addWidget(self.name_input)
        
        layout.addWidget(QLabel("BOG'LANGAN FUNKSIYA:"))
        self.func_combo = QComboBox()
        self.func_combo.addItems(available_funcs if available_funcs else ["Standart_Asosiy"])
        layout.addWidget(self.func_combo)
        
        layout.addWidget(QLabel("MODUL BUYRUQLARI (move, go, say, color):"))
        self.script_edit = QTextEdit()
        self.script_edit.setPlaceholderText(
            "say Tizim ishga tushdi\n"
            "go 60\n"
            "move -40\n"
            "color #00ffcc\n"
            "say Vazifa bajarildi"
        )
        layout.addWidget(self.script_edit)
        
        save_btn = QPushButton("🚀 SAQLASH VA YANGILASH")
        save_btn.clicked.connect(self.accept)
        layout.addWidget(save_btn)

        if data:
            self.name_input.setText(data.get("name", ""))
            linked = data.get("linked_func", "")
            idx = self.func_combo.findText(linked)
            if idx >= 0:
                self.func_combo.setCurrentIndex(idx)
            self.script_edit.setPlainText(data.get("commands", ""))

    def get_data(self):
        return {
            "name": self.name_input.text().strip() or "Module_X",
            "linked_func": self.func_combo.currentText(),
            "commands": self.script_edit.toPlainText()
        }

class CyberCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 400)
        self.setStyleSheet("background-color: #05070b; border: 2px solid #30363d; border-radius: 8px;")
        
        self.drone_x = 200
        self.drone_y = 200
        self.drone_color = QColor("#00ffcc")
        self.speech_text = ""
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Grid
        painter.setPen(QPen(QColor(22, 27, 34), 1, Qt.PenStyle.DashLine))
        for x in range(0, self.width(), 40):
            painter.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), 40):
            painter.drawLine(0, y, self.width(), y)
            
        # Dron
        painter.save()
        painter.translate(self.drone_x, self.drone_y)
        painter.setBrush(QBrush(self.drone_color))
        painter.setPen(QPen(QColor("#ffffff"), 2))
        
        drone_polygon = QPolygonF([
            QPointF(0, -15),
            QPointF(12, 15),
            QPointF(0, 8),
            QPointF(-12, 15)
        ])
        painter.drawPolygon(drone_polygon)
        
        painter.setBrush(QBrush(QColor(0, 255, 204, 50)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(-25, -25, 50, 50)
        painter.restore()
        
        # Speech Bubble
        if self.speech_text:
            painter.setPen(QPen(QColor("#00ffcc"), 1))
            painter.setBrush(QBrush(QColor(22, 27, 34, 220)))
            painter.drawRoundedRect(int(self.drone_x - 60), int(self.drone_y - 50), 120, 30, 5, 5)
            
            painter.setPen(QPen(QColor("#ffffff")))
            painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
            painter.drawText(int(self.drone_x - 55), int(self.drone_y - 30), 110, 20, Qt.AlignmentFlag.AlignCenter, self.speech_text)

class HighTechStudio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚡ NEXUS CYBER STUDIO v7.0 - Editable Suite")
        self.resize(1200, 800)
        self.setStyleSheet("background-color: #0d1117; color: #c9d1d9;")
        
        self.functions_db = []
        self.modules_db = []
        
        self.init_ui()

    def init_ui(self):
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #30363d; background: #0d1117; }
            QTabBar::tab { background: #161b22; color: #8b949e; padding: 10px 20px; font-weight: bold; border-top-left-radius: 6px; border-top-right-radius: 6px; }
            QTabBar::tab:selected { background: #21262d; color: #00ffcc; border-bottom: 2px solid #00ffcc; }
        """)
        self.setCentralWidget(self.tabs)
        
        workspace_widget = QWidget()
        self.init_workspace_tab(workspace_widget)
        self.tabs.addTab(workspace_widget, "⚡ Studio Workspace")
        
        telemetry_widget = QWidget()
        self.init_telemetry_tab(telemetry_widget)
        self.tabs.addTab(telemetry_widget, "📊 Telemetry & Diagnostics")
        
        tools_widget = QWidget()
        self.init_tools_tab(tools_widget)
        self.tabs.addTab(tools_widget, "🛠️ Cyber Toolset & Snippets")

    def init_workspace_tab(self, parent):
        main_layout = QHBoxLayout(parent)
        
        left_layout = QVBoxLayout()
        title = QLabel("⚡ CYBER CORE STUDIO")
        title.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ffcc;")
        left_layout.addWidget(title)
        
        btn_frame = QFrame()
        btn_layout = QHBoxLayout(btn_frame)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        
        self.btn_create_func = QPushButton("➕ Create Function")
        self.btn_create_func.setStyleSheet("background-color: #238636; color: white; font-weight: bold; padding: 8px; border-radius: 6px;")
        self.btn_create_func.clicked.connect(self.open_function_dialog)
        
        self.btn_create_mod = QPushButton("🛡️ Create Module")
        self.btn_create_mod.setStyleSheet("background-color: #1f6feb; color: white; font-weight: bold; padding: 8px; border-radius: 6px;")
        self.btn_create_mod.clicked.connect(self.open_module_dialog)
        
        btn_layout.addWidget(self.btn_create_func)
        btn_layout.addWidget(self.btn_create_mod)
        left_layout.addWidget(btn_frame)
        
        lists_splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Functions Group
        func_group = QGroupBox(" ⚙️ Funksiyalar (Ikki marta bosib tahrirlang) ")
        func_group.setStyleSheet("QGroupBox { color: #00ffcc; font-weight: bold; border: 1px solid #30363d; border-radius: 6px; margin-top: 5px; padding: 8px; }")
        func_layout = QVBoxLayout(func_group)
        self.func_list = QListWidget()
        self.func_list.setStyleSheet("background-color: #161b22; color: #c9d1d9; border: none; font-family: Consolas;")
        self.func_list.itemDoubleClicked.connect(self.edit_selected_function)
        func_layout.addWidget(self.func_list)
        
        edit_func_btn = QPushButton("✏️ Tanlangan funksiyani tahrirlash")
        edit_func_btn.setStyleSheet("background-color: #30363d; color: #00ffcc; font-size: 9pt; padding: 4px; border-radius: 4px;")
        edit_func_btn.clicked.connect(self.edit_selected_function)
        func_layout.addWidget(edit_func_btn)
        lists_splitter.addWidget(func_group)
        
        # Modules Group
        mod_group = QGroupBox(" 🛡️ Modullar (Ikki marta bosib tahrirlang) ")
        mod_group.setStyleSheet("QGroupBox { color: #58a6ff; font-weight: bold; border: 1px solid #30363d; border-radius: 6px; margin-top: 5px; padding: 8px; }")
        mod_layout = QVBoxLayout(mod_group)
        self.mod_list = QListWidget()
        self.mod_list.setStyleSheet("background-color: #161b22; color: #c9d1d9; border: none; font-family: Consolas;")
        self.mod_list.itemDoubleClicked.connect(self.edit_selected_module)
        mod_layout.addWidget(self.mod_list)
        
        edit_mod_btn = QPushButton("✏️ Tanlangan modulni tahrirlash")
        edit_mod_btn.setStyleSheet("background-color: #30363d; color: #58a6ff; font-size: 9pt; padding: 4px; border-radius: 4px;")
        edit_mod_btn.clicked.connect(self.edit_selected_module)
        mod_layout.addWidget(edit_mod_btn)
        lists_splitter.addWidget(mod_group)
        
        left_layout.addWidget(lists_splitter)
        
        action_layout = QHBoxLayout()
        self.run_btn = QPushButton("🚀 RUN SIMULATION")
        self.run_btn.setStyleSheet("background-color: #8957e5; color: white; font-weight: bold; padding: 12px; border-radius: 6px; font-size: 11pt;")
        self.run_btn.clicked.connect(self.run_simulation)
        
        self.reset_btn = QPushButton("🔄 RESET")
        self.reset_btn.setStyleSheet("background-color: #da3633; color: white; font-weight: bold; padding: 12px; border-radius: 6px;")
        self.reset_btn.clicked.connect(self.reset_canvas)
        
        action_layout.addWidget(self.run_btn)
        action_layout.addWidget(self.reset_btn)
        left_layout.addLayout(action_layout)
        
        main_layout.addLayout(left_layout, stretch=1)
        
        right_layout = QVBoxLayout()
        canvas_group = QGroupBox(" 🖥️ Cyber Sprite Visualizer ")
        canvas_group.setStyleSheet("QGroupBox { color: #00ffcc; font-weight: bold; border: 1px solid #30363d; border-radius: 6px; margin-top: 10px; padding: 10px; }")
        canvas_layout = QVBoxLayout(canvas_group)
        
        self.canvas = CyberCanvas()
        canvas_layout.addWidget(self.canvas)
        right_layout.addWidget(canvas_group, stretch=2)
        
        log_group = QGroupBox(" 📊 Terminal & Execution Logs ")
        log_group.setStyleSheet("QGroupBox { color: #8b949e; font-weight: bold; border: 1px solid #30363d; border-radius: 6px; margin-top: 10px; padding: 10px; }")
        log_layout = QVBoxLayout(log_group)
        
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setStyleSheet("background-color: #05070b; color: #00ff00; font-family: Consolas; font-size: 10pt; border: none;")
        log_layout.addWidget(self.log_area)
        
        right_layout.addWidget(log_group, stretch=1)
        main_layout.addLayout(right_layout, stretch=1)
        
        self.log("Tizim tahrirlash imkoniyatlari bilan birga ishga tushdi.")

    def init_telemetry_tab(self, parent):
        layout = QVBoxLayout(parent)
        title = QLabel("📊 DRONE TELEMETRY & FLIGHT DIAGNOSTICS")
        title.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #58a6ff;")
        layout.addWidget(title)
        
        self.telemetry_table = QTableWidget(4, 2)
        self.telemetry_table.setHorizontalHeaderLabels(["Parameter", "Status / Value"])
        self.telemetry_table.setStyleSheet("background-color: #161b22; color: #c9d1d9; gridline-color: #30363d; font-family: Consolas;")
        
        self.telemetry_table.setItem(0, 0, QTableWidgetItem("Battery Level"))
        self.telemetry_table.setItem(0, 1, QTableWidgetItem("98% [Optimal]"))
        self.telemetry_table.setItem(1, 0, QTableWidgetItem("Network Ping"))
        self.telemetry_table.setItem(1, 1, QTableWidgetItem("12 ms"))
        self.telemetry_table.setItem(2, 0, QTableWidgetItem("Current Vector (X, Y)"))
        self.telemetry_table.setItem(2, 1, QTableWidgetItem("X: 200, Y: 200"))
        self.telemetry_table.setItem(3, 0, QTableWidgetItem("Active Protocol Modules"))
        self.telemetry_table.setItem(3, 1, QTableWidgetItem("0 Loaded"))
        
        layout.addWidget(self.telemetry_table)
        
        refresh_diag_btn = QPushButton("🔄 Refresh Telemetry Status")
        refresh_diag_btn.setStyleSheet("background-color: #1f6feb; color: white; font-weight: bold; padding: 10px; border-radius: 6px;")
        refresh_diag_btn.clicked.connect(self.update_telemetry)
        layout.addWidget(refresh_diag_btn)
        
        layout.addStretch()

    def init_tools_tab(self, parent):
        layout = QVBoxLayout(parent)
        title = QLabel("🛠️ CYBER TOOLSET & CODE GENERATOR")
        title.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #da3633;")
        layout.addWidget(title)
        
        tool_desc = QLabel("Quyidagi vosita orqali tezkor buyruqlar shablonlarini generatsiya qilishingiz mumkin:")
        tool_desc.setStyleSheet("color: #8b949e;")
        layout.addWidget(tool_desc)
        
        self.snippet_box = QTextEdit()
        self.snippet_box.setReadOnly(True)
        self.snippet_box.setStyleSheet("background-color: #161b22; color: #00ffcc; font-family: Consolas; font-size: 11pt;")
        self.snippet_box.setPlainText(
            "# Standart Cyber Template:\n"
            "say System Active\n"
            "go 50\n"
            "move -30\n"
            "color #ff007f\n"
            "say Mission Complete"
        )
        layout.addWidget(self.snippet_box)
        
        copy_btn = QPushButton("📋 Namunani nusxalash")
        copy_btn.setStyleSheet("background-color: #238636; color: white; font-weight: bold; padding: 10px; border-radius: 6px;")
        copy_btn.clicked.connect(lambda: QMessageBox.information(self, "Muvaffaqiyatli", "Shablon buferga nusxalandi!"))
        layout.addWidget(copy_btn)
        
        layout.addStretch()

    def update_telemetry(self):
        self.telemetry_table.setItem(2, 1, QTableWidgetItem(f"X: {self.canvas.drone_x}, Y: {self.canvas.drone_y}"))
        self.telemetry_table.setItem(3, 1, QTableWidgetItem(f"{len(self.modules_db)} Loaded"))
        QMessageBox.information(self, "Telemetriya", "Ma'lumotlar yangilandi!")

    def log(self, text):
        self.log_area.append(f">> {text}")

    def open_function_dialog(self):
        dialog = FunctionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            self.functions_db.append(data)
            type_str = "Independent" if data["type"] == "independent" else "Dependent"
            self.func_list.addItem(f"⚡ {data['name']} [{type_str}] -> Base: {data['base']}")
            self.log(f"Funksiya yaratildi: {data['name']}")

    def edit_selected_function(self):
        row = self.func_list.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ogohlantirish", "Iltimos, tahrirlash uchun ro'yxatdan funksiya tanlang!")
            return
        
        current_data = self.functions_db[row]
        dialog = FunctionDialog(self, data=current_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_data()
            self.functions_db[row] = updated_data
            type_str = "Independent" if updated_data["type"] == "independent" else "Dependent"
            self.func_list.item(row).setText(f"⚡ {updated_data['name']} [{type_str}] -> Base: {updated_data['base']}")
            self.log(f"Funksiya yangilandi: {updated_data['name']}")

    def open_module_dialog(self):
        func_names = [f["name"] for f in self.functions_db]
        dialog = ModuleDialog(func_names, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            self.modules_db.append(data)
            self.mod_list.addItem(f"🛡️ {data['name']} (Func: {data['linked_func']})")
            self.log(f"Modul ulandi: {data['name']}")

    def edit_selected_module(self):
        row = self.mod_list.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ogohlantirish", "Iltimos, tahrirlash uchun ro'yxatdan modul tanlang!")
            return
        
        func_names = [f["name"] for f in self.functions_db]
        current_data = self.modules_db[row]
        dialog = ModuleDialog(func_names, self, data=current_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_data()
            self.modules_db[row] = updated_data
            self.mod_list.item(row).setText(f"🛡️ {updated_data['name']} (Func: {updated_data['linked_func']})")
            self.log(f"Modul yangilandi: {updated_data['name']}")

    def reset_canvas(self):
        self.canvas.drone_x = 200
        self.canvas.drone_y = 200
        self.canvas.drone_color = QColor("#00ffcc")
        self.canvas.speech_text = ""
        self.canvas.update()
        self.log("Kanvas tozalandi va boshlang'ich nuqtaga qaytildi.")

    def run_simulation(self):
        if not self.modules_db:
            QMessageBox.warning(self, "Ogohlantirish", "Avval modul yarating!")
            return
            
        self.log("--- SIMULATSIYA BOSHLANDI ---")
        for mod in self.modules_db:
            self.log(f"Modul bajarilmoqda: {mod['name']} (Funksiya: {mod['linked_func']})")
            for line in mod["commands"].split("\n"):
                line = line.strip()
                if not line:
                    continue
                parts = line.split(" ", 1)
                cmd = parts[0].lower()
                val = parts[1] if len(parts) > 1 else ""
                
                if cmd == "say":
                    self.canvas.speech_text = val
                    self.log(f"[SPRITE SAY]: {val}")
                elif cmd == "move":
                    try:
                        steps = int(val)
                        self.canvas.drone_y = max(20, min(380, self.canvas.drone_y - steps))
                        self.log(f"[SPRITE MOVE Y]: {steps}")
                    except ValueError:
                        pass
                elif cmd == "go":
                    try:
                        steps = int(val)
                        self.canvas.drone_x = max(20, min(380, self.canvas.drone_x + steps))
                        self.log(f"[SPRITE GO X]: {steps}")
                    except ValueError:
                        pass
                elif cmd == "color":
                    if val.startswith("#"):
                        self.canvas.drone_color = QColor(val)
                        self.log(f"[SPRITE COLOR]: {val}")
                
                self.canvas.update()
                QApplication.processEvents()
        self.log("--- TUGADI ---")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HighTechStudio()
    window.show()
    sys.exit(app.exec())

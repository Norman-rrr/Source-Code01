# operation_frame.py
from PyQt5.QtWidgets import QFrame

class OperationFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: white; border: 2px solid white;")
        self.setFixedSize(1000, 200)
        self.setGeometry(480, 720, 1000, 200)
        # 你可以在这里添加该框架的其他功能代码

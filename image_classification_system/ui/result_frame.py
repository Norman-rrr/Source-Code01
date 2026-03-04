# result_frame.py
import cv2
import numpy as np
from PyQt5.QtWidgets import QFrame, QLabel
from PyQt5.QtGui import QImage, QPixmap, QFontMetrics
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QFont

class ResultFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: white; border: 2px solid white;")
        self.setFixedSize(1000, 820)
        self.setGeometry(480, 100, 1000, 820)

        # 创建一个标签来显示图片
        self.result_label = QLabel(self)
        self.result_label.setGeometry(0, 0, 1000, 820)  # 设置标签大小
        self.result_label.setAlignment(Qt.AlignCenter)

    def display_results(self, im0, text="默认文本"):
        """
        接收检测结果（im0）并更新界面显示
        """
        if isinstance(im0, np.ndarray):
            # 将OpenCV图像（BGR格式）转换为QImage
            height, width, channel = im0.shape
            bytes_per_line = 3 * width
            q_image = QImage(im0.data, width, height, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)


            # 创建QPainter对象，用于在pixmap上绘制
            painter = QPainter(pixmap)

            # 设置字体（可以设置字体和大小，根据需要调整）
            font = QFont("Arial", 20)  # 可以替换为任何支持的字体
            painter.setFont(font)

            # 获取字体度量信息
            font_metrics = QFontMetrics(font)

            # 设置文字颜色（例如黑色）
            painter.setPen(Qt.red)

            # 计算文本的宽度（用于居中）
            text_width = font_metrics.width(text)

            # 计算文本的高度（用于确定y坐标）
            text_height = font_metrics.height()

            # 计算居中位置：x坐标 = (图像宽度 - 文本宽度) / 2
            x = (width - text_width) // 2

            # 动态计算y坐标，使文字位于顶部并具有一定的间距
            y = text_height   # 可以增加10的间距（你可以调整此值）

            # 在图像上绘制文字（指定坐标、文字内容）
            painter.drawText(x, y, text)  # 可以调整坐标和文本内容

            # 结束绘制
            painter.end()

            # 获取标签的当前大小
            label_width = self.result_label.width()
            label_height = self.result_label.height()

            # 调整图片大小，使其适应标签的大小，并保持宽高比
            scaled_pixmap = pixmap.scaled(label_width, label_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            # self.result_label.setPixmap(pixmap)  # 显示图像
            # 设置缩放后的图片
            self.result_label.setPixmap(scaled_pixmap)
            self.result_label.repaint()  # 强制刷新


    def display_image_path_results(self, image_path, category):
        """接收图片路径并在界面上显示图像"""
        try:
            # 使用OpenCV读取图像
            im0 = cv2.imread(image_path)
            if im0 is None:
                raise FileNotFoundError(f"无法加载图像：{image_path}")

            # 将OpenCV图像（BGR格式）转换为RGB格式
            im0 = cv2.cvtColor(im0, cv2.COLOR_BGR2RGB)

            # 将OpenCV图像（RGB格式）转换为QImage
            height, width, channel = im0.shape
            bytes_per_line = 3 * width
            q_image = QImage(im0.data, width, height, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)

            # 其他绘制文本等操作...
            # 创建QPainter对象，用于在pixmap上绘制
            painter = QPainter(pixmap)

            # 设置字体（可以设置字体和大小，根据需要调整）
            font = QFont("Arial", 20)  # 可以替换为任何支持的字体
            painter.setFont(font)

            # 获取字体度量信息
            font_metrics = QFontMetrics(font)

            # 设置文字颜色（例如黑色）
            painter.setPen(Qt.red)

            # 计算文本的宽度（用于居中）
            text_width = font_metrics.width(category)

            # 计算文本的高度（用于确定y坐标）
            text_height = font_metrics.height()

            # 计算居中位置：x坐标 = (图像宽度 - 文本宽度) / 2
            x = (width - text_width) // 2

            # 动态计算y坐标，使文字位于顶部并具有一定的间距
            y = text_height  # 可以增加10的间距（你可以调整此值）

            # 在图像上绘制文字（指定坐标、文字内容）
            painter.drawText(x, y, category)  # 可以调整坐标和文本内容

            # 结束绘制
            painter.end()

            # 获取标签的当前大小
            label_width = self.result_label.width()
            label_height = self.result_label.height()

            # 调整图片大小，使其适应标签的大小，并保持宽高比
            scaled_pixmap = pixmap.scaled(label_width, label_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            # 设置缩放后的图片
            self.result_label.setPixmap(scaled_pixmap)
            self.result_label.repaint()  # 强制刷新

        except Exception as e:
            print(f"错误: {e}")


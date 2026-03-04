import os
import re

import cv2

from ui.parameter_frame import ParameterFrame
from ui.parameterdisplay import ParameterDisplay

import sys
from PyQt5.QtWidgets import QApplication,  QVBoxLayout, QWidget,  QLabel
from PyQt5.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QTextEdit, QScrollArea, QPushButton
# 调用display_results更新图像
from ui.result_frame import ResultFrame


from PyQt5.QtWidgets import QFrame, QLabel, QTextEdit
from PyQt5.QtWidgets import QPushButton, QApplication
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QSize, Qt  # 导入 QSize


from PIL import Image
import numpy as np
import torch
from model import GoogLeNet, Inception
from torchvision import transforms
import torch.nn.functional as F  # 导入 Softmax 函数

from model import ResNet18, Residual


class BackupFrame(QFrame):
    def __init__(self, parent=None, run_detection=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: white; border: 2px solid white;")
        self.setFixedSize(440, 140)
        self.setGeometry(20, 440 + 20 + 320, 440, 140)
        # 你可以在这里添加该框架的其他功能代码

        self.set_title()  # 添加标题
        self.run_detection = run_detection  # 保存传入的检测函数

        self.is_detecting = True


        # 创建按钮
        self.button1 = QPushButton("运行代码", self)
        self.button2 = QPushButton("退出系统", self)

        # 设置按钮的位置和大小
        self.button1.setGeometry(30, 70, 170, 50)
        self.button2.setGeometry(240, 70, 170, 50)

        # 调整按钮文字大小
        font = QFont()
        font.setPointSize(14)  # 设置文字大小为14
        self.button1.setFont(font)
        self.button2.setFont(font)

        # 在界面左上角插入图片
        self.image_label = QLabel(self)
        pixmap = QPixmap("ui/image/logo.jpg")  # 替换成你的图片路径
        pixmap = pixmap.scaled(30, 30, Qt.KeepAspectRatio)  # 150x150 是图片的目标尺寸，保持比例
        self.image_label.setPixmap(pixmap)
        self.image_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)  # 设置图片在左上角

        # 设置按钮图标
        self.set_button_icon(self.button1, "ui/image/icons_run.png")  # 替换为实际路径
        self.set_button_icon(self.button2, "ui/image/icons_Esc.png")  # 替换为实际路径

        # 设置按钮的样式（包括凸起和下陷效果）
        self.set_button_style(self.button1,  background_color="#90EE90")
        self.set_button_style(self.button2,  background_color="#FFB6C1")

        # 连接按钮的点击事件
        self.button1.clicked.connect(self.run_code)
        self.button2.clicked.connect(self.exit_system)

    def set_button_icon(self, button, image_path):
        # 设置按钮的图标
        icon = QIcon(image_path)
        button.setIcon(icon)
        button.setIconSize(QSize(40, 40))  # 设置图标的大小

    def set_button_style(self, button, background_color="#f0f0f0", border_color="#ccc", pressed_color="#ddd"):
        # 设置按钮的样式
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {background_color};
                border: 2px solid {border_color};
                border-radius: 10px;
                padding: 10px 20px;
                font-size: 20px;
                font-weight: bold;
            }}
            QPushButton:pressed {{
                background-color: {pressed_color};
                border: 2px solid {border_color};
                padding: 10px 18px;  /* 点击时按钮稍微变小 */
            }}
        """)

    def set_title(self):
        title = QLabel("系统运行与退出", self)  # 设置标题文字
        title.setFont(QFont("仿宋", 18))  # 设置字体为仿宋，大小为16
        title.setAlignment(Qt.AlignCenter)  # 让文字居中
        title.setGeometry(0, 15, self.width(), 50)  # 设置位置，0为X轴，10为顶部间距，宽度为窗口宽度，高度为30
        title.setStyleSheet("color: black;  font-weight: bold;")  # 设置字体颜色为黑色

    def run_code(self):
        print("运行run代码")
        # 触发YOLO检测
        if self.run_detection:
            self.run_detection()  # 调用主窗口中的run_detection方法

    def exit_system(self):
        # 退出系统
        print("正在退出系统...")
        QApplication.quit()  # 退出应用程序



class MainWindow(QWidget):
    # update_image_signal = pyqtSignal(np.ndarray)  # 定义信号，传递图像数据
    def __init__(self):
        super().__init__()

        # 设置窗口标题
        self.setWindowTitle("深度学习图像分类系统")

        "设置界面颜色"
        # self.setStyleSheet("background-color: #FACAC2;")  # 设置背景颜色
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, 
                                            stop: 0 #FACAC2, stop: 0.85 #FACAC2, 
                                            stop: 0.85 #CCEBF3, stop: 1 #CCEBF3);
            }
        """)

        # 设置窗口大小
        # self.setGeometry(100, 100, 800, 600)
        # 调用 adjustSize() 方法使窗口大小根据内容自动调整
        # 界面大小和布局设置
        "设置界面大小的参数"
        screen = QApplication.primaryScreen()  # 获取主显示器的屏幕对象。
        screen_rect = screen.availableGeometry() # 返回屏幕的可用区域的矩形坐标，包括屏幕的宽度和高度。
        width, height = 1500, 950  # 窗口的宽度为 1000，高度为 600
        x = (screen_rect.width() - width) // 2  # 计算窗口水平方向的位置，使其居中。
        y = (screen_rect.height() - height) // 2 # 计算窗口垂直方向的位置，使其居中。
        self.setGeometry(x, y, width, height)  # 设置窗口的大小为 1000x600，并将其位置设置为 x, y。
        self.setFixedSize(width, height)  # 会将窗口的大小固定为 1000x600，这样用户就无法通过拖动窗口边界来改变窗口大小。

        # 创建一个垂直布局
        self.layout = QVBoxLayout()
        self.layout.setSpacing(15)  # 设置控件之间的间距为15像素

        # 创建一个QLabel来显示文字
        "在界面中间该界面文字信息代码"
        self.title_label = QLabel("基于深度学习图像分类系统", self)
        self.title_label.setAlignment(Qt.AlignCenter)  # 使文本居中显示
        self.layout.addWidget(self.title_label)  # 将文字标签添加到布局
        self.layout.addStretch(1)  # 在布局底部添加一个弹性空间，使文字标签保持在顶部
        # 设置文字大小和字体
        font = QFont()  # 创建一个字体对象
        font.setFamily("FangSong")  # 设置字体为 Arial（你可以根据需要换成其他字体）
        font.setPointSize(35)  # 设置字体大小为 36
        font.setBold(True)  # 设置加粗
        self.title_label.setFont(font)  # 将字体应用到 QLabel 上
        self.layout.addWidget(self.title_label)  # 将文字标签添加到布局

        # 将布局设置为窗口的布局
        self.setLayout(self.layout)

        # 创建并添加框架+
        self.result_frame = ResultFrame(self)
        # self.operation_frame = OperationFrame(self)
        self.parameter_frame = ParameterFrame(self)
        self.backup_frame = BackupFrame(self)
        self.backup_frame = BackupFrame(self, self.run_detection)  # 将 run_detection 传递给 BackupFrame
        self.parameter_display = ParameterDisplay(self)

        # 将信号连接到 ResultFrame 的 display_image_path_results 方法
        self.parameter_display.display_image.connect(self.result_frame.display_image_path_results)

    def run_detection(self):
        new_results = []
        def run(image_path, weight_path):
            # 加载模型
            model = GoogLeNet(Inception)
            # model = ResNet18(Residual)
            model.load_state_dict(torch.load(weight_path))

            # 设定测试所用到的设备，有GPU用GPU没有GPU用CPU
            device = "cuda" if torch.cuda.is_available() else 'cpu'
            model = model.to(device)

            def check_path(path):
                # 判断是否是文件夹
                if os.path.isdir(path):
                    return "文件夹"

                # 判断是否是图片文件（通过扩展名判断）
                image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp', '.jfif']
                _, ext = os.path.splitext(path)
                if ext.lower() in image_extensions:
                    return "图片"

            normalize = transforms.Normalize([0.22890568, 0.19639583, 0.1433638], [0.09950783, 0.07997292, 0.06596899])
            # normalize = transforms.Normalize([0.17263485, 0.15147247, 0.14267451], [0.0736155,  0.06216329, 0.05930814])
            # 定义数据集处理方法变量
            test_transform = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(), normalize])

            classes = ['apple', 'banana', 'grape', 'orange', 'pear']
            # classes = ['mask', 'no-mask']

            # 创建exp文件夹，并处理文件夹命名
            base_dir = 'runs'
            if not os.path.exists(base_dir):
                os.makedirs(base_dir)

            # 查找现有的exp文件夹
            exp_dir = os.path.join(base_dir, 'exp')
            if not os.path.exists(exp_dir):
                os.makedirs(exp_dir)
            else:
                # 如果exp文件夹已存在，生成类似exp1, exp2的文件夹
                i = 1
                while os.path.exists(os.path.join(base_dir, f'exp{i}')):
                    i += 1
                exp_dir = os.path.join(base_dir, f'exp{i}')  # 这里 f'exp{i}' 会被自动转换为字符串
                os.makedirs(exp_dir)

            # 转换器：将tensor转换为PIL.Image
            to_pil_image = transforms.ToPILImage()

            # 检查路径是图片文件还是文件夹
            if check_path(image_path) == "图片":
                image = Image.open(image_path)
                # 将PIL图像转换为numpy.ndarray
                image_array = np.array(image)
                image = test_transform(image)

                # 添加批次维度
                image = image.unsqueeze(0)
                with torch.no_grad():
                    model.eval()
                    image = image.to(device)
                    output = model(image)
                    pre_lab = torch.argmax(output, dim=1)
                    result = pre_lab.item()

                    probabilities = F.softmax(output, dim=1)
                    # 获取预测类别的概率 (依然是 Tensor)
                    predicted_probability = probabilities[0, result]
                    # 将概率值转换为 Python 的浮点数
                    predicted_probability_value = round(predicted_probability.item(), 2)
                # print("预测值：", classes[result])
                self.result_frame.display_results(image_array, classes[result])

                # 保存推理后的图片到对应类别的文件夹
                # 确保 result 是字符串类型
                class_folder = os.path.join(exp_dir, str(classes[result]))
                if not os.path.exists(class_folder):
                    os.makedirs(class_folder)

                # 转换tensor为PIL Image后保存
                # pil_image = to_pil_image(image.squeeze(0))  # 去掉batch维度
                result_image_path = os.path.join(class_folder, os.path.basename(image_path))
                # # pil_image.save(result_image_path)  # 保存图片
                # cv2.imwrite(result_image_path, cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR))
                pil_image = Image.fromarray(image_array)  # 将 numpy 数组转换为 PIL 图像
                pil_image.save(result_image_path)  # 保存图片
                new_results.append({"图片路径": result_image_path, "预测类别": classes[result], "预测概率": predicted_probability_value})


            else:
                # 遍历文件夹中的所有文件
                for filename in os.listdir(image_path):
                    file_path = os.path.join(image_path, filename)
                    # 判断文件是否是图片（简单通过后缀名判断）
                    if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp', '.jfif')):
                        try:
                            # 打开图片并进行处理
                            image = Image.open(file_path)
                            image_array = np.array(image)  # 转换为numpy数组用于后续操作
                            image = test_transform(image)  # 进行图片预处理

                            # 添加批次维度
                            image = image.unsqueeze(0)

                            with torch.no_grad():
                                model.eval()
                                image = image.to(device)
                                output = model(image)  # 推理
                                pre_lab = torch.argmax(output, dim=1)  # 获取预测标签
                                result = pre_lab.item()

                                probabilities = F.softmax(output, dim=1)
                                # 获取预测类别的概率 (依然是 Tensor)
                                predicted_probability = probabilities[0, result]
                                # 将概率值转换为 Python 的浮点数
                                predicted_probability_value = round(predicted_probability.item(), 2)


                            # 输出预测结果到界面
                            # print(f"文件 {filename} 的预测结果: {classes[result]}")
                            self.result_frame.display_results(image_array, classes[result])

                            # 确保 result 是字符串类型
                            class_folder = os.path.join(exp_dir, str(classes[result]))
                            if not os.path.exists(class_folder):
                                os.makedirs(class_folder)

                            # 转换tensor为PIL Image后保存
                            # pil_image = to_pil_image(image.squeeze(0))  # 去掉batch维度
                            result_image_path = os.path.join(class_folder, filename)

                            pil_image = Image.fromarray(image_array)  # 将 numpy 数组转换为 PIL 图像
                            pil_image.save(result_image_path)  # 保存图片
                            # cv2.imwrite(result_image_path, cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR))
                            new_results.append(
                                {"图片路径": result_image_path, "预测类别": classes[result], "预测概率": predicted_probability_value})

                        except Exception as e:
                            print(f"处理文件 {filename} 时发生错误: {e}")
                    else:
                        print(f"{filename} 不是有效的图片文件，跳过。")

            # 将多个检测结果传递给 `new_detection_result` 方法
            self.parameter_display.new_detection_result(new_results)



        def contains_chinese(path):
            # 判断路径中是否包含中文字符
            return bool(re.search(r'[\u4e00-\u9fff]', path))


        # # # 获取权重路径
        weight_path = self.parameter_frame.path_label3.text()
        if self.parameter_frame.path_label3.text() == "":
            # 如果没有选择任何输入，弹出提示框
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("输入权重")
            msg.setText("请输入模型的权重！数据路径不可以有中文")
            msg.setStandardButtons(QMessageBox.Ok)
            msg.exec_()  # 显示弹窗
            # 退出或其他操作
            return  # 或者你可以选择抛出异常或其他逻辑
        if contains_chinese(weight_path):
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("输入路径有中文")
            msg.setText(f"权重路径有中文，请重新选择路径！\n当前路径：{weight_path}")
            msg.setStandardButtons(QMessageBox.Ok)
            msg.exec_()
            return

        if self.parameter_frame.path_label1.text():
            # 如果选择了图片
            image_path = self.parameter_frame.path_label1.text()
            if contains_chinese(image_path):
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Warning)
                msg.setWindowTitle("输入路径有中文")
                msg.setText(f"图片路径有中文，请重新选择路径！\n当前路径：{image_path}")
                msg.setStandardButtons(QMessageBox.Ok)
                msg.exec_()
                return

        elif self.parameter_frame.path_label2.text():
            # 如果选择了文件夹
            image_path = self.parameter_frame.path_label2.text()
            if contains_chinese(image_path):
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Warning)
                msg.setWindowTitle("输入路径有中文")
                msg.setText(f"文件夹路径有中文，请重新选择路径！\n当前路径：{image_path}")
                msg.setStandardButtons(QMessageBox.Ok)
                msg.exec_()
                return

            # 用一个列表记录包含中文字符的文件
            files_with_chinese = []

            # 遍历文件夹中的所有文件，检查文件名是否包含中文
            for filename in os.listdir(image_path):
                file_path = os.path.join(image_path, filename)

                # 只检查图片文件（根据文件扩展名）
                if os.path.isfile(file_path) and filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.jfif')):
                    if contains_chinese(filename):
                        # 将包含中文的文件路径加入列表
                        files_with_chinese.append((filename, file_path))

            # 如果有中文文件，显示滚动的提示框
            if files_with_chinese:
                # 构建提示信息文本
                msg_text = "文件夹中包含中文的图片文件，请重新命名文件！\n\n"
                for filename, file_path in files_with_chinese:
                    # msg_text += f"当前文件：{filename}\n文件路径：{file_path}\n\n"
                    msg_text += f"{filename}\n"

                # 自定义对话框
                dialog = QDialog()
                dialog.setWindowTitle("图片文件名包含中文")
                layout = QVBoxLayout()

                # 创建 QTextEdit 来显示信息，并设置为只读
                text_edit = QTextEdit()
                text_edit.setText(msg_text)
                text_edit.setReadOnly(True)

                # 创建滚动区域，将 QTextEdit 放入其中
                scroll_area = QScrollArea()
                scroll_area.setWidget(text_edit)
                scroll_area.setWidgetResizable(True)

                # 创建确认按钮
                btn_ok = QPushButton("确认")
                btn_ok.clicked.connect(dialog.accept)  # 点击按钮关闭对话框

                # 添加控件到布局
                layout.addWidget(scroll_area)
                layout.addWidget(btn_ok)

                dialog.setLayout(layout)

                # 设置对话框的大小
                dialog.resize(600, 400)  # 调整对话框大小（宽600，高400）
                dialog.setFixedSize(dialog.size())  # 设置固定大小（防止调整）

                # 显示对话框
                dialog.exec_()
                return
                # 假设获取到多个结果

        # 运行检测程序
        run(image_path=image_path, weight_path=weight_path)



if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

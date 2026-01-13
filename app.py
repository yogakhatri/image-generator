import sys
import os
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QFileDialog, QLineEdit, QSpinBox, QColorDialog,
    QVBoxLayout, QHBoxLayout, QComboBox
)
from PySide6.QtGui import QColor
from image_engine import generate_images

class ImageGeneratorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Generator")
        self.resize(500, 450)

        self.base_image = ""
        self.output_dir = ""
        self.color = (0, 0, 0)

        self.init_ui()


    def init_ui(self):
        layout = QVBoxLayout()

        # Base image
        self.img_label = QLabel("No image selected")
        img_btn = QPushButton("Select Base Image")
        img_btn.clicked.connect(self.select_image)

        # Output folder
        out_btn = QPushButton("Select Output Folder")
        out_btn.clicked.connect(self.select_output)

        # Text input
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Enter text")

        # Font selector
        self.font_box = QComboBox()
        self.load_fonts()

        # Font size
        self.font_size = QSpinBox()
        self.font_size.setRange(10, 200)
        self.font_size.setValue(40)

        # Position
        self.x_pos = QSpinBox()
        self.y_pos = QSpinBox()
        self.x_pos.setRange(0, 5000)
        self.y_pos.setRange(0, 5000)

        # Image count
        self.count_box = QSpinBox()
        self.count_box.setRange(1, 500)
        self.count_box.setValue(100)

        # Color
        color_btn = QPushButton("Select Text Color")
        color_btn.clicked.connect(self.pick_color)

        # Generate button
        gen_btn = QPushButton("Generate Images")
        gen_btn.clicked.connect(self.generate)

        layout.addWidget(img_btn)
        layout.addWidget(self.img_label)
        layout.addWidget(out_btn)
        layout.addWidget(self.text_input)
        layout.addWidget(self.font_box)
        layout.addWidget(QLabel("Font Size"))
        layout.addWidget(self.font_size)
        layout.addWidget(QLabel("Text Position (X, Y)"))
        layout.addWidget(self.x_pos)
        layout.addWidget(self.y_pos)
        layout.addWidget(QLabel("Number of Images"))
        layout.addWidget(self.count_box)
        layout.addWidget(color_btn)
        layout.addWidget(gen_btn)

        self.setLayout(layout)

    def load_fonts(self):
        font_dir = "fonts"
        for file in os.listdir(font_dir):
            if file.endswith(".ttf"):
                self.font_box.addItem(file)
    def select_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", "Images (*.jpg *.png)"
        )
        if path:
            self.base_image = path
            self.img_label.setText(os.path.basename(path))

    def select_output(self):
        path = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if path:
            self.output_dir = path

    def pick_color(self):
        c = QColorDialog.getColor()
        if c.isValid():
            self.color = (c.red(), c.green(), c.blue())

    def generate(self):
        if not self.base_image or not self.output_dir:
            return

        font_path = os.path.join("fonts", self.font_box.currentText())

        generate_images(
            base_image_path=self.base_image,
            output_dir=self.output_dir,
            text=self.text_input.text(),
            font_path=font_path,
            font_size=self.font_size.value(),
            color=self.color,
            x=self.x_pos.value(),
            y=self.y_pos.value(),
            count=self.count_box.value()
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageGeneratorApp()
    window.show()
    sys.exit(app.exec())

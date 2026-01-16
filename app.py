import sys
import os
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QFileDialog, QLineEdit, QSpinBox, QColorDialog,
    QVBoxLayout, QHBoxLayout, QComboBox, QMessageBox,
    QDialog, QGridLayout, QScrollArea,
    QTextEdit, QProgressBar, QSpacerItem
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from image_engine import generate_images

class ImageGeneratorApp(QWidget):
    """Main application window for image generator with text overlay"""

    @staticmethod
    def resource_path(relative_path):
        """
        Get absolute path to resource, works for dev and PyInstaller EXE
        """
        if hasattr(sys, "_MEIPASS"):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Generator")
        self.resize(550, 500)
        self.setMinimumWidth(450)

        self.base_image = ""
        self.output_dir = ""
        self.selected_colors = []
        self.gen_btn = None

        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        # Load available fonts early
        self.available_fonts = self.load_fonts()
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area for main content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        # Content widget
        content_widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(6)
        layout.setContentsMargins(10, 10, 10, 10)

        # ===== INPUT & OUTPUT SIDE BY SIDE =====
        io_layout = QHBoxLayout()
        io_layout.setSpacing(10)

        # INPUT SECTION (Left)
        input_section = QVBoxLayout()
        input_section.setSpacing(4)
        input_title = QLabel("INPUT")
        input_title.setStyleSheet("font-weight: bold; font-size: 10px; color: #666; text-transform: uppercase; letter-spacing: 1px;")
        input_section.addWidget(input_title)

        # Base image
        img_btn = QPushButton("📁 Select Base Image")
        img_btn.clicked.connect(self.select_image)
        img_btn.setMinimumHeight(30)
        img_btn.setStyleSheet("text-align: left; padding: 5px;")
        self.img_label = QLabel("No image selected")
        self.img_label.setStyleSheet("color: #999; font-size: 9px; padding: 3px 5px;")
        input_section.addWidget(img_btn)
        input_section.addWidget(self.img_label)

        # Text input
        text_label = QLabel("Text Content")
        text_label.setStyleSheet("font-size: 10px; color: #666; font-weight: 600;")
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Enter text here...")
        self.text_input.setMaximumHeight(40)
        input_section.addWidget(text_label)
        input_section.addWidget(self.text_input)
        input_section.addStretch()

        # OUTPUT SECTION (Right)
        output_section = QVBoxLayout()
        output_section.setSpacing(4)
        output_title = QLabel("OUTPUT")
        output_title.setStyleSheet("font-weight: bold; font-size: 10px; color: #666; text-transform: uppercase; letter-spacing: 1px;")
        output_section.addWidget(output_title)

        # Output folder
        out_btn = QPushButton("📁 Select Output Folder")
        out_btn.clicked.connect(self.select_output)
        out_btn.setMinimumHeight(30)
        out_btn.setStyleSheet("text-align: left; padding: 5px;")
        self.out_label = QLabel("No folder selected")
        self.out_label.setStyleSheet("color: #999; font-size: 9px; padding: 3px 5px;")
        output_section.addWidget(out_btn)
        output_section.addWidget(self.out_label)

        # Output format
        format_label = QLabel("File Format")
        format_label.setStyleSheet("font-size: 10px; color: #666; font-weight: 600;")
        self.format_box = QComboBox()
        self.format_box.addItems(["JPG", "PNG", "WebP", "BMP", "TIFF"])
        self.format_box.setStyleSheet("padding: 4px;")
        output_section.addWidget(format_label)
        output_section.addWidget(self.format_box)

        # Organization folder
        org_label = QLabel("Folder Organization(Optional)")
        org_label.setStyleSheet("font-size: 10px; color: #666; font-weight: 600;")
        org_hint = QLabel("Creates dated subfolder. E.g., 'Campaign_A' → Campaign_A_2025-01-15")
        org_hint.setStyleSheet("font-size: 9px; color: #aaa; font-style: italic; margin: 2px 0;")
        org_hint.setWordWrap(True)
        self.folder_prefix = QLineEdit()
        self.folder_prefix.setPlaceholderText("e.g: Campaign_A")
        self.folder_prefix.setStyleSheet("padding: 4px;")
        output_section.addWidget(org_label)
        output_section.addWidget(org_hint)
        output_section.addWidget(self.folder_prefix)
        output_section.addStretch()

        # Add sections to IO layout
        io_layout.addLayout(input_section, 1)
        io_layout.addLayout(output_section, 1)
        layout.addLayout(io_layout)

        # ===== TEXT STYLING SECTION =====
        style_title = QLabel("TEXT STYLING")
        style_title.setStyleSheet("font-weight: bold; font-size: 10px; color: #666; text-transform: uppercase; letter-spacing: 1px; margin-top: 2px;")
        layout.addWidget(style_title)

        # Font size range
        size_layout = QHBoxLayout()
        size_layout.setSpacing(8)
        size_layout.addWidget(QLabel("Font Size:"), 0)
        
        self.min_font_size = QSpinBox()
        self.min_font_size.setRange(10, 200)
        self.min_font_size.setValue(20)
        self.min_font_size.setMaximumWidth(60)
        self.min_font_size.setStyleSheet("padding: 2px;")
        size_layout.addWidget(self.min_font_size, 0)
        
        size_layout.addWidget(QLabel("–"), 0)
        
        self.max_font_size = QSpinBox()
        self.max_font_size.setRange(10, 200)
        self.max_font_size.setValue(80)
        self.max_font_size.setMaximumWidth(60)
        self.max_font_size.setStyleSheet("padding: 2px;")
        size_layout.addWidget(self.max_font_size, 0)
        size_layout.addStretch()
        layout.addLayout(size_layout)

        # Color selection
        color_layout = QHBoxLayout()
        color_layout.setSpacing(8)
        self.color_mode = QComboBox()
        self.color_mode.addItems(["Random Colors", "Specific Colors"])
        self.color_mode.currentTextChanged.connect(self.on_color_mode_changed)
        self.color_mode.setMaximumWidth(140)
        self.color_mode.setStyleSheet("padding: 2px;")
        color_layout.addWidget(QLabel("Color Mode:"), 0)
        color_layout.addWidget(self.color_mode, 0)
        
        self.add_color_btn = QPushButton("+ Add Color")
        self.add_color_btn.clicked.connect(self.add_color)
        self.add_color_btn.setEnabled(False)
        self.add_color_btn.setMaximumWidth(95)
        self.add_color_btn.setMinimumHeight(28)
        self.add_color_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 3px; font-size: 10px;")
        color_layout.addWidget(self.add_color_btn, 0)
        color_layout.addStretch()
        layout.addLayout(color_layout)
        
        self.colors_label = QLabel("Using random colors")
        self.colors_label.setStyleSheet("color: #999; font-size: 9px; padding: 3px 5px;")
        layout.addWidget(self.colors_label)

        # ===== GENERATION SECTION =====
        gen_title = QLabel("GENERATION")
        gen_title.setStyleSheet("font-weight: bold; font-size: 10px; color: #666; text-transform: uppercase; letter-spacing: 1px; margin-top: 2px;")
        layout.addWidget(gen_title)

        # Image count
        count_layout = QHBoxLayout()
        count_layout.setSpacing(8)
        count_layout.addWidget(QLabel("Number of Images:"), 0)
        self.count_box = QSpinBox()
        self.count_box.setRange(1, 500)
        self.count_box.setValue(100)
        self.count_box.setMaximumWidth(70)
        self.count_box.setStyleSheet("padding: 2px;")
        count_layout.addWidget(self.count_box, 0)
        count_layout.addStretch()
        layout.addLayout(count_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumHeight(18)
        layout.addWidget(self.progress_bar)

        # Generate button
        self.gen_btn = QPushButton("🚀 Generate Images")
        self.gen_btn.clicked.connect(self.generate)
        self.gen_btn.setMinimumHeight(35)
        self.gen_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; border-radius: 3px; font-size: 11px;")
        layout.addWidget(self.gen_btn)

        content_widget.setLayout(layout)
        scroll_area.setWidget(content_widget)
        
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)

    def load_fonts(self):
        """Load all .ttf font files from the fonts directory"""
        font_dir = self.resource_path("fonts")
        font_paths = []

        if not os.path.exists(font_dir):
            print(f"Fonts directory not found at: {font_dir}")
            return font_paths

        try:
            for file in os.listdir(font_dir):
                if file.lower().endswith(".ttf"):
                    font_path = os.path.join(font_dir, file)
                    font_paths.append(font_path)
                    print(f"Loaded font: {font_path}")
        except Exception as e:
            print(f"Error loading fonts: {e}")

        return font_paths

    def on_color_mode_changed(self):
        """Handle color mode changes"""
        is_specific = self.color_mode.currentText() == "Specific Colors"
        self.add_color_btn.setEnabled(is_specific)

        if not is_specific:
            self.selected_colors = []
            self.colors_label.setText("Using random colors")

    def add_color(self):
        """Open color picker dialog"""
        dialog = MultiColorPickerDialog(self.selected_colors, self)
        if dialog.exec() == QDialog.Accepted:
            self.selected_colors = dialog.get_selected_colors()
            self.update_colors_display()

    def update_colors_display(self):
        """Update the display of selected colors"""
        if not self.selected_colors:
            self.colors_label.setText("Using random colors")
            self.colors_label.setStyleSheet("color: #999; font-size: 9px; padding: 3px 5px;")
        else:
            self.colors_label.setText(f"✓ Selected {len(self.selected_colors)} color(s) - will randomly pick for each image")
            self.colors_label.setStyleSheet("color: #0d7c0d; font-size: 9px; padding: 3px 5px; font-weight: 500;")

    def select_image(self):
        """Open file dialog to select base image"""
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", "Images (*.jpg *.png *.jpeg)"
        )
        if path:
            self.base_image = path
            filename = os.path.basename(path)
            self.img_label.setText(f"✓ {filename}")
            self.img_label.setStyleSheet("color: #0d7c0d; font-size: 9px; padding: 3px 5px; font-weight: 500;")

    def select_output(self):
        """Open folder dialog to select output directory"""
        path = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if path:
            self.output_dir = path
            folder_name = os.path.basename(path) or path
            self.out_label.setText(f"✓ {folder_name}")
            self.out_label.setStyleSheet("color: #0d7c0d; font-size: 9px; padding: 3px 5px; font-weight: 500;")

    def generate(self):
        """Generate images with text overlay"""
        # Validation
        if not self.base_image or not self.output_dir:
            QMessageBox.warning(self, "Missing Fields", "Please select base image and output folder")
            return

        if not self.text_input.toPlainText().strip():
            QMessageBox.warning(self, "Missing Fields", "Please enter text")
            return

        if not self.available_fonts:
            QMessageBox.warning(self, "No Fonts", "No fonts found in fonts folder. Please add .ttf files.")
            return

        # Check color requirements
        if self.color_mode.currentText() == "Select Specific Colors":
            if not self.selected_colors:
                QMessageBox.warning(self, "Missing Colors", "Please add at least one color for text")
                return
            colors_to_use = self.selected_colors
            randomize_color = False
        else:
            colors_to_use = None
            randomize_color = True

        # Get output format
        format_map = {
            "JPG (High Quality)": "jpg",
            "PNG (Lossless)": "png",
            "WebP (Modern)": "webp",
            "BMP (Uncompressed)": "bmp",
            "TIFF (Archive)": "tiff"
        }
        output_format = format_map.get(self.format_box.currentText(), "jpg")
        folder_prefix = self.folder_prefix.text().strip()

        # Setup progress bar
        total_images = self.count_box.value()
        self.progress_bar.setMaximum(total_images)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)
        self.gen_btn.setEnabled(False)

        def on_progress(current, total):
            """Progress callback function"""
            self.progress_bar.setValue(current)
            QApplication.processEvents()

        try:
            generate_images(
                base_image_path=self.base_image,
                output_dir=self.output_dir,
                text=self.text_input.toPlainText(),
                font_paths=self.available_fonts,
                min_font_size=self.min_font_size.value(),
                max_font_size=self.max_font_size.value(),
                colors=colors_to_use,
                count=total_images,
                output_format=output_format,
                folder_prefix=folder_prefix,
                randomize_position=True,
                randomize_font=True,
                randomize_size=True,
                randomize_color=randomize_color,
                progress_callback=on_progress
            )

            self.progress_bar.setVisible(False)
            self.gen_btn.setEnabled(True)
            QMessageBox.information(
                self, "Success",
                f"Successfully generated {total_images} images!\n\nOutput saved to selected folder"
            )
        except Exception as e:
            self.progress_bar.setVisible(False)
            self.gen_btn.setEnabled(True)
            QMessageBox.critical(self, "Error", f"Generation failed: {str(e)}")


class MultiColorPickerDialog(QDialog):
    """Dialog for selecting multiple colors"""

    def __init__(self, existing_colors, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Color Manager")
        self.resize(420, 280)
        self.selected_colors = list(existing_colors)
        self.init_ui()

    def init_ui(self):
        """Initialize dialog UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        # Instructions
        instructions = QLabel("🎨 Each image will randomly pick a color from your selection")
        instructions.setStyleSheet("color: #666; font-size: 9px; font-weight: 500;")
        layout.addWidget(instructions)

        # Color display area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: 1px solid #e0e0e0; border-radius: 4px; background: #fafafa; }")

        self.color_container = QWidget()
        self.color_layout = QGridLayout()
        self.color_layout.setSpacing(8)
        self.color_layout.setContentsMargins(8, 8, 8, 8)
        self.color_container.setLayout(self.color_layout)

        scroll_area.setWidget(self.color_container)
        layout.addWidget(scroll_area, 1)

        self.update_color_display()

        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(6)

        add_btn = QPushButton("➕ Add Color")
        add_btn.setMinimumHeight(32)
        add_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 3px; font-size: 11px;")
        add_btn.clicked.connect(self.add_color)
        button_layout.addWidget(add_btn)

        clear_btn = QPushButton("🗑️ Clear All")
        clear_btn.setMinimumHeight(32)
        clear_btn.setStyleSheet("background-color: #f44336; color: white; font-weight: bold; border-radius: 3px; font-size: 11px;")
        clear_btn.clicked.connect(self.clear_colors)
        button_layout.addWidget(clear_btn)

        ok_btn = QPushButton("✓ Done")
        ok_btn.setMinimumHeight(32)
        ok_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; border-radius: 3px; font-size: 11px;")
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def add_color(self):
        """Open color picker dialog"""
        color = QColorDialog.getColor()
        if color.isValid():
            rgb = (color.red(), color.green(), color.blue())
            if rgb not in self.selected_colors:
                self.selected_colors.append(rgb)
                self.update_color_display()

    def update_color_display(self):
        """Update visual display of selected colors"""
        # Clear layout
        while self.color_layout.count():
            item = self.color_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self.selected_colors:
            empty_label = QLabel("No colors selected")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("color: #aaa; font-size: 11px; padding: 15px;")
            self.color_layout.addWidget(empty_label, 0, 0, 1, 4)
            return

        # Display colors in grid (4 per row for compact view)
        for i, (r, g, b) in enumerate(self.selected_colors):
            row = i // 4
            col = i % 4

            # Container for color item
            container = QWidget()
            container_layout = QVBoxLayout()
            container_layout.setContentsMargins(3, 3, 3, 3)
            container_layout.setSpacing(3)

            # Color swatch (display only)
            color_swatch = QWidget()
            color_swatch.setFixedSize(70, 70)
            color_swatch.setStyleSheet(
                f"background-color: rgb({r}, {g}, {b}); "
                f"border: 2px solid #333; "
                f"border-radius: 3px;"
            )
            container_layout.addWidget(color_swatch)

            # RGB label
            rgb_label = QLabel(f"RGB\n({r},{g},{b})")
            rgb_label.setAlignment(Qt.AlignCenter)
            rgb_label.setStyleSheet("font-size: 8px; color: #555;")
            container_layout.addWidget(rgb_label)

            # Remove button
            remove_btn = QPushButton("✕")
            remove_btn.setMaximumHeight(20)
            remove_btn.setStyleSheet("background-color: #ff6b6b; color: white; font-size: 9px; border-radius: 2px; font-weight: bold;")
            remove_btn.clicked.connect(lambda checked, idx=i: self.remove_color(idx))
            container_layout.addWidget(remove_btn)

            container.setLayout(container_layout)
            self.color_layout.addWidget(container, row, col)

        # Add spacer at bottom
        spacer = QSpacerItem(20, 40)
        self.color_layout.addItem(spacer, (len(self.selected_colors) + 3) // 4, 0, 1, 4)

    def remove_color(self, index):
        """Remove color at specified index"""
        if 0 <= index < len(self.selected_colors):
            self.selected_colors.pop(index)
            self.update_color_display()

    def clear_colors(self):
        """Clear all selected colors"""
        self.selected_colors.clear()
        self.update_color_display()

    def get_selected_colors(self):
        """Return list of selected colors"""
        return self.selected_colors

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageGeneratorApp()
    window.show()
    sys.exit(app.exec())

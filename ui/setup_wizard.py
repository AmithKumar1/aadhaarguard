"""
First-run setup wizard.

PyQt6-based wizard to collect user configuration:
- Aadhaar number
- Phone number
- Notification preferences
- Security PIN
"""

import sys
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QMessageBox,
    QSpinBox,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

from core.config import Config


class OTPEndPoint(QThread):
    """Thread to test OTP endpoint (simulated)."""

    finished = pyqtSignal(bool)

    def __init__(self, aadhaar_number: str):
        super().__init__()
        self.aadhaar_number = aadhaar_number

    def run(self):
        # Simulate OTP test - in real app, would trigger actual OTP
        self.finished.emit(True)


class SetupStep(QWidget):
    """Base class for wizard steps."""

    def __init__(self, title: str, description: str):
        super().__init__()
        self.title = title
        self.description = description


class WelcomeStep(SetupStep):
    """Welcome screen."""

    def __init__(self):
        super().__init__(
            "Welcome to AadhaarGuard",
            "Your silent identity watchdog. Runs locally. Tells you instantly when Aadhaar or PAN is used.",
        )

        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Title
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel(self.description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("font-size: 14px; color: #555;")
        layout.addWidget(desc_label)

        # Features
        features = [
            "✅ 100% Local - No cloud, no server",
            "✅ Encrypted storage - AES-256",
            "✅ WhatsApp/Telegram/Email alerts",
            "✅ Runs silently in system tray",
            "⚠️  For educational purposes - comply with UIDAI ToS",
        ]

        for feature in features:
            label = QLabel(feature)
            label.setStyleSheet("font-size: 13px; padding: 5px;")
            layout.addWidget(label)

        layout.addStretch()
        self.setLayout(layout)


class AadhaarStep(SetupStep):
    """Aadhaar number input."""

    def __init__(self):
        super().__init__(
            "Enter Aadhaar Number",
            "Your Aadhaar number is stored encrypted on this machine only.",
        )

        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Title
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel(self.description)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        # Form
        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        self.aadhaar_input = QLineEdit()
        self.aadhaar_input.setPlaceholderText("12-digit Aadhaar number")
        self.aadhaar_input.setMaxLength(12)
        self.aadhaar_input.setStyleSheet("padding: 8px; font-size: 14px;")
        form_layout.addRow("Aadhaar Number:", self.aadhaar_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Mobile number linked to Aadhaar")
        self.phone_input.setMaxLength(10)
        self.phone_input.setStyleSheet("padding: 8px; font-size: 14px;")
        form_layout.addRow("Mobile Number:", self.phone_input)

        layout.addLayout(form_layout)

        # Test OTP button
        self.test_otp_btn = QPushButton("Test OTP (Optional)")
        self.test_otp_btn.setStyleSheet("padding: 8px;")
        self.test_otp_btn.setEnabled(False)
        layout.addWidget(self.test_otp_btn)

        layout.addStretch()
        self.setLayout(layout)

    def validate(self) -> bool:
        """Validate inputs."""
        aadhaar = self.aadhaar_input.text().strip()
        phone = self.phone_input.text().strip()

        if len(aadhaar) != 12 or not aadhaar.isdigit():
            QMessageBox.warning(
                self, "Invalid Aadhaar", "Please enter a valid 12-digit Aadhaar number."
            )
            return False

        if len(phone) != 10 or not phone.isdigit():
            QMessageBox.warning(
                self, "Invalid Phone", "Please enter a valid 10-digit mobile number."
            )
            return False

        return True


class NotificationsStep(SetupStep):
    """Notification preferences."""

    def __init__(self):
        super().__init__(
            "Notification Settings",
            "Choose how you want to receive alerts.",
        )

        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Title
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel(self.description)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        # Desktop notifications
        self.desktop_check = QCheckBox("Desktop Notifications (Recommended)")
        self.desktop_check.setChecked(True)
        layout.addWidget(self.desktop_check)

        # Telegram
        telegram_group = QGroupBox("Telegram Alerts")
        telegram_layout = QFormLayout()
        self.telegram_check = QCheckBox()
        self.telegram_token = QLineEdit()
        self.telegram_token.setPlaceholderText("Bot token from @BotFather")
        self.telegram_chat_id = QLineEdit()
        self.telegram_chat_id.setPlaceholderText("Your chat ID")
        telegram_layout.addRow("Enable:", self.telegram_check)
        telegram_layout.addRow("Bot Token:", self.telegram_token)
        telegram_layout.addRow("Chat ID:", self.telegram_chat_id)
        telegram_group.setLayout(telegram_layout)
        layout.addWidget(telegram_group)

        # Email
        email_group = QGroupBox("Email Alerts")
        email_layout = QFormLayout()
        self.email_check = QCheckBox()
        self.email_smtp = QLineEdit()
        self.email_smtp.setPlaceholderText("smtp.gmail.com")
        self.email_username = QLineEdit()
        self.email_username.setPlaceholderText("your@gmail.com")
        self.email_password = QLineEdit()
        self.email_password.setPlaceholderText("App password")
        self.email_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.email_recipient = QLineEdit()
        self.email_recipient.setPlaceholderText("recipient@email.com")
        email_layout.addRow("Enable:", self.email_check)
        email_layout.addRow("SMTP Server:", self.email_smtp)
        email_layout.addRow("Username:", self.email_username)
        email_layout.addRow("Password:", self.email_password)
        email_layout.addRow("Recipient:", self.email_recipient)
        email_group.setLayout(email_layout)
        layout.addWidget(email_group)

        # WhatsApp
        whatsapp_group = QGroupBox("WhatsApp Alerts (Requires Node.js sidecar)")
        whatsapp_layout = QFormLayout()
        self.whatsapp_check = QCheckBox()
        self.whatsapp_phone = QLineEdit()
        self.whatsapp_phone.setPlaceholderText("9876543210")
        whatsapp_layout.addRow("Enable:", self.whatsapp_check)
        whatsapp_layout.addRow("Phone Number:", self.whatsapp_phone)
        whatsapp_group.setLayout(whatsapp_layout)
        layout.addWidget(whatsapp_group)

        layout.addStretch()
        self.setLayout(layout)


class SecurityStep(SetupStep):
    """Security PIN setup."""

    def __init__(self):
        super().__init__(
            "Set Security PIN",
            "This PIN encrypts all your data. Don't forget it!",
        )

        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Title
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel(self.description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #d33;")
        layout.addWidget(desc_label)

        # Warning
        warning = QLabel(
            "⚠️ If you forget this PIN, you'll need to reset all your data."
        )
        warning.setStyleSheet("color: #d33; font-size: 12px;")
        layout.addWidget(warning)

        # Form
        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        self.pin_input = QLineEdit()
        self.pin_input.setPlaceholderText("4-8 digit PIN")
        self.pin_input.setMaxLength(8)
        self.pin_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pin_input.setStyleSheet("padding: 8px; font-size: 14px;")
        form_layout.addRow("PIN:", self.pin_input)

        self.pin_confirm = QLineEdit()
        self.pin_confirm.setPlaceholderText("Confirm PIN")
        self.pin_confirm.setMaxLength(8)
        self.pin_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.pin_confirm.setStyleSheet("padding: 8px; font-size: 14px;")
        form_layout.addRow("Confirm PIN:", self.pin_confirm)

        layout.addLayout(form_layout)

        # Check interval
        interval_label = QLabel("Check Interval (minutes):")
        layout.addWidget(interval_label)

        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(5, 1440)
        self.interval_spin.setValue(30)
        self.interval_spin.setStyleSheet("padding: 5px; font-size: 14px;")
        layout.addWidget(self.interval_spin)

        layout.addStretch()
        self.setLayout(layout)

    def validate(self) -> bool:
        """Validate PIN."""
        pin = self.pin_input.text().strip()
        confirm = self.pin_confirm.text().strip()

        if len(pin) < 4:
            QMessageBox.warning(
                self, "Invalid PIN", "PIN must be at least 4 digits."
            )
            return False

        if pin != confirm:
            QMessageBox.warning(self, "PIN Mismatch", "PINs do not match.")
            return False

        return True


class SetupWizard(QMainWindow):
    """Main setup wizard window."""

    def __init__(self, config: Config):
        super().__init__()
        self.config = config
        self.steps = []
        self.current_step = 0

        self._init_ui()

    def _init_ui(self):
        """Initialize UI."""
        self.setWindowTitle("AadhaarGuard Setup")
        self.setMinimumSize(600, 500)
        self.setMaximumSize(700, 600)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout()
        central.setLayout(main_layout)

        # Stack widget for steps
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        # Create steps
        self.steps = [
            WelcomeStep(),
            AadhaarStep(),
            NotificationsStep(),
            SecurityStep(),
        ]

        for step in self.steps:
            self.stack.addWidget(step)

        # Navigation buttons
        nav_layout = QHBoxLayout()

        self.back_btn = QPushButton("Back")
        self.back_btn.clicked.connect(self._prev_step)
        self.back_btn.setEnabled(False)
        nav_layout.addWidget(self.back_btn)

        nav_layout.addStretch()

        self.next_btn = QPushButton("Next")
        self.next_btn.clicked.connect(self._next_step)
        nav_layout.addWidget(self.next_btn)

        main_layout.addLayout(nav_layout)

    def _prev_step(self):
        """Go to previous step."""
        if self.current_step > 0:
            self.current_step -= 1
            self.stack.setCurrentIndex(self.current_step)
            self.back_btn.setEnabled(self.current_step > 0)
            self.next_btn.setText("Next" if self.current_step < len(self.steps) - 1 else "Finish")

    def _next_step(self):
        """Go to next step or finish."""
        # Validate current step
        current = self.steps[self.current_step]

        if isinstance(current, AadhaarStep):
            if not current.validate():
                return
            self.config.set_aadhaar(current.aadhaar_input.text().strip())
            self.config.phone = current.phone_input.text().strip()

        elif isinstance(current, NotificationsStep):
            self.config.desktop_enabled = current.desktop_check.isChecked()
            self.config.telegram_enabled = current.telegram_check.isChecked()
            self.config.telegram_bot_token = current.telegram_token.text().strip()
            self.config.telegram_chat_id = current.telegram_chat_id.text().strip()
            self.config.email_enabled = current.email_check.isChecked()
            self.config.email_smtp_server = current.email_smtp.text().strip() or "smtp.gmail.com"
            self.config.email_username = current.email_username.text().strip()
            self.config.email_password = current.email_password.text().strip()
            self.config.email_recipient = current.email_recipient.text().strip()
            self.config.whatsapp_enabled = current.whatsapp_check.isChecked()
            self.config.whatsapp_phone = current.whatsapp_phone.text().strip()

        elif isinstance(current, SecurityStep):
            if not current.validate():
                return
            self.config.check_interval_minutes = current.interval_spin.value()

        # Navigate
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self.stack.setCurrentIndex(self.current_step)
            self.back_btn.setEnabled(True)
            self.next_btn.setText("Finish" if self.current_step == len(self.steps) - 1 else "Next")
        else:
            self._finish()

    def _finish(self):
        """Finish wizard and save config."""
        pin = self.steps[3].pin_input.text().strip()

        try:
            self.config.save(pin)
            QMessageBox.information(
                self,
                "Setup Complete",
                "AadhaarGuard is now configured!\n\n"
                "The application will start monitoring in the system tray.\n\n"
                "Remember your PIN - you'll need it to change settings.",
            )
            self.accept()
        except Exception as e:
            QMessageBox.critical(
                self,
                "Setup Failed",
                f"Failed to save configuration:\n{e}",
            )

    def accept(self):
        """Close wizard."""
        self.close()


def run_setup_wizard(config: Config):
    """Run the setup wizard."""
    app = QApplication(sys.argv)
    wizard = SetupWizard(config)
    wizard.show()
    app.exec()

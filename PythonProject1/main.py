import sys
from PyQt5.QtWidgets import QApplication
from ui import SystemApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SystemApp()
    window.show()
    sys.exit(app.exec_())

import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView

app = QApplication(sys.argv)
w = QMainWindow()
v = QWebEngineView()
v.setHtml("<h1>hi</h1>")
w.setCentralWidget(v)
w.show()
sys.exit(app.exec())

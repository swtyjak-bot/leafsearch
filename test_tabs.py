import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget
from PyQt6.QtWebEngineWidgets import QWebEngineView

app = QApplication(sys.argv)
w = QMainWindow()
tabs = QTabWidget()
v = QWebEngineView()
v.setHtml("<h1>tab test</h1>")
tabs.addTab(v, "One")
w.setCentralWidget(tabs)
w.show()
print("shown")
sys.exit(app.exec())

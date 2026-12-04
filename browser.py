import sys
from PyQt6.QtCore import QUrl
from PyQt6.QtWidgets import (QApplication, QMainWindow, QToolBar, QLineEdit,
                             QPushButton, QTabWidget)
from PyQt6.QtWebEngineWidgets import QWebEngineView

HOME = "http://127.0.0.1:5001"
SEARCH = "http://127.0.0.1:5001/?q="


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MyBrowser")
        self.resize(1200, 820)
        self.views = {}

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.tab_changed)
        self.setCentralWidget(self.tabs)

        bar = QToolBar("Nav")
        bar.setMovable(False)
        self.addToolBar(bar)

        back = QPushButton("\u2190")
        back.setFixedWidth(34)
        back.clicked.connect(self.go_back)
        bar.addWidget(back)

        fwd = QPushButton("\u2192")
        fwd.setFixedWidth(34)
        fwd.clicked.connect(self.go_forward)
        bar.addWidget(fwd)

        rel = QPushButton("\u21bb")
        rel.setFixedWidth(34)
        rel.clicked.connect(self.go_reload)
        bar.addWidget(rel)

        self.urlbar = QLineEdit()
        self.urlbar.setPlaceholderText("Search leafsearch or type a URL")
        self.urlbar.returnPressed.connect(self.go)
        bar.addWidget(self.urlbar)

        newtab = QPushButton("+")
        newtab.setFixedWidth(34)
        newtab.clicked.connect(lambda: self.new_tab(QUrl(HOME)))
        bar.addWidget(newtab)

        self.new_tab(QUrl(HOME))

    def view(self):
        return self.views.get(self.tabs.currentIndex())

    def new_tab(self, url):
        view = QWebEngineView()
        i = self.tabs.addTab(view, "New Tab")
        self.views[i] = view
        view.urlChanged.connect(lambda u, v=view: self.sync_url(v, u))
        view.titleChanged.connect(lambda t, v=view: self.set_tab_title(v, t))
        self.tabs.setCurrentIndex(i)
        view.setUrl(url)

    def set_tab_title(self, view, title):
        for i, v in self.views.items():
            if v is view and i < self.tabs.count():
                self.tabs.setTabText(i, (title or "New Tab")[:22])
                break

    def close_tab(self, i):
        v = self.views.pop(i, None)
        self.tabs.removeTab(i)
        if v:
            v.deleteLater()
        # indices shifted after removal; rebuild the map
        self.views = {self.tabs.indexOf(w): w for w in self.views.values()
                      if self.tabs.indexOf(w) != -1}
        if self.tabs.count() == 0:
            self.new_tab(QUrl(HOME))

    def tab_changed(self, i):
        v = self.views.get(i)
        if v:
            self.urlbar.setText(v.url().toString())

    def sync_url(self, view, url):
        if view is self.view():
            self.urlbar.setText(url.toString())

    def go_back(self):
        v = self.view()
        if v: v.back()

    def go_forward(self):
        v = self.view()
        if v: v.forward()

    def go_reload(self):
        v = self.view()
        if v: v.reload()

    def go(self):
        text = self.urlbar.text().strip()
        if not text:
            return
        if "." in text and " " not in text:
            url = QUrl(text if "://" in text else "https://" + text)
        else:
            url = QUrl(SEARCH + text.replace(" ", "+"))
        v = self.view()
        if v:
            v.setUrl(url)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("MyBrowser")
    b = Browser()
    b.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

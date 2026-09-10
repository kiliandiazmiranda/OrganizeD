# Tema oscuro
DARK = """
QMainWindow, QWidget {
    background: #0b1020;
    color: #e7edf7;
    font-family: "Segoe UI";
}
QFrame#card {
    background: #121a2b;
    border: 1px solid #25314a;
    border-radius: 14px;
}
QLabel#title {
    font-size: 30px;
    font-weight: 700;
}
QLabel#subtitle {
    color: #8e9bb3;
    font-size: 14px;
}
QLabel#metricTitle {
    color: #8e9bb3;
    font-size: 12px;
    font-weight: 600;
}
QLabel#metricValue {
    font-size: 24px;
    font-weight: 700;
}
QPushButton {
    background: #18233a;
    color: #e7edf7;
    border: 1px solid #2b3955;
    border-radius: 9px;
    padding: 10px 16px;
    font-weight: 600;
}
QPushButton:hover {
    background: #22304b;
}
QPushButton#primary {
    background: #2563eb;
    border: none;
    color: white;
}
QPushButton#primary:hover {
    background: #1d4ed8;
}
QPushButton#danger {
    background: #b4233c;
    border: none;
    color: white;
}
QPushButton#danger:hover {
    background: #d02d49;
}
QLineEdit {
    background: #111a2d;
    border: 1px solid #2b3955;
    border-radius: 9px;
    padding: 10px;
}
QTableWidget {
    background: #10182a;
    alternate-background-color: #121d31;
    border: 1px solid #25314a;
    border-radius: 12px;
    gridline-color: #202d45;
}
QHeaderView::section {
    background: #18233a;
    color: #9eabc0;
    border: none;
    padding: 10px;
    font-weight: 600;
}
QProgressBar {
    background: #121a2b;
    border: none;
    border-radius: 6px;
    height: 8px;
}
QProgressBar::chunk {
    background: #2563eb;
    border-radius: 6px;
}
"""

# Tema claro
LIGHT = """
QMainWindow, QWidget {
    background: #f5f7fb;
    color: #172033;
    font-family: "Segoe UI";
}
QFrame#card {
    background: white;
    border: 1px solid #e2e7ef;
    border-radius: 14px;
}
QLabel#title {
    font-size: 30px;
    font-weight: 700;
}
QLabel#subtitle {
    color: #718096;
    font-size: 14px;
}
QLabel#metricTitle {
    color: #718096;
    font-size: 12px;
    font-weight: 600;
}
QLabel#metricValue {
    font-size: 24px;
    font-weight: 700;
}
QPushButton {
    background: white;
    color: #172033;
    border: 1px solid #d7deea;
    border-radius: 9px;
    padding: 10px 16px;
    font-weight: 600;
}
QPushButton:hover {
    background: #eef3fa;
}
QPushButton#primary {
    background: #2563eb;
    border: none;
    color: white;
}
QPushButton#danger {
    background: #dc354f;
    border: none;
    color: white;
}
QLineEdit {
    background: white;
    border: 1px solid #d7deea;
    border-radius: 9px;
    padding: 10px;
}
QTableWidget {
    background: white;
    alternate-background-color: #f8faff;
    border: 1px solid #e2e7ef;
    border-radius: 12px;
    gridline-color: #edf0f5;
}
QHeaderView::section {
    background: #edf2f8;
    color: #56657a;
    border: none;
    padding: 10px;
    font-weight: 600;
}
QProgressBar {
    background: #e8edf5;
    border: none;
    border-radius: 6px;
    height: 8px;
}
QProgressBar::chunk {
    background: #2563eb;
    border-radius: 6px;
}
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QHBoxLayout, QLabel, QPushButton, QComboBox
from PyQt6 import uic

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import sympy as sp
import numpy as np

import scipy.integrate as integrate

from simpsonsRule import simpsonsRule


class MplCanvas(FigureCanvas):
    def __init__(self):
        fig = Figure(figsize=(5, 4), dpi=100, facecolor='#1e1e2e')
        self.axes = fig.add_subplot(111)
        self.axes.set_facecolor('#1e1e2e')
        self.axes.tick_params(colors='white')
        self.axes.xaxis.label.set_color('white')
        self.axes.yaxis.label.set_color('white')
        super().__init__(fig)


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("design.ui", self)

        self.input_combo.addItems(["Discrete Data", "Continuous Function"])

        self.points_layout = QVBoxLayout(self.scrollAreaWidgetContents)
        self.points_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.points_layout.setContentsMargins(5, 5, 5, 5)
        self.points_layout.setSpacing(4)


        self.canvas = MplCanvas()
        graph_layout = QVBoxLayout(self.graph)
        graph_layout.addWidget(self.canvas)

        self.points_x = []
        self.points_y = []

        self.btn_add_point.clicked.connect(self.add_point)
        self.btn_calc.clicked.connect(self.run_calculation)

    def parse_math_input(self, text):
        try:
            expr = sp.sympify(text)

            return sp.sympify(expr)
        except:
            return None

    def add_point(self):
        x_val = self.parse_math_input(self.input_x.text())
        y_val = self.parse_math_input(self.input_y.text())

        if x_val is None or y_val is None:
            self.output.append("Error: Input not a number.")
            return

        self.points_x.append(x_val)
        self.points_y.append(y_val)

        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(5, 2, 5, 2)

        lbl = QLabel(f"({x_val}, {y_val})")
        btn_del = QPushButton("X")
        btn_del.setFixedWidth(30)
        btn_del.setStyleSheet("background-color: #ff4444; color: white; font-weight: bold;")

        def delete_point():
            for i in range(len(self.points_x)):
                if self.points_x[i] == x_val and self.points_y[i] == y_val:
                    self.points_x.pop(i)
                    self.points_y.pop(i)
                    break

            row_widget.deleteLater()

        btn_del.clicked.connect(delete_point)

        row_layout.addWidget(lbl)
        row_layout.addWidget(btn_del)

        self.points_layout.addWidget(row_widget)

        self.input_x.clear()
        self.input_y.clear()
        self.input_x.setFocus()

    def get_math_context(self, x_val):
        return {
            "np": np,
            "x": x_val,
            "sin": np.sin,
            "cos": np.cos,
            "tan": np.tan,
            "arcsin": np.arcsin,
            "arccos": np.arccos,
            "arctan": np.arctan,
            "exp": np.exp,
            "log": np.log,
            "log10": np.log10,
            "sqrt": np.sqrt,
            "pi": np.pi,
            "e": np.e,
            "abs": np.abs,
            "pow": np.power
        }

    def run_calculation(self):
        self.output.clear()

        selected_input = self.input_combo.currentText()

        func = []

        n = 0

        if selected_input == "Discrete Data":
            if len(self.points_x) < 3:
                self.output.append("Error: At least 3 points needed!")
                return
            n = len(self.points_x)

            if n % 2 != 1:
                self.output.append("Error: must have at least odd number of points!")
                return

            for i in range(n - 1):
                for j in range(n - i - 1):
                    if self.points_x[j] > self.points_x[j + 1]:
                        self.points_x[j], self.points_x[j + 1] = self.points_x[j + 1], self.points_x[j]
                        self.points_y[j], self.points_y[j + 1] = self.points_y[j + 1], self.points_y[j]
            func = self.points_y
            a, b = self.points_x[0], self.points_x[n - 1]

        if selected_input == "Continuous Function":
            if not self.input_f.text():
                self.output.append("Error: Input function missing!")
                return
            try:
                y_true = eval(self.input_f.text(), {"__builtins__": None}, self.get_math_context(1))
            except:
                self.output.append("Error: Not a function")
                return

            if not self.input_a.text() or not self.input_b.text() or not self.input_n.text():
                self.output.append("Error: a or b or n missing!")
                return
            try:
                n = int(self.input_n.text())
                a = int(self.input_a.text())
                b = int(self.input_b.text())
            except:
                self.output.append("Error: parameter not a number!")
                return
            if n == 0:
                self.output.append("Error: n can't be 0!")
                return
            if n % 2 != 0:
                self.output.append("Error: n must be an even number!")
                return

            deltaX = (b - a) / n
            for i in range(0, n):
                func.append(eval(self.input_f.text(), {"__builtins__": None}, self.get_math_context(a + (deltaX * i))))
            func.append(eval(self.input_f.text(), {"__builtins__": None}, self.get_math_context(b)))

        s = simpsonsRule(func, a, b)
        self.output.append(f"<b>Approximated area: </b>{s:.6f}")
        if selected_input == "Continuous Function":
            x = sp.Symbol("x")
            expr = sp.sympify(self.input_f.text())
            f = sp.lambdify(x, expr)
            area_true, _ = integrate.quad(f, a, b)
            error = abs(s - area_true)
            self.output.append(f"<b>Absolute error(scipy.integrate): </b>{error:.6f}")


        self.plot_result(selected_input, a, b, n)

    def plot_result(self, selected_input, a, b, n):
        self.canvas.axes.clear()
        self.canvas.axes.set_facecolor('#1e1e2e')
        self.canvas.axes.tick_params(colors='white')

        if selected_input == "Discrete Data":
            x_nodes = np.array([float(val) for val in self.points_x])
            y_nodes = np.array([float(val) for val in self.points_y])
            n = len(x_nodes) - 1

        elif selected_input == "Continuous Function":
            x_sym = sp.Symbol("x")
            expr = sp.sympify(self.input_f.text())
            f_lambdified = sp.lambdify(x_sym, expr, modules=['numpy'])

            x_nodes = np.linspace(float(a), float(b), n + 1)
            y_nodes = f_lambdified(x_nodes)

            x_smooth = np.linspace(float(a), float(b), 200)
            self.canvas.axes.plot(x_smooth, f_lambdified(x_smooth), color='#89b4fa',
                                  linewidth=1, linestyle='--', alpha=0.5, label="Original f(x)")

        first_parabola = True

        for i in range(0, n, 2):
            x0, x1, x2 = x_nodes[i], x_nodes[i + 1], x_nodes[i + 2]
            y0, y1, y2 = y_nodes[i], y_nodes[i + 1], y_nodes[i + 2]

            h = (x2 - x0) / 2
            x_middle = x1

            A = (y0 - 2 * y1 + y2) / (2 * h ** 2)
            B = (y2 - y0) / (2 * h)
            C = y1

            x_parabola = np.linspace(x0, x2, 50)
            x_local = x_parabola - x_middle
            y_parabola = A * x_local ** 2 + B * x_local + C

            lbl = "Simpsons parabolas" if first_parabola else ""
            self.canvas.axes.plot(x_parabola, y_parabola, color='#f38ba8', linewidth=2.5, label=lbl)

            self.canvas.axes.fill_between(x_parabola, y_parabola, 0, color='#f38ba8', alpha=0.25)

            first_parabola = False

        self.canvas.axes.scatter(x_nodes, y_nodes, color='#a6e3a1', zorder=5, label="Integration nodes")

        for x_n, y_n in zip(x_nodes, y_nodes):
            self.canvas.axes.vlines(x_n, 0, y_n, colors='gray', linestyles=':', alpha=0.4)

        self.canvas.axes.axhline(0, color='white', linewidth=0.8, alpha=0.5)
        self.canvas.axes.set_title("Simpsons rule", color='white', fontsize=12)
        self.canvas.axes.legend(loc="upper right", facecolor='#1e1e2e', edgecolor='white', labelcolor='white')
        self.canvas.axes.grid(True, color='gray', linestyle=':', alpha=0.2)

        self.canvas.draw()
from PyQt5.QtCore import pyqtSignal, Qt
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget,QLabel
from PyQt5.QtCore import QTimer
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from pynput import mouse
import matplotlib.pyplot as plt
from pyqtgraph import PlotWidget

class MouseSignalPlotter(QLabel):
    positions=pyqtSignal(list)
    def __init__(self,parent=None):
        super(MouseSignalPlotter, self).__init__(parent)
        # Initialize variables to store mouse vertical movement data
        self.mouse_vertical_positions = []

        # Set up the mouse listener
        self.mouse_listener = mouse.Listener(on_move=self.on_mouse_move)
        self.mouse_listener.start()

        # Set up a timer to update the plot periodically
 
        
    def on_mouse_move(self, x, y):
        # Store only the vertical mouse position
        self.mouse_vertical_positions.append(y)
        self.val=y
        
    
    def mousePressEvent(self,event):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_plot)
        self.timer.start(100)  # Update plot every 100 milliseconds
        self.pressed=True
        
    def update_plot(self):
        if self.pressed:
            self.positions.emit(self.mouse_vertical_positions)


    def mouseReleaseEvent(self, event):
        self.pressed=False
        self.timer.stop()
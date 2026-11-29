# -*- coding: utf-8 -*-
"""
Created on Wed Dec  6 12:39:16 2023

@author: amrdo
"""

from PyQt5.QtWidgets import QMainWindow, QApplication,QLabel
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5 import QtWidgets
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as Canvas
import pyqtgraph
from pyqtgraph import PlotWidget
import matplotlib 
import math
#import functions

class MainPlotWidget(PlotWidget):
    dragged= pyqtSignal(object)
    select=pyqtSignal(object)
    released=pyqtSignal()
    def __init__(self,parent=None):
        super(MainPlotWidget, self).__init__(parent)
        self.prev_pos = None
        self.pressed=False
 
    def mousePressEvent(self, event):
        self.prev_pos = event.pos()
        self.pressed=True
        self.select.emit(event)

    def mouseMoveEvent(self, event):
        global xloc
        global yloc
        if self.prev_pos and self.pressed:
            self.dragged.emit(event)
        self.prev_pos = event.pos()
        

    def mouseReleaseEvent(self, event):
        self.prev_pos = None
        self.pressed=False
        self.released.emit()
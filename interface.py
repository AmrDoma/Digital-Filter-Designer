import sys
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5 import QtCore,QtWidgets,QtGui
import MainPlotWidget
from pyqtgraph import PlotWidget
from MouseSignalPlotter import MouseSignalPlotter
import functions


def initConnectors(self):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Expiration Monitor")
        
        
    self.phase=self.findChild(MainPlotWidget.MainPlotWidget , "phase")
    self.magnitude=self.findChild(MainPlotWidget.MainPlotWidget , "magnitude") 
    self.zplane=self.findChild(MainPlotWidget.MainPlotWidget , "zplane") 
    
    self.realsignal=self.findChild(PlotWidget , "realsignal") 
    self.filteredsignal=self.findChild(PlotWidget , "filteredsignal") 
    
    self.realsignal.getViewBox().enableAutoRange()
    #self.realsignal.getViewBox().setAutoPan(x=True,y=True)
    #self.realsignal.getViewBox().setLimits(xMin=0,minXRange=1)
    self.realsignal.getViewBox().setLimits(xMin=0)
    self.filteredsignal.getViewBox().enableAutoRange()
    #self.filteredsignal.getViewBox().setAutoPan(x=True,y=True)
    self.filteredsignal.getViewBox().setLimits(xMin=0)
    self.realsignal.getViewBox().setXLink(self.filteredsignal)
    self.realsignal.getViewBox().setYLink(self.filteredsignal)
    self.p1 = self.realsignal.plot()
    self.p2=self.filteredsignal.plot()
 
   
    
    self.zplane.setTitle("Z-Plane")
    self.magnitude.setTitle("Magnitude")
    self.phase.setTitle("Phase")
    
    self.realsignal.setTitle("Real Signal")
    self.filteredsignal.setTitle("Filtered Signal")
    
    self.zplane.dragged.connect(lambda event:functions.dragupdate(self,event))
    self.zplane.select.connect(lambda event:functions.select(self,event) )
    self.zplane.setMenuEnabled(False)  # Disable context menu
    self.zplane.setXRange(-2,2)
    self.zplane.setYRange(-2,2)
    self.zplane.getViewBox().setMouseEnabled(x=False, y=False)  # Disable panning
    self.zplane.setAspectLocked(True)
    self.zeros = []
    self.poles = []
    self.hasconjugates=[]
    self.isconjugate=[]
    self.zplane.setMouseTracking(True)

    self.mousedata=[]    

    self.xlabel=self.findChild(QtWidgets.QLCDNumber , "xlabel") 
    self.ylabel=self.findChild(QtWidgets.QLCDNumber , "ylabel") 
    
    self.conjugate=self.findChild(QtWidgets.QCheckBox , "conjugateCheck")
    self.conjugate.stateChanged.connect(lambda:functions.updatepoints(self))
    self.conjugate.setTristate(False)
    self.addZero=self.findChild(QtWidgets.QPushButton , "addZero") 
    self.addPole=self.findChild(QtWidgets.QPushButton , "addPole") 
    self.clearZeros=self.findChild(QtWidgets.QPushButton , "clearZeros") 
    self.clearPoles=self.findChild(QtWidgets.QPushButton , "clearPoles") 
    self.clearAll=self.findChild(QtWidgets.QPushButton , "clearAll") 
    
    self.browse=self.findChild(QtWidgets.QPushButton , "browse") 
    self.browse.clicked.connect(lambda:functions.browse(self))

    self.pause=self.findChild(QtWidgets.QPushButton , "pause") 
    self.pause.clicked.connect(lambda:functions.pause(self))

    self.clearZeros.clicked.connect(lambda:functions.clear_zeros(self))
    self.clearPoles.clicked.connect(lambda:functions.clear_poles(self))
    self.clearAll.clicked.connect(lambda:functions.clear_all(self))
    
    self.touchpad=self.findChild(MouseSignalPlotter,'Touchpad')
    self.touchpad.positions.connect(lambda arr:functions.updateMousePlot(self,arr))
    self.touchpad.setPixmap(QtGui.QPixmap('arrow.png'))
    self.selected=-1

    self.realref=self.realsignal.plot()
    self.filteredref=self.filteredsignal.plot()
    
    self.correctedphase=self.findChild(PlotWidget,"corrected_phase")
    self.allpassphase=self.findChild(PlotWidget,"allpassphase")
    self.allpasszplane=self.findChild(MainPlotWidget.MainPlotWidget,"allpassz")
    self.allpasszplane.setTitle("All-Pass Z-Plane")
    self.allpasscbox=self.findChild(QtWidgets.QComboBox,"comboBox")
    self.allpasscbox.activated.connect(lambda:functions.apply_allpass(self))
    self.allpasszplane.setMenuEnabled(False)  # Disable context menu
    self.allpasszplane.setXRange(-1.5,1.5)
    self.allpasszplane.setYRange(-1.5,1.5)
    self.allpasszplane.getViewBox().setMouseEnabled(x=False, y=False)  # Disable panning
    self.allpasszplane.setAspectLocked(True)
    self.allpassinput=self.findChild(QtWidgets.QLineEdit,"lineEdit")
  
    
    self.speedslider=self.findChild(QtWidgets.QSlider,"speedSlider")
    self.speedslider.valueChanged.connect(lambda: functions.updateTimer(self))
    
    
    self.applyfilterbtn=self.findChild(QPushButton,"applyfilter")
    self.applyfilterbtn.clicked.connect(lambda:functions.applied_allpass_filter(self))
    self.addfilterbtn=self.findChild(QPushButton,"addfilter")
    self.addfilterbtn.clicked.connect(lambda:functions.add_filter(self))
    self.addfilterbtn.clicked.connect(lambda:functions.clear_input(self))
    self.removefilter=self.findChild(QPushButton,"removefilter")
    self.removefilter.clicked.connect(lambda:functions.remove_filter(self))
    self.addconvfilter=self.findChild(QPushButton,"convolutebutton")
    self.addconvfilter.clicked.connect(lambda:functions.addfilterstoconv(self))
    
    self.saved_signal=[]
    self.Time=0
    functions.draw_unit_circle(self,self.zplane)
    functions.draw_unit_circle(self,self.allpasszplane)
    functions.updateplot(self)
    functions.input_combobox(self)
    self.combined_filters=0




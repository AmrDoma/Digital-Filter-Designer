import sys
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5 import QtCore,QtWidgets
#import MainPlotWidget
import math
import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
from pyqtgraph import PlotWidget
from scipy.signal import zpk2ss, ss2zpk, tf2zpk, zpk2tf
from scipy.signal import freqz,convolve
from numpy import asarray, tan, array, pi, arange, cos, log10, unwrap, angle
import copy
from PyQt5.QtWidgets import QFileDialog
import pandas as pd
from scipy.fft import rfft ,rfftfreq, irfft
import wfdb
allpasslist=[]
filter_list = [
    "-0.9+0j",
    "-0.5+0j",
    "0.5+0j",
    "0.9+0j",
    "0.5+0.5j", 
    "0+0j",
    "1+0.5j", 
    "1+1j",
    "1+2j",
    "2+0.5j",
    "2+2j"
]
adding_conv_list=[]
all_pass_values=[]
for i in range(2):
    all_pass_values.append(0)
combined_filters_conv=[]

def trunc(original_float,decimal_places):
    truncated_towards_zero = math.floor(original_float * 10**decimal_places) / 10**decimal_places
    return truncated_towards_zero #Truncates the value to the decimal place chosen

def coordinates(self,event):
    coords=self.zplane.plotItem.vb.mapSceneToView(event.pos())
    currx=trunc(coords.x(),1)
    curry=trunc(coords.y(),1) # Saves the coordinates of the mouse after getting it
    return currx,curry

def checkconj(self,point):
    if point in self.hasconjugates:
        return self.hasconjugates.index(point)
    else:
        return -1

def findindexinlist(self,point):
    try:
        index=self.zeros.index(point)
    except:
            print("Not a zero!")
    try:
        index2=self.poles.index(point)
    except:
        print("Not a pole!")
    if index or index2:
        return point
    return -1
def select(self,event):
    currx,curry=coordinates(self,event)
    if curry<0:
        return
    
    self.xlabel.display(currx)
    self.ylabel.display(curry) #Updating LCDs
    coordslist=[] #Initializing an empty coordinate list for all available points
    self.selected=-1 #Setting current selected to None
    items=self.zplane.getPlotItem().dataItems
    for i in range(len(self.zeros)+len(self.poles)):
        test= items[i]
        x=test.data[0][0]
        y=test.data[0][1]
        coords=(x,y)
        coordslist.append(coords) 
        #This method appends all available points in a list, to ensure the
        #list is always updated
        
    for i in range(len(self.zeros)+len(self.poles)):
        if (coordslist[i][0]==currx or coordslist[i][0]==currx+0.1) and (coordslist[i][1]==curry or coordslist[i][1]==curry+0.1):
            if event.button() == Qt.LeftButton:
                
                self.selected=i #Setting the selected to the currently pressed on
                item=self.zplane.getPlotItem().dataItems[i]
                item.setPen('y')
                resetcolors(self,item)
                updateconj(self,i)
                return
            elif event.button() == Qt.RightButton:
                deletepoint(self,i) #Detects right click and deletes the selected point instead
                return
    if event.button()==Qt.LeftButton:
        addpole(self,currx,curry)
    elif event.button()==Qt.RightButton:
        addzero(self,currx,curry)

def updateconj(self,i):
    if checkconj(self,self.zplane.getPlotItem().dataItems[i])!=-1:
        self.conjugate.setChecked(True)
    else:
        self.conjugate.setChecked(False)
            
            
def resetcolors(self,i):
    for item in self.zplane.getPlotItem().dataItems:
        if item==i:
            continue
        if item in self.poles:
            item.setPen('b')
        if item in self.zeros:
            item.setPen('r')
            
            
def deletepoint(self,indexinZ):
    todelete=self.zplane.getPlotItem().dataItems[indexinZ] #Grabbing object to delete from zplane
    hasconj= checkconj(self,todelete)
    if todelete in self.zeros: #Checking if the object is a zero
        indexinzeros=self.zeros.index(todelete)
        self.zeros.pop(indexinzeros) #Removing it
        if hasconj!=-1:
            conjobj=self.hasconjugates.pop(hasconj)
            conjobj=self.isconjugate.pop(hasconj)#If it has a conjugate, removes it too
            self.zeros.pop(indexinzeros)
        if todelete in self.isconjugate:
            self.isconjugate.pop(self.isconjugate.index(indexinzeros))
    elif todelete in self.poles: #Checking if the object is a pole

        realindex=self.poles.index(todelete)

        self.poles.pop(realindex) #Removing it
        if hasconj!=-1:
            conjobj=self.hasconjugates.pop(hasconj)
            conjobj=self.isconjugate.pop(hasconj)#If it has a conjugate, removes it too
            self.poles.pop(realindex)
        if todelete in self.isconjugate:
            self.isconjugate.pop(self.isconjugate.index(todelete))
    if hasconj!=-1: 
        self.zplane.removeItem(conjobj) #Previously we removed from zeros and poles list
         #Now we remove from the plotwidget
    self.zplane.removeItem(todelete) #Twice if conjugate, once if no
    plot_mag_phase(self)
    updateplot(self) #Updating plot as an extra measure
    
def updateplot(self):
    self.zplane.setYRange(-1.5,1.5)
    self.zplane.setXRange(-1.5,1.5)
    
def dragupdate(self,event):
    x,y=coordinates(self,event)


    if self.selected!=-1:
        selectedpoint=self.zplane.getPlotItem().dataItems[self.selected]
        selectedpoint.data[0][0]=x
        selectedpoint.data[0][1]=y
        hasconj=checkconj(self,selectedpoint)
        #Setting the selected point's data with the x and y coordinates of the mouse
        if hasconj!=-1:
            selectedpoint=self.isconjugate[hasconj]
            selectedpoint.data[0][0]=x
            selectedpoint.data[0][1]=-y
            #Checking if it has a conjugate
            #Moves it accordingly
        updateplot(self)
        plot_mag_phase(self)
        self.xlabel.display(x)
        self.ylabel.display(y) #Update LCD Displays of coordinates

def updatepoints(self):
    if self.selected!=-1:
        
        selectedpoint=self.zplane.getPlotItem().dataItems[self.selected]
        delindex=checkconj(self,selectedpoint)
        x=selectedpoint.data[0][0]
        y=selectedpoint.data[0][1]
        if self.conjugate.isChecked() and delindex==-1:
            if selectedpoint in self.zeros:
                conjugate= pg.ScatterPlotItem(pos=[[x,-y]], symbol='o', pen='r', size=10)
                self.zeros.append(conjugate)
            if selectedpoint in self.poles:
                conjugate= pg.ScatterPlotItem(pos=[[x,-y]], symbol='x', pen='b', size=10)
                self.poles.append(conjugate)
            self.isconjugate.append(conjugate)
            self.hasconjugates.append(selectedpoint)
            self.zplane.addItem(conjugate)
        else:
            if delindex!=-1 and not self.conjugate.isChecked():
                smallindex=self.hasconjugates.index(selectedpoint)
                conjugateobj=self.isconjugate.pop(smallindex)
                self.hasconjugates.pop(smallindex)
                if conjugateobj in self.poles:
                    self.poles.remove(conjugateobj)
                if conjugateobj in self.zeros:
                    self.zeros.remove(conjugateobj)
                self.zplane.removeItem(conjugateobj)
    
    updateplot(self)
    plot_mag_phase(self)

def normalizedata(self,data,maximum=0):
    if not maximum:
        maximum=max(data)
    data=(data/maximum)*100
    return data
def browse(self):

    options = QFileDialog.Options()
    file_name1, _ = QFileDialog.getOpenFileName(self, "Open File", "", "DAT Files (*.dat);;Text Files (*.txt);;CSV Files (*.csv)", options=options)
    
    if file_name1:
        Signal_data = []
        Time = []
        
 
 
        
        self.file_extension = file_name1.split(".")[-1].lower()
        if self.file_extension=="csv":
            df = pd.read_csv(file_name1)
            self.Time = df.iloc[:, 0].values
         
            Column_length = len(df.columns) - 1
            for i in range(Column_length):
                Signal_data.append(df.iloc[:, i + 1].values)
         
            self.saved_signal = np.sum(Signal_data, axis=0)
            
        elif self.file_extension == "dat":
            
            data=[]
            Time=[]
            self.ecgfsample=1
            self.record = wfdb.rdrecord(file_name1[:-4], channels=[0])
            data = self.record.p_signal
            self.saved_signal = np.concatenate(data)
            
            for i in range(len(data)):
                Time.append(i/self.record.fs)
     
            self.Time=Time
        if len(self.p1.getData()):
            self.p1.clear()
        if len(self.p2.getData()):
            self.p1.clear()
        self.saved_signal=normalizedata(self,self.saved_signal)
        self.realsignal.setYRange(min(self.saved_signal),max(self.saved_signal))
        self.y=[]
     
        self.currentfiltered=[]
        self.currentdata=[]
        self.currenttime=[]
        self.t=-1
        self.filtered_signal=applyFilter(self,self.saved_signal)
        self.filtered_signal=normalizedata(self,self.filtered_signal)
        startTimer(self)
        update_plot(self,self.p1,self.p2,self.saved_signal)
        
def update_plot(self,plotref,filtref,y):
    self.t+=1
    if self.t>=len(self.saved_signal):
        stopTimer(self)
    # Append new data (replace with your data acquisition method)
    new_value = y[self.t] # Replace with your actual data source
    self.currentdata = np.append(self.currentdata, new_value)
    self.currenttime=np.append(self.currenttime,self.Time[self.t])
    self.realsignal.setXRange(self.Time[self.t]-0.1,self.Time[self.t])
    self.realsignal.setYRange(self.currentdata[self.t]-10,self.currentdata[self.t]+10)
    self.currentfiltered=np.append(self.currentfiltered,self.filtered_signal[self.t])
    plotref.setData(self.currenttime,self.currentdata) 
    filtref.setData(self.currenttime,self.currentfiltered)
    
    
def updateTimer(self):
    self.timer2.setInterval(self.speedslider.value())
def startTimer(self):
        self.timer2 = pg.QtCore.QTimer()
        self.timer2.timeout.connect(lambda: update_plot(self,self.p1,self.p2,self.saved_signal))
        self.timer2.start(self.speedslider.value())
        
def stopTimer(self):
    self.timer2.stop()
    
def pause(self):
    if self.pause.text()=='Play':
        self.timer2.start(self.speedslider.value())
        self.pause.setText('Pause')
        return
    if self.pause.text()=='Pause':
        self.timer2.stop()
        self.pause.setText('Play')

def applyFilter(self,saved_signal,time=0):

    
    #REAL
    zi = signal.lfilter_zi(self.num, self.den)
    z,_=signal.lfilter(self.num,self.den,saved_signal,zi=zi*saved_signal[0])

    return np.real(z)
    

def updateMousePlot(self,arr):

    if self.p1.getData():
        self.p1.clear()
    if self.p1.getData():
        self.p2.clear()
    X=np.linspace(0,len(arr),len(arr))
    # Plot the mouse vertical movement as a signal
    arr=normalizedata(self,array(arr),max(arr))
    self.p1.setData(X,arr, pen='b', name='Mouse Vertical Movement')
    self.realsignal.setLabel('bottom', 'Time')
    self.realsignal.setLabel('left', 'Vertical Position')
    data=applyFilter(self,arr,X)
    data=normalizedata(self,array(data))
    #self.currentdata=[]
    #self.currentfiltered=[]
    #self.filteredsignal=[]
    self.p2.setData(X,data)
    self.realsignal.setXRange(X[len(arr)-1]-500,X[len(arr)-1])
    self.filteredsignal.setXRange(X[len(arr)-1]-500,X[len(arr)-1])
    self.realsignal.setYRange(0,110)
    self.filteredsignal.setYRange(0,110)
    #z,_= signal.lfilter(self.num,self.den,[time,saved_signal])
    #self.filteredsignal.plot(time,z)
    
    #NOISY SIN WAVE
    # zi = signal.lfilter_zi(self.num, self.den)
    # self.realsignal.clear()
    # rng = np.random.default_rng()
    # t = np.linspace(-1, 1, 201)
    # x = (np.sin(2*np.pi*0.75*t*(1-t) + 2.1) +
    #       0.1*np.sin(2*np.pi*1.25*t + 1) +
    #       0.18*np.cos(2*np.pi*3.85*t))
    # xn = x + rng.standard_normal(len(t)) * 0.08
    # self.realsignal.plot(xn)
    # z, _ = signal.lfilter(self.num, self.den, xn, zi=zi*xn[0])
    # self.filteredsignal.plot(t,np.real(z))
def plot_mag_phase(self):
    zeroslist=[]
    poleslist=[]
    self.magnitude.clear()
    self.phase.clear()
    
    for i in range(len(self.zeros)):
        zero=self.zeros[i].data[0][0]+self.zeros[i].data[0][1]*1j
        zeroslist.append(zero)
    for i in range(len(self.poles)):
        pole=self.poles[i].data[0][0]+self.poles[i].data[0][1]*1j
        poleslist.append(pole)
    
    self.num, self.den = zpk2tf(zeroslist, poleslist, 1 )
    self.w, self.h = freqz(self.num, self.den,worN=100)
    self.magnitude.plot(self.w, abs(self.h))
    self.phasevalue=np.angle(self.h)
    self.phase.plot(self.phasevalue)
    
def draw_unit_circle(self,graph):
    unit_circle = pg.QtWidgets.QGraphicsEllipseItem(-1, -1, 2, 2)
    unit_circle.setPen(pg.mkPen('w'))
    vLine = pg.InfiniteLine(angle=90, movable=False)
    hLine = pg.InfiniteLine(angle=0, movable=False)

    graph.addItem(unit_circle)
    graph.addItem(vLine, ignoreBounds=True)
    graph.addItem(hLine, ignoreBounds=True)
   
   
    

def addzero(self,x=0,y=0):
    zero=0
    zero1 = pg.ScatterPlotItem(pos=[[x,y]], symbol='o', pen='r', size=10)
    self.zplane.addItem(zero1)
    self.zeros.append(zero1)
    if self.conjugate.isChecked():
        zero = pg.ScatterPlotItem(pos=[[x,-y]], symbol='o', pen='r', size=10)
        self.zplane.addItem(zero)
        self.zeros.append(zero)
        self.hasconjugates.append(zero1)
        self.isconjugate.append(zero)
    plot_mag_phase(self)

    if zero:
        return zero
    return zero1
def addpole(self,x=0,y=0):

    pole1 = pg.ScatterPlotItem(pos=[[x,y]], symbol='x', pen='b', size=10)
    self.zplane.addItem(pole1)
    self.poles.append(pole1)
    if self.conjugate.isChecked():
        pole = pg.ScatterPlotItem(pos=[[x,-y]], symbol='x', pen='b', size=10)
        self.zplane.addItem(pole)
        self.poles.append(pole)
        self.hasconjugates.append(pole1)
        self.isconjugate.append(pole)
    plot_mag_phase(self)
    return pole1
def clear_zeros(self):
    for zero in self.zeros:
        self.zplane.removeItem(zero)
    self.zeros = []
    plot_mag_phase(self)


def clear_poles(self):
    for pole in self.poles:
        self.zplane.removeItem(pole)
    self.poles = []
    plot_mag_phase(self)

def clear_all(self):
    clear_zeros(self)
    clear_poles(self)
    
def input_combobox(self):
    for i in range(len(filter_list)):
        self.allpasscbox.addItem(filter_list[i])   
    self.allpasscbox.update() 
    
    
def add_filter(self): 
    input_filter=self.allpassinput.text()
    filter_list.append(input_filter)
    self.allpasscbox.addItem(filter_list[len(filter_list)-1]) 
    self.allpasscbox.update()
def remove_filter(self): 
    del_index=self.allpasscbox.currentIndex()
    filter_to_delete=filter_list[del_index]
    filter_list.pop(del_index-1)
    if len(adding_conv_list):
        adding_conv_list.remove(filter_to_delete)
    self.allpasscbox.removeItem(del_index)
    self.allpassphase.clear()
    self.correctedphase.clear()
    for i in range(len(allpasslist)):
            self.allpasszplane.removeItem(allpasslist[i])
    self.allpasscbox.update()

def clear_input(self):
    self.allpassinput.clear()
    
def addfilterstoconv(self):
    add_index=self.allpasscbox.currentIndex()
    adding_conv_list.append(filter_list[add_index])
    print(adding_conv_list)

    
def apply_allpass(self):
    if len(allpasslist) != 0:
        self.allpassphase.clear()
        for i in range(len(allpasslist)):
            self.allpasszplane.removeItem(allpasslist[i])

    apply_index = self.allpasscbox.currentIndex()
    self.all_pass_values = complex(filter_list[apply_index])

    z, p, k = tf2zpk([-self.all_pass_values, 1.0], [1.0, -self.all_pass_values])
    xz = np.real(z)
    yz = np.imag(z)
    xp = np.real(p)
    yp = np.imag(p)

    # Flatten the lists
    xz_flat = xz.flatten()
    yz_flat = yz.flatten()
    xp_flat = xp.flatten()
    yp_flat = yp.flatten()

    zero1 = pg.ScatterPlotItem(pos=np.column_stack((xz_flat, yz_flat)), symbol='o', pen='r', size=10)
    pole1 = pg.ScatterPlotItem(pos=np.column_stack((xp_flat, yp_flat)), symbol='x', pen='blue', size=10)

    allpasslist.append(zero1)
    allpasslist.append(pole1)

    self.allpasszplane.addItem(zero1)
    self.allpasszplane.addItem(pole1)

    w, h = freqz([-self.all_pass_values, 1.0], [1.0, -self.all_pass_values])
    self.allphasevalue = np.angle(h)
    self.allpassphase.plot(self.allphasevalue)


def applied_allpass_filter(self):
    if len(allpasslist) != 0:
        self.correctedphase.clear()
     # Clear the list to store combined filters for convolution
    combined_filters_conv = []

    for i in range(len(adding_conv_list)):
        combined_filters_conv.append(complex(adding_conv_list[i]))

    # Convolve each pair of filters
    for i in range(len(combined_filters_conv) - 1):
        if self.correctedphase:
            self.correctedphase.clear()
        if self.allpassphase:
            self.allpassphase.clear()
        b_combined = convolve([-combined_filters_conv[i], 1.0], [-combined_filters_conv[i + 1], 1.0])
        a_combined = convolve([1.0, -combined_filters_conv[i]], [1.0, -combined_filters_conv[i + 1]])
        z, p, k = tf2zpk([-combined_filters_conv[i], 1.0], [1.0, -combined_filters_conv[i]])
        xz = np.real(z)
        yz = np.imag(z)
        xp = np.real(p)
        yp = np.imag(p)

        # Flatten the lists
        xz_flat = xz.flatten()
        yz_flat = yz.flatten()
        xp_flat = xp.flatten()
        yp_flat = yp.flatten()

        zero1 = pg.ScatterPlotItem(pos=np.column_stack((xz_flat, yz_flat)), symbol='o', pen='r', size=10)
        pole1 = pg.ScatterPlotItem(pos=np.column_stack((xp_flat, yp_flat)), symbol='x', pen='blue', size=10)
        
        z2, p2, k2 = tf2zpk([-combined_filters_conv[i+1], 1.0], [1.0, -combined_filters_conv[i+1]])
        
        w3,h3=freqz(b_combined,a_combined,worN=10000)
        self.phasevalue=np.angle(h3)    
        self.allpassphase.plot(self.phasevalue)
        
        xz1 = np.real(z2)
        yz1 = np.imag(z2)
        xp1 = np.real(p2)
        yp1 = np.imag(p2)

        # Flatten the lists
        xz_flat1 = xz1.flatten()
        yz_flat1 = yz1.flatten()
        xp_flat1 = xp1.flatten()
        yp_flat1 = yp1.flatten()

        zero2 = pg.ScatterPlotItem(pos=np.column_stack((xz_flat1, yz_flat1)), symbol='o', pen='r', size=10)
        pole2 = pg.ScatterPlotItem(pos=np.column_stack((xp_flat1, yp_flat1)), symbol='x', pen='blue', size=10)

        allpasslist.append(zero1)
        self.zeros.append(zero1)
        allpasslist.append(pole1)
        self.poles.append(pole1)

        self.zplane.addItem(zero1)
        self.zplane.addItem(pole1)
        
        allpasslist.append(zero2)
        self.zeros.append(zero2)
        allpasslist.append(pole2)
        self.poles.append(pole2)

        self.zplane.addItem(zero2)
        self.zplane.addItem(pole2)
        
        
    if len(combined_filters_conv):
        b=convolve(self.num,-b_combined)
        a=convolve(self.den, -a_combined )
        self.w,self.h=freqz(b,a,worN=10000)
        self.phasevalue=np.angle(self.h)    
        self.correctedphase.plot(self.phasevalue)
        self.phase.plot(self.phasevalue)
    else:
        b=convolve(self.num,[-self.all_pass_values, 1.0])
        a=convolve(self.den,[1.0, -self.all_pass_values])
        self.w,self.h=freqz(b,a,worN=10000)
        self.phasevalue=np.angle(self.h)    
        self.correctedphase.plot(self.phasevalue)
        self.phase.plot(self.phasevalue)

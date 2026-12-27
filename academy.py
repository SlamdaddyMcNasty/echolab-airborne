"""EchoLab Academy desktop shell."""
import sys, os, json, csv, sqlite3, subprocess, traceback
from pathlib import Path

if __name__ == '__main__' and '--sandbox' in sys.argv:
    import desktop
    root=desktop.tk.Tk()
    sandbox=desktop.App(root)
    if '--link' in sys.argv:
        link=Path(sys.argv[sys.argv.index('--link')+1])
        sandbox.s=desktop.Scenario.load(link.read_text(encoding='utf8'))
        desktop.validate(sandbox.s)
        sandbox.restart()
        sandbox.configure(sandbox.tab)
        sandbox.pause()
        def send_scene():
            temp=link.with_suffix('.part')
            temp.write_text(sandbox.s.dump(),encoding='utf8')
            temp.replace(link.with_suffix('.returned'))
        desktop.btn(sandbox.runbtn.master,'Send to lab',send_scene,True).pack(side='right',padx=2)
    if '--check' in sys.argv:
        root.withdraw()
        root.update()
        sandbox.step()
        Path(sys.argv[sys.argv.index('--check')+1],'sandbox.txt').write_text(str(sandbox.sim.tick))
        root.destroy()
        sys.exit()
    root.mainloop()
    sys.exit()

from PySide6.QtCore import Qt,QTimer,QRectF,QPointF,QStandardPaths
from PySide6.QtGui import QColor,QPainter,QPen,QPolygonF,QFont,QPixmap
from PySide6.QtWidgets import (QApplication,QWidget,QMainWindow,QHBoxLayout,QVBoxLayout,QLabel,
    QPushButton,QScrollArea,QListWidget,QComboBox,QDoubleSpinBox,QSlider,QLineEdit,QTextEdit,
    QDialog,QMessageBox,QFileDialog,QSplitter,QTextBrowser,QTableWidget,QTableWidgetItem,
    QInputDialog,QProgressBar,QDialogButtonBox,QFrame,QStackedWidget)
import pyqtgraph as pg
import numpy as np
from course import LESSONS,GLOSSARY
from labs import P,FIELDS,experiment,defaults
from html import escape
from studio import Studio
from flight_view import Preface
from flight_lessons import script
from lesson_focus import recommendation
from briefs import AFTER

C=['#48ded0','#ffb669','#9ea4ff','#f5789e','#95de80','#f4df80','#72b7ff','#d4a1f8']
CSS="""
QWidget {background:#0b1522;color:#ddeaf5;font:10pt 'Segoe UI'}
QFrame#card, QWidget#card {background:#112234;border:1px solid #25384d;border-radius:9px}
QLabel {background:transparent}
QLabel#brand {color:#5ee2d4;font:bold 17pt 'Segoe UI'}
QLabel#title {font:bold 16pt 'Segoe UI'}
QLabel#eyebrow {color:#72d4cd;font:bold 9pt 'Segoe UI'}
QLabel#sub {color:#99afc5}
QLabel#metric {background:#113237;color:#80f3dc;border-radius:6px;padding:9px;font:10pt 'Consolas'}
QPushButton {background:#1c3045;border:1px solid #294159;border-radius:6px;padding:6px 10px}
QPushButton:hover {background:#274961}
QPushButton:checked,QPushButton#go {background:#19505a;color:#8bf8e8;border-color:#2c777f}
QPushButton:disabled {color:#657489}
QComboBox,QDoubleSpinBox,QLineEdit,QTextEdit {background:#122336;border:1px solid #30475e;border-radius:5px;padding:5px;selection-background-color:#176466}
QDoubleSpinBox {color:#69e3d8;font:10pt Consolas}
QListWidget,QTextBrowser,QScrollArea {border:0;background:#0b1522}
QListWidget::item {padding:8px 5px;border-radius:5px}
QListWidget::item:selected {background:#16454e;color:#84f0df}
QListWidget::item:hover {background:#20364e}
QScrollBar:vertical {background:#101d2b;width:10px}
QScrollBar::handle:vertical {background:#3a5469;min-height:24px;border-radius:4px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
QSlider::groove:horizontal {background:#22384e;height:5px;border-radius:2px}
QSlider::sub-page:horizontal {background:#248d93}
QSlider::handle:horizontal {background:#64dacd;width:13px;margin:-4px 0;border-radius:6px}
QProgressBar {background:#172c41;border:0;border-radius:3px;max-height:6px}
QProgressBar::chunk {background:#51d7c5;border-radius:3px}
QSplitter::handle {background:#22364a}
QHeaderView::section {background:#20374a;color:#cef2ee;padding:5px}
"""
def label(text='',kind='',wrap=False):
    w=QLabel(text)
    w.setObjectName(kind)
    w.setWordWrap(wrap)
    w.setTextFormat(Qt.PlainText)
    return w

def button(title,fn,go=False):
    b=QPushButton(title)
    b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda checked=False:fn())
    if go: b.setObjectName('go')
    return b

def box(horizontal=False,card=False,margin=0):
    frame=QWidget()
    if card: frame.setObjectName('card')
    layout=(QHBoxLayout if horizontal else QVBoxLayout)(frame)
    layout.setContentsMargins(*([margin]*4))
    layout.setSpacing(8)
    return frame,layout

def row(layout,*widgets):
    r=QHBoxLayout()
    for w in widgets:
        if w is None:r.addStretch()
        else:r.addWidget(w)
    layout.addLayout(r)
    return r

def combo(items,current,fn):
    c=QComboBox()
    c.addItems(items)
    c.setCurrentText(current)
    c.currentTextChanged.connect(fn)
    return c

def clear(layout):
    while layout.count():
        item=layout.takeAt(0)
        if item.widget():
            item.widget().hide()
            item.widget().deleteLater()
        elif item.layout():clear(item.layout())


class Surface(QWidget):
    """Rotatable orthographic plot with CPU projection for offline/laptop use."""
    def __init__(self):
        super().__init__()
        self.angle=-.55
        self.pitch=.55
        self.data=None
        self.setMinimumHeight(105)
        self.setCursor(Qt.OpenHandCursor)

    def mousePressEvent(self,e):
        self.origin=e.position()

    def mouseMoveEvent(self,e):
        if e.buttons() and hasattr(self,'origin'):
            shift=e.position()-self.origin
            self.angle+=shift.x()/100
            self.pitch=np.clip(self.pitch+shift.y()/100,.1,1.5)
            self.origin=e.position()
            self.update()

    def paintEvent(self,event):
        if self.data is None:return
        mode,title,xlabel,ylabel,data=self.data
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w,h=self.width(),self.height()
        a,b=self.angle,self.pitch
        if mode in ('flight','train'):
            a+=.38
            b*=.70
        ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
        size=min(w*.305,h/(3*sb+1.45))
        if mode in ('flight','train'): size=min(w*.46,h/(2.3*sb*(abs(ca)*.36+abs(sa))+.44))
        shift=0
        if mode=='train' and data[3]=='Follow pulse':
            rr,tt,interval,_=data
            age=tt%interval
            shift=-.85+1.7*max(0,min(age,rr/.15-age)*.3/rr)
            size*=1.45
        def point(x,y,z=0):
            return QPointF(w/2+size*((x-shift)*ca-y*sa),h*(.51 if mode in ('flight','train') else .62)-size*((y*ca+(x-shift)*sa)*sb+z*cb))
        def stroke(points,color,width=1):
            p.setPen(QPen(QColor(color),width))
            p.drawPolyline(QPolygonF(points))
        depth=.36 if mode in ('flight','train') else 1
        for i in np.linspace(-1,1,15):
            stroke([point(-1,i*depth),point(1,i*depth)],'#203b50')
            stroke([point(i,-depth),point(i,depth)],'#203b50')
        if mode=='cube':
            z,antenna,pulse,cell=data
            def voxel(a,p1,k):return point(k/31.5-1,p1/7.5-1,a/7)
            for layer in range(8):
                stroke([voxel(layer,j,k) for j,k in [(0,0),(0,63),(15,63),(15,0),(0,0)]],'#33576b')
            for j in (0,15):
                for k in (0,63):stroke([voxel(0,j,k),voxel(7,j,k)],'#45718a')
            for k in (23,44):
                for j in range(16):
                    stroke([voxel(0,j,k),voxel(7,j,k)],'#1c767c' if k==23 else '#545386')
            stroke([voxel(antenna,pulse,0),voxel(antenna,pulse,63)],C[0],2)
            stroke([voxel(antenna,0,cell),voxel(antenna,15,cell)],C[1],2)
            stroke([voxel(0,pulse,cell),voxel(7,pulse,cell)],C[2],2)
            p.setBrush(QColor('white'))
            p.drawEllipse(voxel(antenna,pulse,cell),5,5)
            for j,t in enumerate([f'Delay {cell}',f'Pulse {pulse}',f'RX {antenna}']):
                p.setPen(QColor(C[j]))
                p.drawText(8,18+j*18,t)
        elif mode=='train':
            r,t,pri,camera=data
            stroke([point(-.85,0),point(.85,0)],'#507d92',2)
            for side,name in [(-.85,'TX / RX'),(.85,'Target')]:
                p.setPen(QColor('#f2f7ff'))
                p.drawEllipse(point(side,0),6,6)
                p.drawText(point(side,0)+QPointF(-20,30),name)
            for i in range(int(t/pri)+1):
                age=t-i*pri
                if age>r/.15:continue
                back=age>r/.3
                sign=-1 if back else 1
                radius=1.7*(age*.3/r-int(back))
                color=C[int(back)]
                for phi in np.linspace(0,2*np.pi,10):
                    stroke([point(sign*(-.85+radius*np.cos(u)),radius*np.sin(u)*np.cos(phi),radius*np.sin(u)*np.sin(phi)) for u in np.linspace(0,.16,12)],color)
                p.setPen(QColor(color))
                p.drawText(point(sign*(radius-.85),0)+QPointF(-8,-12),f'#{i+1}')
            p.setPen(QColor(C[0]))
            p.drawText(10,17,'Teal outgoing    /    Amber echo')
        elif mode=='flight':
            r,pos,t,delay=data
            start=point(-.85,0)
            end=point(.85,0)
            stroke([start,end],C[0],2)
            for loc,text,color in [(start,'Radar',C[0]),(end,f'{r:g} km',C[1])]:
                p.setPen(QColor(color))
                p.drawEllipse(loc,7,7)
                p.drawText(loc+QPointF(-18,24),text)
            x=-.85+1.7*pos/r
            if not delay:
                p.setPen(QColor(C[2]))
                p.drawEllipse(point(x,0),10,10)
                p.drawText(point(x,0)+QPointF(-35,-17),f'Indicated {pos:.2f} km')
            elif t<=delay:
                for radius in [.05,.11,.18]:
                    stroke([point(x,radius*np.cos(i),radius*np.sin(i)) for i in np.linspace(0,2*np.pi,51)],C[int(t>delay/2)])
                p.setBrush(QColor('#ffffff'))
                p.drawEllipse(point(x,0),4,4)
            p.setPen(QColor(C[1]))
            p.drawText(9,20,'True and indicated position' if not delay else 'Received' if t>=delay else 'Outbound' if t<delay/2 else 'Returning')
        else:
            x,y,z=data
            cols=np.unique(np.r_[np.linspace(0,len(x)-1,93).astype(int),len(x)//2])
            rows=np.unique(np.r_[np.linspace(0,len(y)-1,65).astype(int),len(y)//2])
            for i in rows[::1 if ca<0 else -1]:
                pts=[point(2*j/(len(x)-1)-1,2*i/(len(y)-1)-1,z[i,j]) for j in cols]
                stroke(pts,QColor.fromHsvF(.54-.42*float(np.clip(z[i].max(),0,1)),.65,.9))
            for j in cols[::3]:
                stroke([point(2*j/(len(x)-1)-1,2*i/(len(y)-1)-1,z[i,j]) for i in rows],'#456489')
            p.setPen(QColor(C[0]))
            p.drawText(8,20,f'{xlabel}  {x[0]:.2g} … {x[-1]:.2g}')
            p.drawText(8,h-8,f'{ylabel}  {y[0]:.2g} … {y[-1]:.2g}')
        p.end()


class Plot(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.graph=pg.PlotWidget(background='#101f30')
        self.graph.setMinimumSize(80,85)
        self.graph.setMenuEnabled(False)
        self.graph.hideButtons()
        self.graph.showGrid(x=True,y=True,alpha=.18)
        self.graph.addLegend(offset=(8,5),labelTextColor='#d8e8ef',labelTextSize='9pt',colCount=4)
        self.surface=Surface()
        self.addWidget(self.graph)
        self.addWidget(self.surface)
        self.setMinimumHeight(95)
        self.pin=None
        self.graph.scene().sigMouseMoved.connect(self.locate)
        self.graph.scene().sigMouseClicked.connect(self.pin_cursor)
        self.graph.setToolTip('Move for coordinates. Click to pin a reference, then move for differences. Double-click to fit.')

    def locate(self,pos):
        if self.currentIndex() or not hasattr(self,'chart_title'):return
        if not self.graph.getViewBox().sceneBoundingRect().contains(pos):
            self.graph.setTitle(self.chart_title,color='#d0e6f7',size='10pt')
            return
        pt=self.graph.getViewBox().mapSceneToView(pos)
        msg=f'x {pt.x():.5g}   y {pt.y():.5g}'
        if self.pin is not None:
            msg+=f'   Δx {pt.x()-self.pin.x():.4g}   Δy {pt.y()-self.pin.y():.4g}'
        self.graph.setTitle(msg,color='#84e8de',size='10pt')

    def pin_cursor(self,event):
        if event.button()!=Qt.LeftButton:return
        if event.double():
            self.graph.autoRange()
            return
        if self.pin is not None:
            self.graph.removeItem(self.anchor_item)
            self.pin=None
        elif self.graph.getViewBox().sceneBoundingRect().contains(event.scenePos()):
            self.pin=self.graph.getViewBox().mapSceneToView(event.scenePos())
            self.anchor_item=pg.ScatterPlotItem([self.pin.x()],[self.pin.y()],symbol='+',size=15,brush='#ffb669')
            self.graph.addItem(self.anchor_item,ignoreBounds=True)

    def display(self,desc):
        kind,title,xlabel,ylabel,data=desc
        if kind in ('surface','flight','cube','train'):
            self.surface.data=desc
            self.setCurrentIndex(1)
            self.surface.update()
            return
        self.setCurrentIndex(0)
        g=self.graph
        self.pin=None
        self.chart_title=title
        g.clear()
        g.setTitle(title,color='#d0e6f7',size='10pt')
        g.setLabel('bottom',xlabel)
        g.setLabel('left',ylabel)
        if kind=='line':
            for i,(name,x,y) in enumerate(data):
                g.plot(x,y,name=name,pen=pg.mkPen(C[i%8],width=1.7),symbol='o' if len(x)<12 else None,symbolSize=5,symbolBrush=C[i%8])
            if title.startswith('Pulse association'):
                x,y=data[0][1:]
                starts=np.r_[0,np.where(np.diff(y)>0)[0]+1]
                for i,index in enumerate(starts[:10]):
                    tag=pg.TextItem(f'TX {i+1}',color=C[0],anchor=(0,.5))
                    tag.setPos(x[index],1.65)
                    g.addItem(tag)
        else:
            x,y,z=data
            img=pg.ImageItem(z,axisOrder='row-major')
            dx=x[1]-x[0];dy=y[1]-y[0]
            img.setRect(QRectF(x[0]-dx/2,y[0]-dy/2,len(x)*dx,len(y)*dy))
            img.setLookupTable(pg.ColorMap([0,.35,.72,1],['#0d1827','#175d88','#41d8c4','#ffc968']).getLookupTable())
            img.setLevels([0,1] if z.max()<=1 and z.min()>=0 else [-140,-75])
            g.addItem(img)
        g.enableAutoRange()
        g.autoRange()


class Academy(Studio,QMainWindow):
    def __init__(self,folder):
        super().__init__()
        self.setWindowTitle('EchoLab Airborne   /   6.0')
        self.resize(1420,910)
        self.folder=Path(folder)
        self.folder.mkdir(parents=True,exist_ok=True)
        new=self.folder/'airborne-v6.sqlite'
        self.db=sqlite3.connect(new)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS progress(title TEXT PRIMARY KEY, step INTEGER, passed INTEGER);
        CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, stamp TEXT DEFAULT CURRENT_TIMESTAMP,
            title TEXT, params TEXT, result TEXT, notes TEXT, capture BLOB);
        CREATE TABLE IF NOT EXISTS custom(title TEXT PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS prefs(key TEXT PRIMARY KEY, value TEXT);
        """)
        self.course=LESSONS+[json.loads(x[0]) for x in self.db.execute('SELECT data FROM custom ORDER BY rowid')]
        self.busy=False
        self.clock=QTimer(self)
        self.clock.timeout.connect(self.animate)
        self.redraw=QTimer(self)
        self.redraw.setSingleShot(True)
        self.redraw.timeout.connect(self.render)
        self.mode='Learn'
        self.drafts={}
        self.current=None
        root,l=box(margin=13)
        self.setCentralWidget(root)
        self.learn=button('Learn',lambda:self.workspace('Learn'))
        self.lab=button('Laboratory',lambda:self.workspace('Laboratory'))
        for b in (self.learn,self.lab):b.setCheckable(True)
        self.learn.setChecked(True)
        row(l,label('◉  EchoLab', 'brand'),label('AIRBORNE   /   6.0','eyebrow'),None,
            self.learn,self.lab,button('3D Sandbox ↗',self.sandbox),button('Reference',self.reference),
            button('Notebook',self.notebook),button('Help',self.help))
        self.split=QSplitter(Qt.Horizontal)
        l.addWidget(self.split,1)
        self.nav,n=box(margin=4)
        self.nav.setMinimumWidth(175)
        self.split.addWidget(self.nav)
        self.score=label('','eyebrow')
        self.progress=QProgressBar()
        self.progress.setTextVisible(False)
        self.search=QLineEdit()
        self.search.setPlaceholderText('Find a lesson…')
        self.search.textChanged.connect(self.filter)
        self.section=combo(['All lessons','Scenarios','Foundations','Processing','Advanced','Bookmarks'],'All lessons',lambda _:self.change_section())
        self.list=QListWidget()
        self.list.setWordWrap(True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setMinimumWidth(160)
        self.list.currentRowChanged.connect(self.open_lesson)
        for item in (self.score,self.progress,self.section,self.search,self.list,button('Replay 3D briefing',self.show_intro,True),button('Create exercise',self.author)):
            n.addWidget(item)
        center,mid=box(margin=6)
        self.pages=QStackedWidget()
        self.pages.addWidget(center)
        self.intro=Preface(self)
        self.pages.addWidget(self.intro)
        self.split.addWidget(self.pages)
        center.setMinimumWidth(360)
        self.title=label('','title',True)
        self.goal=label('','sub',True)
        self.measurement=label('','metric',True)
        self.init_studio(mid,button,row,label)
        for item in (self.title,self.goal,self.measurement):mid.addWidget(item)
        self.center_split=QSplitter(Qt.Vertical)
        mid.addWidget(self.center_split,1)
        self.charts=QSplitter(Qt.Vertical)
        self.graphs=[Plot(),Plot()]
        for plot in self.graphs:self.charts.addWidget(plot)
        self.center_split.addWidget(self.charts)
        self.guide,g=box(margin=1)
        self.center_split.addWidget(self.guide)
        self.level=combo(['Beginner','Intermediate','Advanced'],'Beginner',lambda _:self.guide_text())
        self.stage=label('','eyebrow')
        self.next=button('Continue →',self.advance,True)
        row(g,self.stage,None,self.level,button('← Back',self.back),self.next)
        self.read=QTextBrowser()
        self.read.setMinimumHeight(70)
        g.addWidget(self.read)
        self.answer=QWidget()
        self.answers=QVBoxLayout(self.answer)
        self.answers.setContentsMargins(0,0,0,0)
        g.addWidget(self.answer)
        self.center_split.setSizes([440,250])
        self.right,rt=box(margin=5)
        self.right.setMinimumWidth(218)
        self.split.addWidget(self.right)
        self.split.setSizes([235,855,290])
        self.play=button('Run',self.toggle)
        row(rt,label('EXPERIMENT','eyebrow'),None,self.play,button('Reset',self.reset))
        self.demo=button('Try the change',self.intervention,True)
        rt.addWidget(self.demo)
        self.action_info=label('','sub',True)
        rt.addWidget(self.action_info)
        self.scroller=QScrollArea()
        self.scroller.setWidgetResizable(True)
        self.controls,self.form=box(margin=3)
        self.scroller.setWidget(self.controls)
        rt.addWidget(self.scroller,1)
        self.notes=QTextEdit()
        self.notes.setPlaceholderText('My prediction, observation or explanation…')
        self.notes.setMaximumHeight(88)
        self.notes.setMinimumHeight(45)
        rt.addWidget(self.notes)
        row(rt,button('Sweep',self.sweep),button('Save run',self.save_run,True))
        self.notice=label('Local notebook  •  autosaved progress','sub',True)
        rt.addWidget(self.notice)
        self.populate()
        stored=self.db.execute("SELECT value FROM prefs WHERE key='last'").fetchone()
        idx=next((i for i,c in enumerate(self.course) if stored and c['title']==stored[0]),0)
        self.list.setCurrentRow(idx)

    def populate(self):
        self.list.blockSignals(True)
        self.list.clear()
        for c in self.course:self.list.addItem(c['title'])
        self.list.blockSignals(False)
        self.refresh_progress()

    def refresh_progress(self):
        passed={x[0] for x in self.db.execute('SELECT title FROM progress WHERE passed=1')}
        self.score.setText(f'COURSE    {len(passed)} / {len(self.course)} complete')
        self.progress.setRange(0,len(self.course))
        self.progress.setValue(len(passed))
        for i,c in enumerate(self.course):
            item=self.list.item(i)
            item.setText(('✓  ' if c['title'] in passed else f'{i+1:02}   ')+c['title'])
            item.setToolTip(c['goal'])
            item.setForeground(QColor(('#006453' if c['title'] in passed else '#193445') if self.light else C[0] if c['title'] in passed else '#cedded'))

    def filter(self,txt):
        for i,c in enumerate(self.course):
            visible=[True,'story' in c,i<11,11<=i<23,i>=33,c['title'] in self.stars][self.section.currentIndex()]
            self.list.item(i).setHidden(not visible or txt.lower() not in (c['title']+' '+c['goal']+' '+c['version']).lower())

    def change_section(self):
        self.search.clear()
        self.filter('')
        if self.list.currentItem() and self.list.currentItem().isHidden():
            target=next((i for i in range(self.list.count()) if not self.list.item(i).isHidden()),None)
            if target is not None:self.list.setCurrentRow(target)

    def workspace(self,name):
        self.enter_experiment()
        self.mode=name
        self.guide.setVisible(name=='Learn')
        self.learn.setChecked(name=='Learn')
        self.lab.setChecked(name!='Learn')
        self.arrange_controls()

    def show_intro(self):
        self.clock.stop()
        self.play.setText('Run')
        self.pages.setCurrentWidget(self.intro)
        self.right.hide()
        self.intro.start(self.current)

    def enter_experiment(self):
        self.intro.stop()
        self.pages.setCurrentIndex(0)
        self.right.show()

    def open_lesson(self,i):
        if i<0:return
        if self.current is not None:
            self.drafts[self.current['title']]=self.notes.toPlainText()
            self.sessions[self.current['title']]=self.values.copy()
        self.current=c=self.course[i]
        self.notice.setText('Local notebook  •  autosaved progress')
        self.notes.setPlainText(self.drafts.get(c['title'],''))
        self.title.setText(f"{i+1:02}   {c['title']}")
        self.goal.setText(c['goal'])
        state=self.db.execute('SELECT step,passed FROM progress WHERE title=?',(c['title'],)).fetchone()
        self.step,self.passed=state or (0,0)
        self.step=min(self.step,len(c['steps']))
        self.db.execute("REPLACE INTO prefs VALUES ('last',?)",(c['title'],))
        self.db.commit()
        self.history_undo=[]
        self.history_redo=[]
        self.reset(self.sessions.get(c['title']))
        self.guide_text()
        if self.mode=='Learn' and self.intro.auto.isChecked():self.show_intro()
        else:self.enter_experiment()

    def checkpoint(self):
        self.db.execute('REPLACE INTO progress VALUES(?,?,?)',(self.current['title'],self.step,self.passed))
        self.db.commit()
        self.refresh_progress()
        self.guide_text()

    def guide_text(self):
        c=self.current
        if not c:return
        self.arrange_controls()
        depth=self.level.currentIndex()
        last=len(c['steps'])
        self.stage.setText(('CASE    /    ' if 'story' in c else f"v{c['version']}    /    ")+(f'STEP {self.step+1} OF {last}' if self.step<last else 'CHECKPOINT'))
        text='<p>'+escape(c['idea'])+'</p>'
        _,setting,challenge,interpretation=script(c)
        if 'story' not in c and self.step<last:
            coach=[setting,challenge,interpretation][min(self.step,2)]
            text='<p>'+escape(coach)+'</p>'+text
        if 'story' in c and self.step<last:
            story=c['story']
            body=[story['scene'],story['challenge'],'Write your prediction in Notes. Choose Try the change to load the altered conditions. Compare with Reset before continuing.',story['method'],story['observe'],story['limit']][self.step]
            if self.step==4:
                if self.values=={**c['start'],**story['change']}:
                    body=AFTER[c['title']]
                elif self.values!=c['start']:
                    body='Your controls differ from the worked example. Use the live reading above to compare against the baseline. '+story['observe']
            text='<p>'+escape(body)+'</p>'
            if self.step in (3,4):
                text+='<p><b>Read the plot</b> · '+escape(interpretation)+'</p>'
        if depth>=1:text+=f'<p style="color:{"#006861" if self.light else C[0]}">{escape(c["formula"])}</p>'
        if depth==2:text+='<p>'+escape(c['advanced'])+'</p>'
        clear(self.answers)
        self.answer.setVisible(self.step==last and not self.passed)
        self.next.setEnabled(self.step<last or self.passed)
        self.next.setText('Continue →' if self.step<last else 'Next lesson →' if self.list.currentRow()+1<len(self.course) else 'Review course')
        if self.step<last:
            prompt=escape(c['steps'][self.step])
        else:
            prompt=escape(c['question'])
            if self.passed:
                text='<p>✓ '+escape(c['correct'])+'. '+escape(c['why'])+'</p>'+text
            else:
                answers=[c['correct'],c['wrong']]
                if sum(map(ord,c['title']))%2:answers.reverse()
                for ans in answers:
                    b=button(ans,lambda a=ans:self.grade(a))
                    b.setMinimumWidth(0)
                    self.answers.addWidget(b)
        accent='#934a07' if self.light else C[1]
        self.read.setHtml(f'<div style="font-size:11pt;color:{accent}"><b>{prompt}</b></div>'+text)

    def grade(self,ans):
        c=self.current
        if ans==c['correct']:
            self.passed=1
            self.checkpoint()
        else:
            self.read.setPlainText('Try again. '+c['why']+'\n\n'+c['question'])

    def advance(self):
        self.enter_experiment()
        if self.step<len(self.current['steps']):
            self.step+=1
            self.checkpoint()
        elif self.passed:
            for offset in range(1,len(self.course)+1):
                idx=(self.list.currentRow()+offset)%len(self.course)
                if not self.list.item(idx).isHidden():
                    self.list.setCurrentRow(idx)
                    break

    def back(self):
        self.step=max(0,self.step-1)
        self.checkpoint()


    def arrange_controls(self):
        """Move the actual controls, leaving their values and connections intact."""
        keys,note=recommendation(self.current,self.step) if self.mode=='Learn' else ((), '')
        state=(keys,note,self.step,self.light)
        if self.arranged==state:return
        self.arranged=state
        self.focus_keys=keys
        self.action_info.setVisible(bool(self.action_info.text()) and not (keys and 'story' in self.current))
        self.focus_panel.setVisible(bool(keys))
        self.other_heading.setVisible(bool(keys) and len(keys)<len(self.fields))
        self.focus_heading.setText('STEP FOCUS' if len(keys)==1 else 'STEP FOCUS   ·   IN ORDER')
        self.focus_note.setText(note)
        bg,border,accent,ink=('#e4f6f2','#48a99c','#006a60','#193445') if self.light else ('#0e2a34','#2e807c','#76efda','#d3e8f0')
        self.focus_panel.setStyleSheet(f"""
            QFrame#stepFocus {{ background:{bg}; border:1px solid {border}; border-radius:8px; }}
            QWidget#setting, QLabel {{ background:transparent; color:{ink}; }}
            QLabel#eyebrow, QLabel#sub {{ color:{accent}; font-weight:bold; }}
            QSlider {{ background:transparent; }}
            QSlider::sub-page:horizontal {{ background:{accent}; }}
        """)
        for widget in self.fields.values():
            self.form.removeWidget(widget)
            self.focus_layout.removeWidget(widget)
        for i,k in enumerate(keys):
            self.focus_layout.insertWidget(i+1,self.fields[k])
        for k,widget in self.fields.items():
            if k not in keys:self.form.insertWidget(self.form.count()-1,widget)
            prefix=f'{keys.index(k)+1}. ' if k in keys and len(keys)>1 else ''
            self.captions[k].setText(prefix+P[k][0])
            widget.show()
        self.scroller.verticalScrollBar().setValue(0)

    def reset(self,params=None):
        self.clock.stop()
        self.play.setText('Run')
        self.values={**self.current['start'],**(params or {})}
        self.studio_state()
        self.play.setVisible('path' in self.values or 'frame' in self.values)
        self.spins={}
        clear(self.form)
        self.fields={}
        self.captions={}
        self.arranged=None
        self.focus_panel=QFrame()
        self.focus_panel.setObjectName('stepFocus')
        self.focus_layout=QVBoxLayout(self.focus_panel)
        self.focus_layout.setContentsMargins(10,9,10,10)
        self.focus_layout.setSpacing(9)
        self.focus_heading=label('STEP FOCUS','eyebrow')
        self.focus_note=label(wrap=True)
        self.focus_layout.addWidget(self.focus_heading)
        self.focus_layout.addWidget(self.focus_note)
        self.form.addWidget(self.focus_panel)
        self.other_heading=label('OTHER SETTINGS','eyebrow')
        self.form.addWidget(self.other_heading)
        for key,val in self.values.items():
            if key.startswith('_'):continue
            field=P[key]
            widget,group=box()
            widget.setObjectName('setting')
            self.fields[key]=widget
            self.form.addWidget(widget)
            caption=label(field[0],'sub',True)
            self.captions[key]=caption
            if len(field)==3:
                group.addWidget(caption)
                opts=field[1][:8] if self.current['lab']=='mission' and key in ('a','b') else field[1]
                selector=combo(opts,val,lambda v,k=key:self.change(k,v))
                selector.setAccessibleName(field[0])
                group.addWidget(selector)
            else:
                name,lo,hi,_,step=field
                spin=QDoubleSpinBox()
                spin.setDecimals(3 if step<.01 else 2 if step<.1 else 1 if step<1 else 0)
                spin.setRange(lo,hi)
                spin.setSingleStep(step)
                spin.setValue(val)
                spin.setKeyboardTracking(False)
                spin.setMinimumWidth(78)
                self.spins[key]=spin
                hint=HINTS.get(key,name)+f'  •  {lo:g} to {hi:g}'
                spin.setToolTip(hint)
                slide=QSlider(Qt.Horizontal)
                slide.setToolTip(hint)
                slide.setRange(0,round((hi-lo)/step))
                slide.setValue(round((val-lo)/step))
                slide.setFocusPolicy(Qt.StrongFocus)
                slide.valueChanged.connect(lambda x,s=spin,a=lo,h=step:s.setValue(a+x*h))
                spin.valueChanged.connect(lambda x,k=key,t=slide,a=lo,h=step:self.adjust(k,t,x,a,h))
                spin.setAccessibleName(name)
                slide.setAccessibleName(name)
                caption.setToolTip(hint)
                row(group,caption,None,spin)
                group.addWidget(slide)
        self.form.addStretch()
        self.arrange_controls()
        self.scroller.verticalScrollBar().setValue(0)
        self.render()
        if self.current['lab']=='replay' and '_trace' in self.values:
            self.notice.setText('Imported data  •  Save run stores this recording locally.')

    def adjust(self,key,slider,x,a,h):
        slider.blockSignals(True)
        slider.setValue(round((x-a)/h))
        slider.blockSignals(False)
        self.change(key,int(x) if h==1 else x)

    def change(self,key,x):
        if self.values.get(key)!=x:
            self.history_undo=(self.history_undo+[self.values.copy()])[-60:]
            self.history_redo=[]
        self.values[key]=x
        self.redraw.start(20)

    def render(self):
        self.redraw.stop()
        self.result,plots=experiment(self.current['lab'],self.values)
        self.measurement.setText(self.result)
        self.update_studio()
        if 'story' in self.current and self.step==4:self.guide_text()
        for i,plot in enumerate(self.graphs):
            plot.setVisible(i<len(plots))
            if i<len(plots):plot.display(plots[i])

    def toggle(self):
        if self.clock.isActive():
            self.clock.stop()
            self.play.setText('Run')
        else:
            key='path' if 'path' in self.values else 'frame'
            if self.values[key]>=(self.values['R']/0.15 if key=='path' else 59):
                self.spins[key].setValue(0 if key=='path' else 1)
            self.clock.start(45 if key=='path' else 180)
            self.play.setText('Freeze')

    def animate(self):
        if 'path' in self.values:
            delay=self.values['R']/.15
            if self.current['lab']=='propagate':delay=min(700,delay+1000/self.values['prf'])
            self.spins['path'].setValue(min(np.ceil(delay*10)/10,self.values['path']+max(.1,delay/120)))
            if self.values['path']>=delay-1e-9:self.toggle()
        else:
            self.spins['frame'].stepUp()
            if self.values['frame']==59:self.toggle()

    def sandbox(self):
        if getattr(sys,'frozen',False):
            cmd=[sys.executable,'--sandbox']
        else:
            cmd=[sys.executable,str(Path(__file__).resolve()),'--sandbox']
        self.start_link(cmd)
        subprocess.Popen(cmd,cwd=Path(sys.executable if getattr(sys,'frozen',False) else __file__).parent)

    def dialog(self,name,width=800,height=620):
        win=QDialog(self)
        win.setWindowTitle(name)
        win.resize(width,height)
        l=QVBoxLayout(win)
        return win,l

    def reference(self):
        win,l=self.dialog('Reference • equations and terminology')
        find=QLineEdit()
        find.setPlaceholderText('Search topics, symbols or definitions…')
        l.addWidget(find)
        view=QTextBrowser()
        l.addWidget(view)
        entries=list(GLOSSARY.items())+[(c['title'],c['formula']+'\n'+c['advanced']) for c in self.course]
        def search(txt):
            view.setHtml(''.join(f'<h3 style="color:{C[0]}">{escape(a)}</h3><p>'+escape(b).replace('\n','<br>')+'</p>' for a,b in entries if txt.casefold() in (a+b).casefold()))
        find.textChanged.connect(search)
        search('')
        win.exec()

    def help(self):
        win,l=self.dialog('Getting started')
        view=QTextBrowser()
        view.setPlainText(HELP+'\n\nData folder\n'+str(self.folder))
        l.addWidget(view)
        win.exec()

    def save_run(self):
        self.enter_experiment()
        from PySide6.QtCore import QBuffer,QIODevice
        if self.clock.isActive():self.toggle()
        self.render()
        QApplication.processEvents()
        buf=QBuffer()
        buf.open(QIODevice.WriteOnly)
        self.charts.grab().save(buf,'PNG')
        cur=self.db.execute('INSERT INTO runs(title,params,result,notes,capture) VALUES(?,?,?,?,?)',
            (self.current['title'],json.dumps(self.values),self.result,self.notes.toPlainText(),bytes(buf.data())))
        self.db.commit()
        self.notice.setText(f'Saved run {cur.lastrowid}  •  Notebook')

    def notebook(self):
        win,l=self.dialog('Experiment notebook',1080,760)
        runs=self.db.execute('SELECT id,stamp,title FROM runs ORDER BY id DESC').fetchall()
        if not runs:
            return QMessageBox.information(self,'Notebook','Use Save run to capture the current settings, charts and notes.')
        names=[f'{i}   {title}   ·   {stamp} UTC' for i,stamp,title in runs]
        panels=[]
        columns=QHBoxLayout()
        l.addLayout(columns)
        def side(index):
            frame,layout=box()
            columns.addWidget(frame,1)
            pic=label()
            pic.setAlignment(Qt.AlignCenter)
            pic.setFixedHeight(260)
            result=label('','metric',True)
            notes=QTextEdit()
            params=QTextBrowser()
            def record():
                return self.db.execute('SELECT * FROM runs WHERE id=?',(runs[select.currentIndex()][0],)).fetchone()
            def show(*_):
                i,stamp,title,data,value,comment,blob=record()
                image=QPixmap()
                image.loadFromData(blob)
                pic.setPixmap(image.scaled(450,255,Qt.KeepAspectRatio,Qt.SmoothTransformation))
                result.setText(value)
                notes.setPlainText(comment)
                params.setPlainText('\n'.join(P[k][0]+'   '+str(v) for k,v in json.loads(data).items() if k in P))
            def restore():
                i,stamp,title,data,value,comment,blob=record()
                self.search.clear()
                self.list.setCurrentRow(next(j for j,c in enumerate(self.course) if c['title']==title))
                self.enter_experiment()
                self.reset(json.loads(data))
                self.notes.setPlainText(comment)
                win.accept()
            def update():
                self.db.execute('UPDATE runs SET notes=? WHERE id=?',(notes.toPlainText(),record()[0]))
                self.db.commit()
                for selector,refresh in panels:
                    if selector.currentIndex()==select.currentIndex():refresh()
            select=combo(names,names[min(index,len(names)-1)],show)
            panels.append((select,show))
            for w in (select,pic,result,params,notes):layout.addWidget(w)
            row(layout,button('Update annotation',update),button('Restore run',restore,True))
            show()
        side(0)
        side(1)
        l.addWidget(button('Export all runs and charts',self.report))
        win.exec()

    def report(self):
        from zipfile import ZipFile,ZIP_DEFLATED
        path=QFileDialog.getSaveFileName(self,'Export notebook','EchoLab report.zip','Archive (*.zip)')[0]
        if not path:return
        with ZipFile(path,'w',ZIP_DEFLATED) as z:
            report=['# EchoLab Academy · Experiment report']
            for i,stamp,title,data,result,notes,blob in self.db.execute('SELECT * FROM runs ORDER BY id'):
                z.writestr(f'run-{i}.png',blob)
                report.extend([f'## {i} · {title}',stamp+' UTC',notes,result,'```json\n'+json.dumps(json.loads(data),indent=2)+'\n```',f'![Chart](run-{i}.png)'])
            z.writestr('Report.md','\n\n'.join(report))

    def sweep(self):
        if self.clock.isActive():self.toggle()
        win,l=self.dialog('Parameter sweep',900,600)
        keys=[k for k in dict.fromkeys((*self.focus_keys,*self.spins)) if k in self.spins]
        table=QTableWidget()
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(['Setting','Measurement'])
        table.horizontalHeader().setStretchLastSection(True)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        count=QDoubleSpinBox()
        count.setDecimals(0)
        count.setRange(2,50)
        count.setValue(8)
        low,high=QDoubleSpinBox(),QDoubleSpinBox()
        def limits(*_):
            k=keys[which.currentIndex()]
            for s,x in zip((low,high),P[k][1:3]):
                s.setDecimals(self.spins[k].decimals())
                s.setRange(*P[k][1:3])
                s.setValue(x)
        which=combo([P[k][0] for k in keys],P[keys[0]][0],limits)
        limits()
        rows=[]
        def run():
            rows.clear()
            measurements=[]
            k=keys[which.currentIndex()]
            table.setHorizontalHeaderLabels([P[k][0],'Measurement'])
            for x in np.linspace(low.value(),high.value(),int(count.value())):
                x=int(round(x)) if P[k][-1]==1 else round(float(x),self.spins[k].decimals())
                d={**self.values,k:x}
                result,plots=experiment(self.current['lab'],d)
                if self.current['lab']=='roc':
                    measurements.append(float(result.split()[1]))
                elif self.current['lab']=='track':
                    measurements.append(float(result.split()[1]))
                elif self.current['lab'] in ('cfar','cube','chain'):
                    measurements.append(int(result.split()[-2]))
                rows.append((P[k][0],x,result,json.dumps(d)))
            table.setRowCount(len(rows))
            for j,(_,x,r,_) in enumerate(rows):
                table.setItem(j,0,QTableWidgetItem(str(x)))
                table.setItem(j,1,QTableWidgetItem(r))
            table.resizeColumnsToContents()
            stats=f'{len(set(r[2] for r in rows))} distinct readouts'
            if measurements:
                metric={'roc':'Pd','track':'RMS (m)'}.get(self.current['lab'],'Peaks')
                stats=f'{metric}   mean {np.mean(measurements):.4g}    σ {np.std(measurements):.4g}    min {min(measurements):g}    max {max(measurements):g}'
            status.setText(f'{len(rows)} runs  •  '+stats)
        def export():
            path=QFileDialog.getSaveFileName(win,'Export sweep','sweep.csv','CSV (*.csv)')[0]
            if path:
                with open(path,'w',encoding='utf-8-sig',newline='') as out:
                    writer=csv.writer(out)
                    writer.writerow(['Control','Value','Result','Parameters'])
                    writer.writerows(rows)
        row(l,which,label('From'),low,label('To'),high,label('Runs'),count,button('Run sweep',run,True))
        l.addWidget(table)
        status=label('','sub')
        row(l,status,None,button('Export CSV',export))
        run()
        win.exec()

    def author(self):
        win,l=self.dialog('Create exercise from the current experiment',660,610)
        l.addWidget(label('Use the current lab and settings. Edit the prompt, instructions and assessment below.','sub',True))
        fields={}
        for key,name in [('title','Unique title'),('goal','Objective'),('idea','Background'),('steps','Steps, one per line'),('question','Question'),('correct','Correct answer'),('wrong','Alternative answer'),('why','Explain the answer')]:
            w=QTextEdit() if key in ('steps','idea') else QLineEdit()
            val=self.current[key]
            if key=='title':val=''
            if isinstance(w,QTextEdit):w.setPlainText('\n'.join(val) if isinstance(val,list) else val)
            else:w.setText(val)
            fields[key]=w
            l.addWidget(label(name,'sub'))
            l.addWidget(w)
        def create():
            c={**self.current,'version':'Custom','start':self.values.copy()}
            c.pop('story',None)
            for k,w in fields.items():
                c[k]=(w.toPlainText() if isinstance(w,QTextEdit) else w.text()).strip()
                if not c[k]:return QMessageBox.warning(win,'Exercise','Please complete all fields.')
            if c['title'] in [a['title'] for a in self.course] or c['correct']==c['wrong']:
                return QMessageBox.warning(win,'Exercise','Use a unique title and distinct answers.')
            c['steps']=[x for x in c['steps'].splitlines() if x.strip()]
            self.db.execute('INSERT INTO custom VALUES(?,?)',(c['title'],json.dumps(c)))
            self.db.commit()
            self.course.append(c)
            self.search.clear()
            self.section.setCurrentIndex(0)
            self.populate()
            self.list.setCurrentRow(len(self.course)-1)
            self.workspace('Learn')
            win.accept()
        l.addWidget(button('Add to my course',create,True))
        win.exec()


HINTS={
'R':'One-way distance between the sensor and reflector.',
'v':'Positive for motion toward the radar. A motion angle further projects this speed.',
'f':'RF frequency. Higher frequency gives a shorter wavelength.',
'prf':'Pulse starts per millisecond. Sets both the delay interval and slow-time sampling rate.',
'width':'Time occupied by one burst or the displayed waveform window.',
'B':'Frequency span of the sweep. Receiver noise bandwidth in the thermal experiment.',
'watts':'Power while the transmitter is on.',
'gain':'Antenna power gain in the link budget, receiver gain for noise measurements.',
'rcs':'Equivalent scattering area toward the receiver.',
'noise':'Background power in dBm. In Thermal noise this is measured receiver output.',
'sep':'Distance between the two point reflectors along the line of sight.',
'angle':'0° points inward. 90° is cross-range motion.',
'n':'Number of coherent pulses transformed together.',
'snr':'Signal power divided by noise power, expressed in decibels.',
'cut':'Power threshold relative to the mean noise power.',
'seed':'Repeat a number to reproduce the same random sample sequence.',
'cell':'Compressed range index. One cell spans 12.5 m.',
'margin':'Decibels added to mean reference power.',
'dop':'Frequency mismatch multiplied by the observation duration. Choose Cuts to see it.',
'lag':'Shift as a fraction of signal duration. Choose Cuts to see it.',
'sweep':'Duration of one FMCW ramp. Longer ramps increase single-slope Doppler bias.',
'slow':'Time used to distinguish nearby Doppler frequencies.',
'span':'Minimum range span around the pair in the comparison plot.',
'spread':'Velocity dispersion for the moving scatterers or speed comparison.',
'path':'Elapsed time since emission. At 60 µs the pulse has travelled 18 km.',
'k':'Refraction represented by scaling the physical Earth radius.',
'q':'Larger values allow more deviations from constant velocity.',
'sigma':'Assumed and simulated independent coordinate noise standard deviation.'}

HELP="""Airborne radar

Every lesson opens with a 36-second 3D briefing. Drag to orbit, select a chapter or scrub the time bar. Choose Start experiment below the briefing text at any time. When the briefing ends, the arrow on that button moves to show you where to continue. Replay 3D briefing restores the scene. Clear Show before lessons for direct access to the plots. Laboratory mode also skips the briefing. Briefings illustrate the starting geometry and do not replay edited settings.

The observing radar is aboard an aircraft. Slant range is the direct distance to the antenna. Closing speed measures how quickly that distance shrinks. For an example of the difference between relative motion and ground motion, open Aircraft motion and ground Doppler. In the 3D Sandbox, Radar sets aircraft speed, heading and altitude. The rings follow the aircraft at its altitude. Tracks are relative to that moving origin.

Learn
To explore a worked problem choose Scenarios in the course filter and open a Scenario guide. Read what is happening, make a prediction and choose Try the change. Return to baseline compares the same problem under its original conditions. Click Equations for a variable explorer or model notes.

For a first course start at A pulse in flight. Work down the list in order, or search for a topic. Each lesson builds on the preceding material. Continue advances one experiment step. Pass the two-choice checkpoint to earn a check mark. Back revisits earlier steps. Progress and the last lesson persist locally. Reset restores experiment settings only.

Step focus
In Learn, the teal box at the top of the experiment panel identifies the controls to use for this step and what to watch. Follow numbered controls in order. Other settings remain editable below. Continue and Back update the recommendations without changing your values. Laboratory restores the original control order. Custom exercises and checkpoints have no suggested settings.

Beginner explains the intuition. Intermediate adds the equation. Advanced gives the assumptions and mathematical details. Scroll within the lesson for longer explanations. Reference searches equations and terminology across the course.

Laboratory
Hide the guide to give the charts more space. Type a value into a numeric control or drag its slider. The readout updates automatically. Run and Freeze animate pulse travel and tracking. Drag a 3D surface to orbit. For a line chart use the wheel to zoom and drag to pan. Changing a control fits the new data. The heatmap scale runs from dark blue at zero to amber at one for normalized magnitude, or −140 to −75 dBm for receiver power.

Notebook
Write a prediction, then Save run. Each entry records the settings, measurement, visible plots and notes. Compare two entries in Notebook, update their annotations or restore a run. Export creates a ZIP with Markdown and PNGs. Sweep evaluates a control at evenly spaced values with other settings fixed. A sweep exports separately as CSV. Only saved notes persist after closing.

Course authoring
Select a lesson as a template, configure the experiment and choose Create exercise. Local exercises reuse the selected mathematical model and equation. They appear at the end of the course.

3D Sandbox
Opens a separate simulation window. Follow the receiver, Slice the data cube, Adaptive thresholding and One echo through the chain open a linked starting scene. Select Send to lab in the sandbox to return its initial settings. Other lessons use independent models. Use Open for examples. The receiver, cube and adaptive detector labs use snapshots from the same engine. Other labs use focused calculations. The waveform comparison uses ideal responses and the finite-window waveform designer shows complex envelopes. See the accompanying guide for limitations.

Shortcuts
F11 full screen. Ctrl+L guide. Ctrl+E equations. Ctrl+B bookmark. Ctrl+Z / Ctrl+Y change history. Tools offers numeric practice, worksheets, floating plot snapshots and a light interface. Plot axes stay dark.

Recordings
Replay a recording opens the synthetic scan. Import a CSV with the columns time_s,true_range_km,measured_range_km,speed_mps in ascending time order. Save run includes imported values in the local notebook and exported report."""
def main():
    app=QApplication(sys.argv)
    app.setApplicationName('EchoLab Airborne')
    app.setStyle('Fusion')
    app.setStyleSheet(CSS)
    pg.setConfigOptions(antialias=True,foreground='#98b1c7')
    folder=QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)
    if '--check' in sys.argv:folder=sys.argv[sys.argv.index('--check')+1]
    win=Academy(folder)
    if '--check' in sys.argv:
        win.setAttribute(Qt.WA_DontShowOnScreen)
        win.show()
        for i in range(len(win.course)):
            win.list.setCurrentRow(i)
            for second in (3,16,31):
                win.intro.seek(second)
                win.intro.world.grab()
            win.intro.seek(win.intro.duration)
            win.intro.go.grab()
            win.intro.go.click()
            assert win.pages.currentIndex()==0
            if 'story' in win.current:win.intervention()
            app.processEvents()
        win.save_run()
        Path(folder,'verified.txt').write_text(str(len(win.course)))
        return
    win.showMaximized()
    sys.exit(app.exec())

if __name__=='__main__':
    main()





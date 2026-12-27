"""Guided case investigations, live equations, practice, and sandbox exchange."""
import json
from pathlib import Path
from html import escape
from uuid import uuid4
from math import log10
import numpy as np
from PySide6.QtWidgets import (QApplication,QDialog,QLabel,QPushButton,QTextBrowser,QHBoxLayout,
    QVBoxLayout,QMessageBox,QComboBox,QFileDialog,QInputDialog,QDoubleSpinBox,QDockWidget,QMenu)
from PySide6.QtCore import Qt,QTimer
from PySide6.QtGui import QShortcut,QKeySequence
import pyqtgraph as pg
from labs import P,experiment
from radar import lab_scene,Scenario
from flight_lessons import reading,explain

LINKED=('chain','bench','cube','cfar')
def formulas(d):
    # Output, units, quantities, numerical evaluator, interpretation.
    options=[
      ('Range limit','km',['prf'],lambda p:150/p,'A pulse must make its round trip before the next identical pulse. Divide the distance light travels in one interval by two.'),
      ('Velocity limit','m/s',['prf','f'],lambda p,f:75*p/f,'Set the two-way Doppler shift equal to half the slow-time sample rate. This assumes complex samples.'),
      ('Round-trip delay','µs',['R'],lambda r:r/.15,'Light covers 0.3 km per microsecond. Double the one-way range and divide by this speed.'),
      ('Wavelength','cm',['f'],lambda f:30/f,'One cycle travels at propagation speed divided by cycles per second. GHz gives a convenient result in centimetres.'),
      ('Sweep resolution','m',['B'],lambda b:150/b,'A compressed pulse has nominal duration 1/B at high time-bandwidth product. Multiply by half the propagation speed.'),
      ('Plain-pulse resolution','m',['width'],lambda t:150*t,'Return times must differ by about one pulse duration for a rectangular pulse.'),
      ('Doppler shift','Hz',['v','f'],lambda v,f:2*v*f/.3,'Motion changes both legs. Use signed radial speed and λ = 0.3/fGHz.'),
      ('Cell spacing','m/s',['prf','f','n'],lambda p,f,n:150*p/(f*n),'Divide the full velocity interval by the pulse count.'),
      ('Power level','dB',['ratio'],lambda x:10*log10(x),'Take ten times the decimal logarithm of the power ratio.'),
      ('Depth estimate','m',['depth','eps','assumed'],lambda h,e,a:h*(e/a)**.5,'True delay scales as square root of permittivity. Divide by the square root of the assumed value.'),
      ('Pitch','m',['ap','samples'],lambda a,n:a/(n-1),'The first and last positions bound N−1 intervals.'),
      ('Fused deviation','m',['sigma','other'],lambda a,b:(1/a**2+1/b**2)**-.5,'For independent, unbiased measurements the inverse variances add.'),
      ('Thermal input','dBm',['B'],lambda b:-174+10*log10(b*1e6),'At 290 K integrate approximately −174 dBm/Hz of input noise over the equivalent bandwidth.'),
      ('Noise exceedance','probability',['cut'],lambda c:np.exp(-c),'Integrate the unit exponential power density from threshold to infinity. This applies to one noise-power sample.'),
      ('PRI','µs',['prf'],lambda p:1000/p,'Invert pulse repetition frequency after converting from kHz.')]
    return [row for row in options if all(k in d for k in row[2])]

def story_html(c):
    s=c.get('story',{})
    items=[('The scene',s.get('scene',c['idea'])),('The measurement problem',s.get('challenge',c['goal'])),
        ('Prediction',s.get('predict',c['steps'][0])),('How the technique works',s.get('method',c['advanced'])),
        ('What to look for at the starting settings',s.get('observe',c['steps'][1] if len(c['steps'])>1 else c['goal'])),
        ('Where it can fail',s.get('limit',c['why'])),('Your experiment',s.get('task',c['steps'][-1])),
        ('Equation',c['formula']),('Model details',c['advanced'])]
    return reading(c)+''.join('<h3 style="color:#35afa8">'+escape(a)+'</h3><p>'+escape(b)+'</p>' for a,b in items if a not in ('The scene','The measurement problem') or s)


class Studio:
    def init_studio(self,mid,button,row,label):
        self.sessions={}
        self.stars={a[0][5:] for a in self.db.execute("SELECT key FROM prefs WHERE key LIKE 'star:%'")}
        self.star=button('☆',self.bookmark)
        self.star.setToolTip('Bookmark this lesson')
        self.brief=button('Field guide',self.read_case,True)
        self.tools=button('Tools',self.show_tools)
        self.fidelity=label('','sub')
        self.left_arrow=button('↶',lambda:self.undo(False))
        self.right_arrow=button('↷',lambda:self.undo(True))
        self.left_arrow.setToolTip('Undo setting')
        self.right_arrow.setToolTip('Redo setting')
        row(mid,self.star,self.brief,button('Equations',self.equations),self.fidelity,None,self.left_arrow,self.right_arrow,self.tools)
        self.links={}
        self.watch=QTimer(self)
        self.watch.timeout.connect(self.receive)
        self.watch.start(1000)
        self.marker=False
        self.light=False
        self.docks=[]
        for key,fn in [('F11',self.full),('Ctrl+Z',lambda:self.undo(False)),('Ctrl+Y',lambda:self.undo(True)),('Ctrl+B',self.bookmark),('Ctrl+L',self.read_case),('Ctrl+E',self.equations)]:
            QShortcut(QKeySequence(key),self,activated=fn)

    def studio_state(self):
        c=self.current
        self.star.setText('★' if c['title'] in self.stars else '☆')
        self.brief.setText('Scenario guide' if 'story' in c else 'Field guide')
        lab=c['lab']
        model='Sampled' if lab in LINKED+('paired','volume','auto','fft','adc') else 'Replay' if lab=='replay' else 'Statistical' if lab in ('stats','fluctuate','roc','fusion','weather') else 'Idealized'
        self.fidelity.setText(model)
        self.fidelity.setToolTip(c['advanced'])
        self.demo.setVisible('story' in c or lab=='replay')
        self.demo.setText('Import CSV' if lab=='replay' else 'Try the change')
        info=''
        if 'story' in c:
            info='From baseline  •  '+'  ·  '.join(P[k][0]+' → '+str(v) for k,v in c['story']['change'].items())
        elif lab in LINKED:
            info='Linked snapshot  •  3D Sandbox opens this scene. Use Send to lab to return its settings.'
        elif lab=='replay':
            info='Simulated receiver log' if '_trace' not in self.values else str(self.values.get('_source','Imported data'))
        self.action_info.setText(info)
        self.action_info.setVisible(bool(info))

    def update_studio(self):
        self.left_arrow.setEnabled(bool(self.history_undo))
        self.right_arrow.setEnabled(bool(self.history_redo))
        if 'story' in self.current:
            changed=self.values=={**self.current['start'],**self.current['story']['change']}
            self.demo.setText('Return to baseline' if changed else 'Try the change')
            self.notice.setText('Changed case  •  Compare the readouts' if changed else 'Baseline  •  Try a prediction' if self.values==self.current['start'] else 'Your settings  •  Compare with Reset')

    def intervention(self):
        self.enter_experiment()
        self.history_undo.append(self.values.copy())
        self.history_redo.clear()
        if self.current['lab']=='replay':
            from recordings import read_trace
            path=QFileDialog.getOpenFileName(self,'Recorded observations','','Measurements (*.csv)')[0]
            if path:
                try:self.reset({'_trace':read_trace(path),'_source':Path(path).name,'frame':1})
                except (OSError,ValueError) as err:QMessageBox.warning(self,'CSV error',str(err))
            return
        change=self.current['story']['change']
        self.reset(None if self.values=={**self.current['start'],**change} else change)
        self.step=4
        self.checkpoint()

    def undo(self,redo):
        stack,other=(self.history_redo,self.history_undo) if redo else (self.history_undo,self.history_redo)
        if stack:
            other.append(self.values.copy())
            self.reset(stack.pop())

    def bookmark(self):
        title=self.current['title']
        if title in self.stars:
            self.stars.remove(title)
            self.db.execute('DELETE FROM prefs WHERE key=?',('star:'+title,))
        else:
            self.stars.add(title)
            self.db.execute('REPLACE INTO prefs VALUES(?,?)',('star:'+title,'1'))
        self.db.commit()
        self.studio_state()
        self.filter(self.search.text())

    def read_case(self):
        self.render()
        c=self.current
        win,l=self.dialog(c['title']+'  /  Guide',800,750)
        view=QTextBrowser()
        view.setHtml('<h2>'+escape(c['title'])+'</h2>'+explain(c,self.values,self.result)+story_html(c))
        view.setStyleSheet('QTextBrowser {padding: 12px; font-size:11pt}')
        l.addWidget(view)
        if 'story' in c:
            b=QPushButton('Return to baseline' if self.values=={**c['start'],**c['story']['change']} else 'Run the changed case')
            b.clicked.connect(lambda:(win.accept(),self.intervention()))
            l.addWidget(b)
        win.exec()

    def equations(self):
        opts=formulas(self.values)
        win,l=self.dialog('Equation explorer',770,655)
        model=QLabel(self.current['formula'])
        model.setWordWrap(True)
        model.setObjectName('metric')
        l.addWidget(model)
        if not opts:
            view=QTextBrowser()
            view.setHtml(story_html(self.current))
            l.addWidget(view)
            win.exec()
            return
        pick=QComboBox();pick.addItems([r[0] for r in opts])
        l.addWidget(pick)
        about=QLabel();about.setWordWrap(True);l.addWidget(about)
        inputs=QHBoxLayout();l.addLayout(inputs)
        value=QLabel();value.setWordWrap(True);value.setObjectName('metric');l.addWidget(value)
        axis=QComboBox();l.addWidget(axis)
        graph=pg.PlotWidget(background='#101f30')
        l.addWidget(graph)
        apply=QPushButton('Apply these settings to the lesson')
        l.addWidget(apply)
        controls={}
        def calculate():
            if axis.currentIndex()<0:return
            name,units,keys,fn,why=opts[pick.currentIndex()]
            original=fn(*(self.values[k] for k in keys))
            args=[controls[k].value() for k in keys]
            val=fn(*args)
            value.setText(name+'('+', '.join(f'{x:g}' for x in args)+f') = {val:.6g} {units}     •     Before {original:.5g}     •     Δ {val-original:+.4g}')
            idx=axis.currentIndex()
            key=keys[idx]
            x=np.linspace(*P[key][1:3],201)
            y=[fn(*(args[:idx]+[v]+args[idx+1:])) for v in x]
            graph.clear()
            graph.setLabel('bottom',P[key][0]);graph.setLabel('left',units)
            graph.plot(x,y,pen='#4bded4')
            graph.plot([args[idx]],[val],symbol='o',symbolBrush='#ffc370')
            graph.autoRange()
        def build():
            while inputs.count():inputs.takeAt(0).widget().deleteLater()
            controls.clear()
            axis.blockSignals(True);axis.clear()
            name,units,keys,fn,why=opts[pick.currentIndex()]
            about.setText(why+' Select the variable to plot below.')
            for k in keys:
                title,lo,hi,_,step=P[k]
                sb=QDoubleSpinBox()
                sb.setDecimals(self.spins[k].decimals());sb.setRange(lo,hi);sb.setSingleStep(step)
                sb.setValue(self.values[k]);sb.setToolTip(self.spins[k].toolTip())
                controls[k]=sb;inputs.addWidget(QLabel(title));inputs.addWidget(sb)
                sb.valueChanged.connect(calculate)
                axis.addItem(title)
            axis.blockSignals(False);calculate()
        def transfer():
            self.history_undo.append(self.values.copy())
            self.history_redo.clear()
            self.reset({**self.values,**{k:int(w.value()) if w.decimals()==0 else w.value() for k,w in controls.items()}})
            win.accept()
        pick.currentIndexChanged.connect(build)
        axis.currentIndexChanged.connect(calculate)
        apply.clicked.connect(transfer)
        build()
        win.exec()

    def start_link(self,cmd):
        if self.current['lab'] not in LINKED:return
        path=self.folder/('scene-'+uuid4().hex+'.json')
        s=lab_scene(self.values)
        s.noise=max(-140,s.noise)
        s.margin=max(2,s.margin)
        path.write_text(s.dump(),encoding='utf8')
        self.links[path]=self.current['title']
        cmd.extend(['--link',str(path)])

    def receive(self):
        for path,title in self.links.items():
            result=path.with_suffix('.returned')
            if not result.exists():continue
            try:
                s=Scenario.load(result.read_text(encoding='utf8'))
                from desktop import validate
                validate(s)
                result.unlink()
            except (OSError,ValueError,TypeError,KeyError):
                continue
            active=self.current['title']==title
            d=(self.values if active else self.sessions[title]).copy()
            d['_scene']=s.dump()
            for k in ('clutter','noise','margin','seed'):
                if k in d:d[k]=getattr(s,k)
            self.sessions[title]=d
            if active:
                self.history_undo.append(self.values.copy())
                self.reset(d)
            self.notice.setText('Received scene  •  '+title)

    def full(self):
        if self.isFullScreen():self.showMaximized()
        else:self.showFullScreen()

    def theme(self):
        self.light=not self.light
        if self.light:
            self.setStyleSheet('QWidget{background:#f0f5fa;color:#162c42} QTextBrowser,QListWidget,QComboBox,QLineEdit,QDoubleSpinBox,QTextEdit{background:white;color:#162c42} QPushButton{background:#d9e6f1;color:#102539} QLabel#eyebrow,QLabel#brand{color:#006d71} QLabel#sub{color:#3c5671} QLabel#metric{background:#d3efed;color:#034849} QListWidget::item:selected{background:#bddfe1;color:#072734}')
        else:self.setStyleSheet('')
        self.refresh_progress()
        self.guide_text()

    def float_plot(self):
        win=QDockWidget(self.current['title']+'   •   Snapshot',self)
        from PySide6.QtWidgets import QWidget
        panel=QWidget()
        box=QVBoxLayout(panel)
        graphitems=[]
        for desc in experiment(self.current['lab'],self.values)[1]:
            g=type(self.graphs[0])()
            box.addWidget(g)
            g.display(desc)
            graphitems.append(g)
        win.setWidget(panel)
        self.addDockWidget(Qt.BottomDockWidgetArea,win)
        win.setFloating(True)
        win.resize(790,560)
        win.setAttribute(Qt.WA_DeleteOnClose)
        win.show()

    def worksheet(self):
        path=QFileDialog.getSaveFileName(self,'Save worksheet','Worksheet.md','Markdown (*.md)')[0]
        if not path:return
        c=self.current
        text=['# '+c['title'],c['goal'],c['idea'],c['formula'],'## Prediction',self.notes.toPlainText() or 'Write a prediction before running the experiment.']
        text+=['- [ ] '+x for x in c['steps']]
        text+=['## Baseline',experiment(c['lab'],c['start'])[0],'## Current run',self.result]
        text+=[f'- {P[k][0]} = {v}' for k,v in self.values.items() if k in P]
        text+=['## Explain the result',c['question'],'What evidence supports your answer? Which assumption would you test next?']
        Path(path).write_text('\n\n'.join(text),encoding='utf8')

    def practice(self):
        items=[('Delay in µs at 6 km',40,'Double 6 km and divide by 0.3 km/µs.'),
               ('Nominal chirp resolution in metres at 6 MHz',25,'Divide 150 by the bandwidth in MHz.'),
               ('Reported kilometres at 32 km and 10 kHz PRF',2,'Subtract two 15 km intervals.'),
               ('Closing Doppler in Hz at 3 GHz and 5 m/s',100,'Divide twice the speed by 0.1 m.'),
               ('Power in dB for a ratio of 100',20,'Use ten times the base-ten logarithm.')]
        score=0
        for i,(prompt,val,why) in enumerate(items):
            x,ok=QInputDialog.getDouble(self,f'Practice  {i+1} / {len(items)}',prompt,0,-1e6,1e6,3)
            if not ok:return
            passed=abs(x-val)<.01
            score+=passed
            QMessageBox.information(self,'Correct' if passed else 'Review',f'Answer  {val:g}\n{why}')
        QMessageBox.information(self,'Practice results',f'{score} of {len(items)} correct')

    def show_tools(self):
        menu=QMenu(self)
        for title,fn in [('Numeric practice',self.practice),('Export worksheet',self.worksheet),
                         ('Float chart snapshot',self.float_plot),('Light / dark controls',self.theme),
                         ('Full screen    F11',self.full),('Keyboard help',self.help)]:
            menu.addAction(title,fn)
        menu.exec(self.tools.mapToGlobal(self.tools.rect().bottomLeft()))



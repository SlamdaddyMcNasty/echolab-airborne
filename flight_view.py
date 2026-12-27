"""Offline, software-projected 3D scene briefings. All distances are illustrative."""
from math import cos,sin,pi,sqrt,exp,atan2
from time import perf_counter
from PySide6.QtCore import Qt,QTimer,QPointF,QRectF,QVariantAnimation
from PySide6.QtGui import QColor,QPen,QPainter,QPolygonF,QLinearGradient,QFont
from PySide6.QtWidgets import (QWidget,QHBoxLayout,QVBoxLayout,QPushButton,QLabel,QSlider,
                              QCheckBox,QTextBrowser,QComboBox,QSplitter)
from flight_lessons import script
from html import escape

TEAL='#62f6e4'
AMBER='#ffc273'
VIOLET='#c6adff'
PALE='#e1f1fc'
WATER={'sea','deck','water','descent','rain','air','fold','pair','power','phase','fusion','track','multi'}
VERTICAL={'close','pad','hover','water','deck','descent','ice','ramp','field'}
SIGNALS={'signal','samples','chain','phase','noise','array','ramp'}

class World(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(255,205)
        self.mode='air'
        self.lab='flight'
        self.u=self.yaw=self.pitch=0
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip('Drag to rotate the scene. Aircraft, distances and elapsed time are schematic.')

    def mousePressEvent(self,e):
        self.origin=e.position()
    def mouseMoveEvent(self,e):
        if e.buttons() and hasattr(self,'origin'):
            d=e.position()-self.origin
            self.yaw+=d.x()*.008
            self.pitch=max(-.19,min(.8,self.pitch+d.y()*.006))
            self.origin=e.position()
            self.update()

    def project(self,x,y,z):
        side=self.ca*x-self.sa*y
        forward=self.sa*x+self.ca*y
        depth=forward*self.cb+(z-2)*self.sb
        scale=self.scale*19/(19+depth)
        return QPointF(self.cx+scale*side,self.cy-scale*(forward*self.sb+(z-2)*self.cb))

    def line(self,pts,col,width=1,dash=False):
        pen=QPen(QColor(col),width)
        if dash:pen.setStyle(Qt.DashLine)
        self.p.setPen(pen)
        self.p.drawPolyline(QPolygonF([self.project(*pt) for pt in pts]))

    def face(self,pts,col,edge=None):
        self.p.setPen(QPen(QColor(edge),.7) if edge else Qt.NoPen)
        self.p.setBrush(QColor(col))
        self.p.drawPolygon(QPolygonF([self.project(*pt) for pt in pts]))

    def dot(self,pt,col,r):
        self.p.setPen(Qt.NoPen)
        self.p.setBrush(QColor(col))
        self.p.drawEllipse(self.project(*pt),r,r)

    def tag(self,pt,text,col,dy=-41,dx=0):
        p=self.p
        a=self.project(*pt)
        p.setFont(QFont('Segoe UI',9,QFont.DemiBold))
        ww=p.fontMetrics().horizontalAdvance(text)+16
        xx=max(5,min(self.width()-ww-5,a.x()-ww/2+dx))
        yy=max(32,min(self.height()-53,a.y()+dy))
        p.setPen(QPen(QColor(col),1))
        p.drawLine(a,QPointF(xx+ww/2,yy+10))
        p.setBrush(QColor('#ec0a1a29'))
        p.drawRoundedRect(QRectF(xx,yy,ww,22),5,5)
        p.setPen(QColor(col))
        p.drawText(QRectF(xx,yy,ww,22),Qt.AlignCenter,text)

    def circle(self,where,r,col,thickness=1):
        x,y,z=where
        self.line([(x+r*cos(j*pi/24),y+r*sin(j*pi/24),z) for j in range(49)],col,thickness)

    def ground(self):
        water=self.mode in WATER
        def height(i,j):
            if self.mode=='ridge':
                return 2.1*exp(-.58*i*i)*(1+.1*sin(j*2))
            if water:return .047*sin(i*2+j*1.5+self.u*22)+.024*cos(i*3-j+self.u*15)
            if self.mode in ('ice','field','pad','close','hover','sar'):return 0
            return .12*(cos(2*i+3*j)+sin(1.4*i-j)+2)
        cells={(x,y):(x,y,height(x,y)) for x in range(-14,15) for y in range(-11,25)}
        for j in range(23,-11,-1):
            for i in range(-14,14):
                a,b,c,d=[cells[key] for key in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                if self.project(*a).y() > self.height()+110:continue
                level=int(5*sin(i*2+j)+4*cos(j*3-i)+a[2]*15)
                if water:colors=QColor(10,58+level,79+level),QColor(12,61+level,79+level)
                elif self.mode=='ice':colors=QColor(108,160+level,186),QColor(132,181,201)
                else:colors=QColor(32+level,69+level,70+level),QColor(36+level,73+level,75+level)
                self.face([a,b,c],colors[0],colors[0])
                self.face([c,d,a],colors[1],colors[1])
                if water and (3*i+5*j)%11==0:
                    self.line([(i,j,a[2]+.01),(i+.48,j+.1,a[2]+.02)],'#508ea5')
        if self.mode=='field':
            for i in range(-9,10):
                self.line([(i*.35,-4,.05),(i*.35,6,.05)],'#91af69',4)
        if self.mode in ('deck','pad','close','hover'):
            self.face([(-2,-1.5,.14),(2,-1.5,.14),(2,1.5,.14),(-2,1.5,.14)],'#485867','#b0c6d2')
            self.circle((0,0,.18),1,'#e6c260',2)
            for i in (-.35,.35):self.line([(i,-.52,.2),(i,.52,.2)],PALE,3)
            self.line([(-.35,0,.2),(.35,0,.2)],PALE,3)

    def aircraft(self,origin,angle,size,accent,rotor=False):
        x,y,z=origin
        def xyz(a,b,c):return (x+size*(a*cos(angle)-b*sin(angle)),y+size*(a*sin(angle)+b*cos(angle)),z+size*c)
        def poly(points,color):
            self.face([xyz(*v) for v in points],color,'#405570')
        # Ground shadow and a projected flight path.
        self.face([(x+size*i,y+size*j,.04) for i,j in [(-1,0),(0,-.35),(.9,0),(0,.35)]],'#5005101c')
        if not rotor:
            for sign in (1,-1):
                poly([(.38,0,0),(-.28,1.31*sign,.09),(-.55,1.31*sign,.09),(-.36,0,0)],'#8ca8bc' if sign<0 else '#738da6')
                poly([(-.58,0,.08),(-.96,.52*sign,.13),(-1.08,.51*sign,.12),(-.96,0,.08)],'#93abba')
                self.dot(xyz(-.36,1.3*sign,.09),accent,2)
        rings=[(-1,.04,.08),(-.64,.11,.04),(.22,.165,0),(.71,.15,0),(.94,.08,-.025),(1,0,-.03)]
        for k in [0,1,2,3,4,5,6,7]:
            def station(i,j):
                u,r,h=rings[i]
                return u,r*cos(j*pi/4),h+r*sin(j*pi/4)
            for i in range(len(rings)-1):
                if k>4:continue
                color=['#9cb1c5','#d6e7ee','#d9e7ec','#7994aa','#415870'][k]
                if i==3 and k in [1,2,3]:color='#173144'
                poly([station(i,k),station(i+1,k),station(i+1,k+1),station(i,k+1)],color)
        poly([(-1,0,.08),(-1.05,0,.53),(-.87,0,.53),(-.56,0,.09)],'#8198ac')
        self.line([xyz(-1,0,.46),xyz(-.84,0,.46)],accent,2)
        if rotor:
            self.line([xyz(0,0,.1),xyz(0,0,.42)],PALE,2)
            for phi in (0,pi/2):
                r=self.u*130+phi
                self.line([xyz(i*1.16*cos(r),i*1.16*sin(r),.42) for i in (-1,1)],'#c1dce5',2)
        elif accent==TEAL:
            self.line([xyz(-.16,0,.1),xyz(-.16,0,.32)],PALE,3)
            self.face([xyz(-.16+.38*cos(q*pi/14),.38*sin(q*pi/14),.34) for q in range(28)],'#486071',TEAL)
        self.dot(xyz(.88,0,.06),accent,3)

    def ray(self,src,dst,phase,index=0):
        x,y,z=src
        dx,dy,dz=[b-a for a,b in zip(src,dst)]
        length=sqrt(dx*dx+dy*dy+dz*dz)
        ux,uy,uz=dx/length,dy/length,dz/length
        h=sqrt(ux*ux+uy*uy)
        j=(-uy/h,ux/h,0) if h>1e-6 else (1,0,0)
        k=(uy*j[2]-uz*j[1],uz*j[0]-ux*j[2],ux*j[1]-uy*j[0])
        def path(t,u=0,v=0):
            return tuple(a+t*b+u*c+v*d for a,b,c,d in zip(src,(dx,dy,dz),j,k))
        spread=.095*length
        if not index:
            for vec in [(1,0),(0,1)]:
                self.face([src,path(1,vec[0]*spread,vec[1]*spread),path(1,-vec[0]*spread,-vec[1]*spread)],'#2344d6df','#4e57d3de')
        self.line([src,dst],'#928ed8de',1,True)
        returning=phase>.5
        t=2*(1-phase) if returning else 2*phase
        color=AMBER if returning else TEAL
        for m in range(2):
            radius=max(.025,spread*(t if not returning else 1-t))
            self.line([path(t+m*(.016 if returning else -.016),radius*cos(i*pi/14),radius*sin(i*pi/14)) for i in range(29)],color,1.45)
        self.dot(path(t),color,3)
        if abs(t-1)<.14:self.dot(dst,AMBER,6)

    def instruments(self,mode):
        p=self.p
        rect=QRectF(15,self.height()-83,self.width()-30,69)
        p.setPen(QPen(QColor('#47667e')))
        p.setBrush(QColor('#e50a1a2a'))
        p.drawRoundedRect(rect,6,6)
        p.setFont(QFont('Consolas',9))
        p.setPen(QColor(PALE))
        title={'signal':'Transmitted burst','chain':'Echo samples','samples':'Sampling clock','noise':'Noise + echo','phase':'Phase','ramp':'Signed sweep','array':'Element phase'}[mode]
        p.drawText(25,self.height()-57,title)
        w=rect.width()-154
        def xy(u,v):return QPointF(154+w*u,self.height()-48-v*23)
        p.setPen(QPen(QColor('#4c687f')))
        p.drawLine(xy(0,0),xy(1,0))
        def trace(u):
            if mode=='noise':return .2*sin(252*u+self.u*53)+.2*cos(422*u-self.u*23)+.7*exp(-600*(u-.55)**2)
            if mode=='chain':return sin(u*120)*exp(-260*(u-.36-.18*self.u)**2)
            if mode=='ramp':return 1-4*abs((u+self.u)%1-.5)
            return sin(2*pi*((4*u+10*u*u if mode=='signal' else 4*u)-self.u*6))
        p.setPen(QPen(QColor(TEAL),1.5))
        p.drawPolyline(QPolygonF([xy(i/240,trace(i/240)) for i in range(241)]))
        if mode in ('samples','array','phase'):
            p.setBrush(QColor(AMBER))
            p.setPen(Qt.NoPen)
            for i in range(17):p.drawEllipse(xy(i/16,trace(i/16)),3,3)
        else:
            p.setPen(QPen(QColor(AMBER),2))
            t=(self.u*3)%1
            p.drawLine(xy(t,-1.15),xy(t,1.15))

    def paintEvent(self,event):
        p=self.p=QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            w,h=self.width(),self.height()
            m=self.mode
            u=self.u
            beat=min(2,int(3*u))
            view_h=h-78 if m in SIGNALS else h
            sky=QLinearGradient(0,0,0,h)
            sky.setColorAt(0,QColor('#0c1e38'));sky.setColorAt(.62,QColor('#416c87'));sky.setColorAt(1,QColor('#14293e'))
            p.fillRect(self.rect(),sky)
            a=self.yaw-.44+.67*u
            b=.40+self.pitch+.09*sin(pi*u)
            self.ca,self.sa=cos(a),sin(a)
            self.cb,self.sb=cos(b),sin(b)
            self.cx=w/2;self.cy=view_h*.52
            self.scale=min(w/11.7,view_h/7.1)
            self.ground()
            own=(-3.65+u*1.3,-.1,3.3)
            other=(3.4-.8*u,.12,2.25)
            name='Radar aircraft'
            obj='Second aircraft'
            rotor=False
            aircraft=True
            extras=[]
            if m in VERTICAL:
                rotor=m not in ('water','descent')
                own=(-.85+1.7*u if not rotor else 0,0,4.1-u*1.7 if m in ('descent','ramp') else 3.65+.04*sin(22*u))
                other=(own[0],0,.2 if rotor else .05)
                obj={'water':'Ocean footprint','deck':'Deck echo','pad':'Pad echo','ice':'Ice surface','field':'Canopy','hover':'Reflector','descent':'Surface'}.get(m,'Surface echo')
                aircraft=False
                if m in ('deck','pad','hover','ice'):
                    extras=[(.65,0,.04 if m!='ice' else -.64)]
            if m in ('ground','cross','sar') and self.lab!='doppler':
                own=(-4.1+8.2*u,-1.1,3.8)
                other=(0,1,.2)
                obj='Fixed return'
                aircraft=False
                self.line([(-4.5,-1.1,3.8),(4.5,-1.1,3.8)],'#9fc1d7',1,True)
                if m=='sar':
                    extras=[(1.2,1,.2)]
                    for i in range(1,int(18*u)+1):
                        self.line([(-4.1+8.2*i/18,-1.1,3.8),other],'#8064c7d6')
            if m=='sea':
                aircraft=False
                other=(2.9,0,.07)
                obj='Surface patch'
                extras=[(3.7,.4,.07)]
            if m=='rain':
                aircraft=False
                obj='Rain volume'
                for i in range(85):
                    self.dot((other[0]+1.2*sin(i*3.84),cos(i*7),other[2]+.55*cos(i*.72)), '#408fbdd4',self.scale*(.17+.09*cos(i)))
                    self.line([(other[0]+sin(45*i),cos(i),.25+(i*.74-8*u)%1.8+j) for j in [0,.15]],'#8fd7efff')
            if m=='ridge':
                other=(3.5,0,.9+1.8*u)
                obj='Line of sight'
            if m=='power':other=(.3+3.7*u,0,2.4)
            if m=='pair':extras=[(other[0]+1.2,other[1]+.3,other[2]-.05)]
            if m=='track':
                other=(2+1.4*u,2-4*u,2.6-.65*sin(pi*u))
                for i in range(int(u*34)):
                    q=i/34
                    self.dot((2+1.4*q+.18*sin(33*i),2-4*q,2.6-.65*sin(pi*q)+.2*cos(4*i)),VIOLET,2.5)
            if m=='multi':
                self.aircraft((-.6,1.8,3.45),.9,.63,VIOLET)
                self.line([own,(-.6,1.8,3.45),other],VIOLET,1.6,True)
                obj='Scattered path'
            if m=='array':
                for i in range(8):
                    pos=(own[0]+.5,-.75+i*.18,own[2]-.25)
                    self.line([pos,other],'#5055e8da')
                    self.dot(pos,TEAL if (u*24-i)%8<3 else VIOLET,3)
            if m=='beam':
                other=(3,2*sin(6*pi*u),2.2)
                obj='Beam centre'
                aircraft=False
            if m=='cross' and self.lab=='doppler':
                own=(0,-1,3.3)
                other=(-4.1+8.2*u,2,2.1)
                obj='Passing aircraft'
                aircraft=True
            if m in ('ground','sea','sar','cross') and not aircraft or m in VERTICAL:
                for pt in [other]+extras:
                    self.circle(pt,.43+.13*sin(18*u),AMBER,1.6)
                    self.dot(pt,AMBER,4)
            phase=(u*6)%1
            if m=='fold':
                clock=(u*3%1)*200
                if clock<=120:self.ray(own,other,clock/120)
                if clock>=100:self.ray(own,other,(clock-100)/120,1)
                phase=clock/120
            else:
                self.ray(own,other,phase)
            for j,extra in enumerate(extras):
                self.ray(own,extra,(phase-.06)%1,j+1)
                if m=='pair':self.aircraft(extra,pi,.47,AMBER)
            if aircraft:self.aircraft(other,0 if m=='cross' else pi,.66,AMBER)
            self.aircraft(own,0,1.03,TEAL,rotor)
            if m=='fold' and beat>0:
                fake=tuple(x+(y-x)/6 for x,y in zip(own,other))
                self.dot(fake,VIOLET,6)
                self.tag(fake,'Indicated 3 km',VIOLET,34,43)
            if m=='fusion':
                self.dot((other[0]-.4,.12,other[2]+.2),VIOLET,4)
            if m=='fold':obj='True 18 km'
            self.tag(own,name,TEAL,-60,-55 if m in VERTICAL else 0)
            self.tag(other,obj,AMBER,20 if m in VERTICAL else -42,75 if m in VERTICAL else 0)
            if m in SIGNALS:self.instruments(m)
            p.setFont(QFont('Segoe UI',9))
            p.setPen(QColor(PALE))
            p.drawText(12,19,'3D  /  Drag to orbit    ·    Illustrative scale')
            if m not in SIGNALS:
                note='Teal  /  Transmit' if phase<.5 else 'Amber  /  Echo'
                if m=='fold':
                    note=f'{clock:05.1f} µs    •    TX 1 at 0    /    TX 2 at 100    /    Echo 1 at 120 µs'
                elif self.lab=='flight':
                    note+=f'    •    {phase*120:.1f} µs    •    {36*min(phase,1-phase):.2f} km from radar'
                elif m in ('ground','cross'):
                    note='Closing   /   Range decreases' if u<.47 else 'Opening   /   Range increases' if u>.53 else 'Near closest approach   /   Low range rate'
                elif m=='sar':note=f'{int(18*u)+1} sensor positions along flight path'
                p.drawText(13,h-12,note)
        finally:p.end()


class ExperimentButton(QPushButton):
    """Keep the hit area still while the arrow points forward at the end."""
    def __init__(self):
        super().__init__('Start experiment')
        self.setMinimumHeight(48)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleDescription('Leave the briefing and open the interactive experiment.')
        self.setStyleSheet("""
            QPushButton {background:#54e3cf; color:#06292e; border:2px solid #54e3cf;
                border-radius:8px; text-align:left; padding:8px 46px 8px 16px;
                font:bold 11pt 'Segoe UI'}
            QPushButton:hover {background:#83f5df;border-color:#83f5df}
            QPushButton:pressed {background:#38c3b3;border-color:#38c3b3}
            QPushButton:focus {border-color:#146575}
        """)
        self.nudge=QVariantAnimation(self)
        self.nudge.setDuration(950)
        self.nudge.setLoopCount(3)
        self.nudge.setStartValue(0.0)
        self.nudge.setEndValue(1.0)
        self.nudge.valueChanged.connect(lambda _:self.update())

    def paintEvent(self,event):
        super().paintEvent(event)
        phase=self.nudge.currentValue() if self.nudge.state()==QVariantAnimation.Running else 0
        x=self.width()-25+8*sin(pi*phase)**2
        y=self.height()/2
        painter=QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor('#06292e'),2.5,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        painter.drawLine(QPointF(x-17,y),QPointF(x,y))
        painter.drawPolyline(QPolygonF([QPointF(x-7,y-7),QPointF(x,y),QPointF(x-7,y+7)]))
        painter.end()

    def hideEvent(self,event):
        self.nudge.stop()
        super().hideEvent(event)


class Preface(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.seconds=0
        self.beat=-1
        self.duration=36
        layout=QVBoxLayout(self)
        layout.setContentsMargins(12,3,6,4)
        header=QHBoxLayout()
        self.head=QLabel('AIRBORNE   /   PRE-FLIGHT')
        self.head.setObjectName('eyebrow')
        self.auto=QCheckBox('Show before lessons')
        pref=owner.db.execute("SELECT value FROM prefs WHERE key='preface'").fetchone()
        self.auto.setChecked(pref is None or pref[0]=='yes')
        self.auto.toggled.connect(self.save_choice)
        header.addWidget(self.head)
        header.addStretch()
        header.addWidget(self.auto)
        layout.addLayout(header)
        self.title=QLabel()
        self.title.setObjectName('title')
        self.title.setWordWrap(True)
        layout.addWidget(self.title)
        split=QSplitter(Qt.Horizontal)
        self.world=World()
        split.addWidget(self.world)
        narrative=QWidget()
        column=QVBoxLayout(narrative)
        column.setContentsMargins(8,0,0,0)
        self.description=QTextBrowser()
        self.description.setMinimumWidth(218)
        column.addWidget(self.description,1)
        self.prompt=QLabel('Next step')
        self.prompt.setObjectName('eyebrow')
        column.addWidget(self.prompt)
        self.go=ExperimentButton()
        self.go.clicked.connect(owner.enter_experiment)
        column.addWidget(self.go)
        split.addWidget(narrative)
        split.setChildrenCollapsible(False)
        split.setSizes([645,315])
        layout.addWidget(split,1)
        steps=QHBoxLayout()
        self.pages=[]
        for i,name in enumerate(['01   Situation','02   Challenge','03   Read the plots']):
            button=QPushButton(name)
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False,j=i:self.seek(j*12))
            steps.addWidget(button)
            self.pages.append(button)
        layout.addLayout(steps)
        bar=QHBoxLayout()
        self.play=QPushButton('Pause')
        self.play.clicked.connect(self.toggle)
        bar.addWidget(self.play)
        self.slider=QSlider(Qt.Horizontal)
        self.slider.setRange(0,360)
        self.slider.sliderMoved.connect(lambda x:self.seek(x/10))
        bar.addWidget(self.slider,1)
        self.count=QLabel()
        bar.addWidget(self.count)
        self.speed=QComboBox()
        self.speed.addItems(['0.5×','1×','1.5×','2×'])
        self.speed.setCurrentIndex(1)
        bar.addWidget(self.speed)
        layout.addLayout(bar)

    def save_choice(self,on):
        self.owner.db.execute("REPLACE INTO prefs VALUES('preface',?)",('yes' if on else 'no',))
        self.owner.db.commit()

    def start(self,c):
        self.c=c
        mode,*self.paragraphs=script(c)
        self.world.mode=mode
        self.world.lab=c['lab']
        self.world.yaw=self.world.pitch=0
        self.title.setText(c['title'])
        self.beat=-1
        self.seek(0)
        self.resume()

    def resume(self):
        self.last=perf_counter()
        self.timer.start(40)
        self.play.setText('Pause')

    def stop(self):
        self.timer.stop()
        self.play.setText('Replay' if self.seconds>=self.duration else 'Play')

    def toggle(self):
        if self.timer.isActive():self.stop()
        else:
            if self.seconds>=self.duration:self.seek(0)
            self.resume()

    def tick(self):
        now=perf_counter()
        if not self.slider.isSliderDown() and self.isVisible():
            self.seek(self.seconds+(now-self.last)*[.5,1,1.5,2][self.speed.currentIndex()])
        self.last=now

    def seek(self,t):
        was_done=self.seconds>=self.duration
        self.seconds=min(self.duration,t)
        self.slider.setValue(round(10*self.seconds))
        self.count.setText(f'{int(self.seconds):02} / 36 s')
        self.world.u=self.seconds/self.duration
        self.world.update()
        stage=min(2,int(self.seconds//12))
        if stage!=self.beat:
            self.beat=stage
            for i,button in enumerate(self.pages):button.setChecked(i==stage)
            heading=['What is happening?','Why is it difficult?','What should I look for?'][stage]
            body=self.paragraphs[stage]
            hint=[self.c['goal'],self.c.get('story',{}).get('predict',self.c['question']),self.c['steps'][0] if 'story' not in self.c else self.c['story']['task']][stage]
            sub=['Your objective','Think ahead','Try it yourself'][stage]
            tone='#006864' if self.owner.light else '#68e5d4'
            self.description.setHtml(f'<h3 style="color:{tone}">{heading}</h3><p style="font-size:11pt">{escape(body)}</p><h4 style="color:{tone}">{sub}</h4><p>{escape(hint)}</p>')
        if self.seconds>=self.duration:
            self.stop()
            if not was_done:
                self.prompt.setText('✓  Briefing complete')
                self.go.nudge.start()
        else:
            if was_done:
                self.prompt.setText('Next step')
                self.go.nudge.stop()
                self.go.update()
            if not self.timer.isActive():self.play.setText('Play')




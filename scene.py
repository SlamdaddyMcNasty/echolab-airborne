"""Orthographic world camera, in kilometres east, north and up."""
from math import cos, sin, radians


class Camera:
    def __init__(self):
        self.yaw = 0
        self.pitch = 34
        self.zoom = 1

    def project(self, w, h):
        a, b = radians(self.yaw), radians(self.pitch)
        scale = min(w / 23, h / (22 * sin(b) + 3)) * self.zoom
        def point(x, y, z=0):
            return (w / 2 + scale * (x*cos(a) - y*sin(a)),
                    h * .53 - scale * ((y*cos(a) + x*sin(a))*sin(b) + z*cos(b)))
        return point

    def orbit(self, dx, dy):
        self.yaw = (self.yaw + dx * .4) % 360
        self.pitch = min(90, max(10, self.pitch + dy * .35))

    def magnify(self, amount):
        self.zoom = max(.45, min(4, self.zoom * 1.12 ** amount))


def polar(angle, radius, height=0):
    angle = radians(angle)
    return radius*sin(angle), radius*cos(angle), height


from tkinter import Canvas

CYAN = "#4bded4"
ORANGE = "#ffb567"
MUTED = "#859fb3"
TEXT = "#e0ebf5"
INK = "#08131f"
MONO = ("Consolas", 10)


class World(Canvas):
    def __init__(self,parent,select):
        super().__init__(parent,bg=INK,highlightthickness=0,width=500,height=350)
        self.cam = Camera()
        self.select = select
        self.key = None
        self.spots = {}
        self.bind("<Button-1>",self.press)
        self.bind("<B1-Motion>",self.drag)
        self.bind("<MouseWheel>",lambda e:self.cam.magnify(e.delta/120))

    def press(self,e):
        self.start = e.x,e.y
        for name,(x,y) in self.spots.items():
            if abs(e.x-x)<17 and abs(e.y-y)<17:
                self.select(name)
                break

    def drag(self,e):
        self.cam.orbit(e.x-self.start[0],e.y-self.start[1])
        self.start = e.x,e.y

    def view(self,top=False):
        self.cam = Camera()
        if top:
            self.cam.pitch = 90

    def draw(self,sim,selected,truth,tracks):
        w,h = self.winfo_width(),self.winfo_height()
        key = w,h,self.cam.yaw,self.cam.pitch,self.cam.zoom,sim.tick,id(sim),selected,truth,tracks
        if key == self.key:
            return
        self.key = key
        self.delete("all")
        p = self.cam.project(w,h)
        s,a = sim.s,sim.az
        ox,oy,height=s.platform(sim.t)
        def arc(r,start,end,z=0,n=100):
            return [p(*polar(start+(end-start)*i/n,r,z)) for i in range(n+1)]
        def line(points,color,**kw):
            self.create_line(*points,fill=color,**kw)
        def label(x,y,text,color=MUTED,anchor="center",font=MONO):
            self.create_text(x,y,text=text,fill=color,anchor=anchor,font=font)
        def dot(x,y,r,color,fill=""):
            self.create_oval(x-r,y-r,x+r,y+r,outline=color,fill=fill)
        self.create_polygon(*arc(10,0,360),fill="#0b1c2a")
        for i in range(-9,10):
            j = (100-i*i)**.5
            line([p(i,-j),p(i,j)],"#112c3b")
            line([p(-j,i),p(j,i)],"#112c3b")
        left,right = a-s.beam/2,a+s.beam/2
        for i in range(22):
            start = left+i*s.beam/22
            color = "#%02x%02x%02x"%(9,49+i*3,60+i*3)
            self.create_polygon(p(0,0),*arc(10,start,start+s.beam/22,0,4),fill=color,outline=color)
        for i in range(0,360,15):
            line([p(0,0),p(*polar(i,10))],"#234757" if i%90==0 else "#153546")
        for i in range(0,360,2):
            line([p(*polar(i,9.72 if i%10==0 else 9.89)),p(*polar(i,10))],"#427080")
        for i in (2,4,6,8,10):
            line(arc(i,0,360),"#325868" if i!=10 else "#447988")
            label(*p(*polar(112+self.cam.yaw,i)),str(i)+" km","#82a9b8")
        for i,n in enumerate("NESW"):
            label(*p(*polar(90*i,10.65)),n,CYAN if not i else TEXT)
        if s.terrain:
            ground=lambda x,y,z=0:p(x-ox,y-oy,z-height)
            for y in [i/5 for i in range(-10,11)]:
                line([ground(3.6,y),ground(4,y,.85),ground(4.4,y)],"#9c805e")
            line([ground(4,-2,.85),ground(4,2,.85)],ORANGE)
        line([p(0,0),p(*polar(right,10*cos(radians(s.tilt)),10*sin(radians(s.tilt))))],CYAN,width=2)
        z = 10*sin(radians(min(89,s.tilt+s.vertical/2)))
        r = 10*cos(radians(min(89,s.tilt+s.vertical/2)))
        line([p(0,0),*arc(r,left,right,z,22),p(0,0)],"#2a878d",dash=(4,4))
        for angle in (left,right):
            line([p(*polar(angle,10)),p(*polar(angle,r,z))],"#29747d")
        for i in sim.indices:
            x,y = p(*polar(a,i*.0125))
            self.create_polygon(x-4,y,x,y-4,x+4,y,x,y+4,fill=ORANGE)
        if tracks:
            for k,(pos,v,last,count) in sim.tracks.items():
                if count<3:
                    continue
                pos += v*(sim.t-last)
                x,y = p(pos.real,pos.imag)
                self.create_rectangle(x-6,y-6,x+6,y+6,outline="#ce9fff")
                label(x+9,y+9,f"K{k}","#ce9fff","nw")
        for size,color in [(13,"#226672"),(8,"#39a5a9"),(4,CYAN)]:
            dot(*p(0,0),size,color,CYAN if size==4 else "")
        line([p(0,0),p(0,0,-height)],CYAN,dash=(2,4))
        self.create_polygon(*[p(*polar(s.course+angle,length)) for angle,length in
            [(0,.55),(135,.48),(180,.2),(225,.48)]],fill=CYAN)
        label(16,38,f"OWN AIRCRAFT   {height:.2f} km   {s.flight_speed:g} m/s   {s.course:03.0f}°",TEXT,"nw")
        self.spots.clear()
        if truth:
            for obj in s.targets:
                x,y,z = s.relative(obj,sim.t)
                u,v = self.spots[obj.name] = p(x,y,z)
                if not (-20<u<w+20 and -20<v<h+20):
                    continue
                color = CYAN if obj.name==selected else TEXT
                line([p(x,y),(u,v)],"#638495",dash=(3,3))
                dot(*p(x,y),3,"#769cb0")
                line([p(*s.relative(obj,max(0,sim.t-i))) for i in range(13)],"#67939f",width=2)
                if obj.name==selected:
                    dot(u,v,14,CYAN)
                def wing(deg,length):
                    dx,dy,_ = polar(obj.heading+deg,length)
                    return p(x+dx,y+dy,z)
                self.create_polygon(wing(0,.36),wing(147,.29),wing(180,.12),wing(213,.29),fill=color)
                side = 1 if u<w-110 else -1
                anchor = "w" if side>0 else "e"
                label(u+side*18,v-9,obj.name,color,anchor,("Consolas",11,"bold"))
                label(u+side*18,v+9,"%.2f km"%s.measure(obj,sim.t)[0],MUTED,anchor)
        label(16,16,"AZ  %05.1f°"%a,CYAN,"nw")
        label(w-16,16,"10 km  /  %.0f° EL"%self.cam.pitch,MUTED,"ne")
        label(16,h-14,"Drag to orbit    Wheel to zoom    Click to edit",MUTED,"sw")


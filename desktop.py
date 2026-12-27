import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import time
import csv
from pathlib import Path
import numpy as np
from radar import airborne_scene, Scenario, Target, Simulation, DT, BINS, DR, FS
from scene import World, INK, TEXT, MUTED, CYAN, ORANGE, MONO

PANEL = "#101e2e"
BORDER = "#24364a"
ACTIVE = "#16444e"
FONT = ("Segoe UI",10)
BOLD = ("Segoe UI",10,"bold")
FIELDS = {
    "Waveform":[("width","Pulse width · µs",.5,10,.5),("bandwidth","Bandwidth · MHz",1,10,.5),
        ("prf","PRF · Hz",2000,12000,500),("carrier","Carrier · GHz",1,15,.5)],
    "Radar":[("flight_height","Aircraft altitude · km",.01,12,.01),("flight_speed","Aircraft speed · m/s",0,300,1),("course","Flight heading · °",0,359,1),("rpm","Scan rate · rpm",1,20,1),("beam","Azimuth width · °",5,90,1),
        ("tilt","Elevation · °",-80,80,1),("vertical","Elevation width · °",5,60,1),
        ("power","Transmit power · W",10,5000,10),("gain","Gain · dBi",5,45,1),
        ("loss","System loss · dB",0,30,1)],
    "Targets":[("east","Initial east · km",-10,10,.1),("north","Initial north · km",-10,10,.1),
        ("altitude","Altitude · km",0,6,.1),("speed","Speed · m/s",0,400,1),
        ("heading","Heading · °",0,359,1),("rcs","Cross section · m²",.1,50,.1)],
    "Scene":[("noise","Noise · dBm",-140,-50,1),("clutter","Clutter · dBm",-160,-50,1),
        ("threshold","Threshold · dBm",-145,-40,1),("margin","Adaptive margin · dB",2,40,1),
        ("seed","Random seed",0,9999,1)]
}


def validate(s):
    if s.waveform not in ("LFM chirp","Rectangular") or type(s.seed)!=int:
        raise ValueError("Invalid waveform or seed")
    if type(s.adaptive)!=bool or type(s.terrain)!=bool:
        raise ValueError("Expected Boolean options")
    if len(s.targets)>24 or len(set(o.name for o in s.targets))!=len(s.targets):
        raise ValueError("Up to 24 uniquely named targets supported")
    for o in s.targets:
        if not (isinstance(o.name,str) and o.name.startswith("T") and o.name[1:].isdigit() and len(o.name)<=5):
            raise ValueError("Use target IDs such as T01")
    for tab,fields in FIELDS.items():
        for obj in (s.targets if tab=="Targets" else [s]):
            for key,title,low,high,_ in fields:
                val = getattr(obj,key)
                if type(val) not in (int,float) or not low<=val<=high:
                    raise ValueError(f"{title} must be between {low} and {high}")


def frame(parent,bg=PANEL,**kw):
    return tk.Frame(parent,bg=bg,**kw)


def row(parent,pad=0):
    f = frame(parent,parent["bg"])
    f.pack(fill="x",pady=pad)
    return f


def label(parent,text,color=TEXT,font=FONT,**kw):
    return tk.Label(parent,text=text,bg=parent["bg"],fg=color,font=font,bd=0,**kw)


def btn(parent,text,cmd,on=False):
    return tk.Button(parent,text=text,command=cmd,bg=ACTIVE if on else BORDER,
        fg=CYAN if on else TEXT,activebackground="#255662",activeforeground="white",
        relief="flat",bd=0,cursor="hand2",padx=10,pady=5,font=FONT)


def toggle(parent,text,var,cmd=None):
    b = tk.Checkbutton(parent,text=text,variable=var,command=cmd,bg=parent["bg"],fg=TEXT,
        activebackground=parent["bg"],activeforeground=CYAN,selectcolor=ACTIVE,
        font=FONT,bd=0,highlightthickness=0,cursor="hand2")
    b.pack(side="left",padx=3)
    return b


class App:
    def __init__(self,root):
        self.root = root
        root.title("EchoLab   /   Radar Sandbox   /   Airborne 6.0")
        root.geometry("%dx%d"%(min(1460,root.winfo_screenwidth()-50),min(940,root.winfo_screenheight()-90)))
        root.minsize(990,620)
        root.configure(bg=BORDER)
        self.s = airborne_scene()
        self.sim = Simulation(self.s)
        self.running = True
        self.tab = "Waveform"
        self.selected = "T02"
        self.truth = tk.BooleanVar(value=True)
        self.tracks = tk.BooleanVar(value=False)
        self.speed = 1
        self.plot = "Range"
        self.last_plot = None
        header = frame(root,PANEL,padx=16,pady=11)
        header.pack(fill="x")
        logo = tk.Canvas(header,width=36,height=36,bg=PANEL,highlightthickness=0)
        logo.pack(side="left")
        for r in (5,11,16):
            logo.create_oval(18-r,18-r,18+r,18+r,outline=CYAN)
        logo.create_line(18,18,31,5,fill=CYAN,width=2)
        logo.create_oval(9,20,13,24,fill=CYAN)
        label(header,"EchoLab",TEXT,("Segoe UI",16,"bold")).pack(side="left",padx=9)
        label(header,"AIRBORNE  6.0",MUTED,MONO).pack(side="left")
        for title,cmd in [("Export",self.export),("Save",self.save),("Open",self.load),("Restart",self.restart)]:
            btn(header,title,cmd).pack(side="right",padx=3)
        btn(header,"Step",self.step).pack(side="right",padx=3)
        self.runbtn = btn(header,"Ⅱ  Pause",self.pause,True)
        self.runbtn.pack(side="right",padx=3)
        self.rate = btn(header,"1×",self.change_rate)
        self.rate.pack(side="right",padx=3)
        self.clock = label(header,"",CYAN,("Consolas",12))
        self.clock.pack(side="right",padx=12)
        panel = frame(root,width=360)
        panel.pack(side="right",fill="y",pady=(1,0))
        panel.pack_propagate(False)
        title = frame(panel,padx=14,pady=11)
        title.pack(fill="x")
        label(title,"Configuration",TEXT,("Segoe UI",13,"bold")).pack(side="left")
        btn(title,"Defaults",self.defaults).pack(side="right")
        self.tabs = {}
        for tab in FIELDS:
            b = btn(panel,tab,lambda t=tab:self.configure(t))
            self.tabs[tab] = b
        bar = row(panel)
        for b in self.tabs.values():
            b.pack(in_=bar,side="left",fill="x",expand=True,padx=1)
        scroll = ttk.Scrollbar(panel)
        scroll.pack(side="right",fill="y")
        self.canvas = tk.Canvas(panel,bg=PANEL,highlightthickness=0,yscrollcommand=scroll.set)
        scroll.config(command=self.canvas.yview)
        self.canvas.pack(fill="both",expand=True)
        self.controls = frame(self.canvas,padx=15,pady=12)
        window = self.canvas.create_window(0,0,anchor="nw",window=self.controls)
        self.canvas.bind("<Configure>",lambda e:self.canvas.itemconfigure(window,width=e.width))
        self.controls.bind("<Configure>",lambda e:self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        root.bind_all("<MouseWheel>",self.scroll)
        left = frame(root,INK)
        left.pack(fill="both",expand=True,padx=(0,1),pady=(1,0))
        top = frame(left,INK,padx=13,pady=9)
        top.pack(fill="x")
        label(top,"Airborne view",TEXT,("Segoe UI",12,"bold")).pack(side="left",padx=(0,12))
        toggle(top,"Truth",self.truth)
        toggle(top,"Tracks",self.tracks)
        label(top,"◆ Returns",ORANGE).pack(side="left",padx=5)
        btn(top,"Top",lambda:self.world.view(True)).pack(side="right")
        btn(top,"3D",lambda:self.world.view()).pack(side="right",padx=4)
        self.world = World(left,self.select)
        self.world.pack(fill="both",expand=True)
        self.world.config(height=100)
        self.stats = label(left,"",MUTED,MONO)
        self.stats.pack(pady=6)
        self.plots = {}
        bar = frame(left,PANEL,padx=10,pady=7)
        bar.pack(fill="x")
        for name in ("Range","Range–Doppler","I/Q"):
            b = btn(bar,name,lambda n=name:self.set_plot(n),name==self.plot)
            b.pack(side="left",padx=2)
            self.plots[name] = b
        self.legend = label(bar,"",MUTED,MONO)
        self.legend.pack(side="right")
        self.graph = tk.Canvas(left,bg=PANEL,highlightthickness=0,height=166,width=200)
        self.graph.pack(fill="x")
        self.graph.bind("<Motion>",self.inspect)
        self.cursor = None
        self.graph.bind("<Leave>",self.leave)
        self.configure(self.tab)
        self.last = time.perf_counter()
        self.elapsed = 0
        self.refresh()

    def scroll(self,e):
        if str(e.widget).startswith(str(self.canvas)) and self.controls.winfo_height()>self.canvas.winfo_height():
            self.canvas.yview_scroll(-int(e.delta/120),"units")

    def select(self,name):
        self.selected = name
        self.configure("Targets")

    def configure(self,tab):
        self.tab = tab
        for k,b in self.tabs.items():
            b.config(bg=ACTIVE if k==tab else BORDER,fg=CYAN if k==tab else TEXT)
        c = self.controls
        for widget in c.winfo_children():
            widget.destroy()
        self.canvas.yview_moveto(0)
        obj = self.s
        self.details = None
        if tab=="Targets":
            bar = row(c,4)
            btn(bar,"+ Add",self.add,True).pack(side="left")
            if self.s.targets:
                btn(bar,"Remove",self.remove).pack(side="right")
                obj = next((o for o in self.s.targets if o.name==self.selected),self.s.targets[0])
                self.selected = obj.name
                choices = ttk.Combobox(bar,values=[o.name for o in self.s.targets],width=8,state="readonly")
                choices.set(self.selected)
                choices.pack(side="left",padx=10)
                choices.bind("<<ComboboxSelected>>",lambda e:self.select(choices.get()))
            else:
                label(c,"Add a target to begin.",MUTED).pack(pady=20)
                return
            self.details = label(c,"",CYAN,MONO)
            self.details.pack(anchor="w",pady=6)
        if tab=="Waveform":
            bar = row(c,4)
            for style in ("LFM chirp","Rectangular"):
                btn(bar,style,lambda x=style:self.option("waveform",x),style==obj.waveform).pack(side="left",expand=True,fill="x",padx=1)
            self.wave = tk.Canvas(c,bg=INK,highlightthickness=0,height=82,width=270)
            self.wave.pack(fill="x",pady=8)
            self.wave.bind("<Configure>",lambda e:self.preview())
        if tab=="Scene":
            self.adapt = tk.BooleanVar(value=obj.adaptive)
            self.mask = tk.BooleanVar(value=obj.terrain)
            toggle(row(c,4),"Adaptive threshold (CA-CFAR)",self.adapt,lambda:self.option("adaptive",self.adapt.get()))
            toggle(row(c,4),"Ridge at 4 km east · 850 m",self.mask,lambda:self.option("terrain",self.mask.get()))
        for key,title,lo,hi,step in FIELDS[tab]:
            if (key=="bandwidth" and obj.waveform=="Rectangular") or (key=="threshold" and obj.adaptive) or (key=="margin" and not obj.adaptive):
                continue
            bar = row(c,2)
            label(bar,title).pack(side="left")
            value = label(bar,f"{getattr(obj,key):g}",CYAN,("Consolas",11))
            value.pack(side="right")
            slide = tk.Scale(c,from_=lo,to=hi,resolution=step,orient="horizontal",showvalue=False,
                bg=PANEL,troughcolor="#284158",activebackground=CYAN,highlightthickness=0,bd=0,
                sliderrelief="flat",sliderlength=17,width=12)
            slide.set(getattr(obj,key))
            slide.config(bg="#468e99",command=lambda x,k=key,v=value,o=obj:self.setval(o,k,x,v))
            slide.pack(fill="x",pady=(3,9))
        self.info = label(c,"",MUTED,FONT,justify="left",wraplength=295)
        self.info.pack(anchor="w",pady=10)
        self.preview()

    def preview(self):
        s = self.s
        if self.tab=="Waveform":
            c = self.wave
            w = max(c.winfo_width(),270)
            c.delete("all")
            c.create_line(0,42,w,42,fill=BORDER)
            u = np.linspace(-.5,.5,600)
            phase = np.pi*s.width*s.bandwidth*u**2 if s.waveform=="LFM chirp" else 0*u
            c.create_line(*zip(np.linspace(12,w-12,len(u)),43-24*np.cos(phase)),fill=CYAN,width=2)
            c.create_text(7,3,anchor="nw",text="TX  /  I",font=MONO,fill=MUTED)
            self.info.config(text=f"Nominal resolution     {s.resolution:g} m\nUnambiguous range     {150000/s.prf:.2f} km\nVelocity interval     ±{s.vmax:.1f} m/s\nDoppler bin     {s.vmax/16:.2f} m/s\n\n12 MS/s   ·   32 pulses per dwell\nPositive velocity means approaching. Faster targets wrap into this interval.")
        elif self.tab=="Radar":
            self.info.config(text=f"One rotation every {60/s.rpm:.1f} seconds.\n\nAntenna gain applies on transmit and receive. The dashed outline shows the upper edge of the beam.")
        elif self.tab=="Scene":
            self.info.config(text="Fixed terrain has relative Doppler because the aircraft moves. Noise varies each dwell. Adaptive mode uses 32 nearby reference cells.\n\nRestart repeats the current seed.")
        elif self.s.targets:
            self.info.config(text="Coordinates refer to time zero. Heading increases clockwise from north. Restart to return to initial positions.")

    def setval(self,o,key,x,v):
        val = int(x) if key=="seed" else float(x)
        if getattr(o,key)==val:
            return
        setattr(o,key,val)
        v.config(text=f"{val:g}")
        self.preview()
        self.recompute()

    def option(self,key,val):
        setattr(self.s,key,val)
        self.recompute()
        self.configure(self.tab)

    def add(self):
        if len(self.s.targets)>=24:
            return messagebox.showinfo("Target limit","Maximum 24 targets.")
        name = next(f"T{i:02}" for i in range(1,26) if f"T{i:02}" not in self.sim.state)
        self.s.targets.append(Target(name,0,5,1,0,90,5))
        self.recompute()
        self.select(name)

    def remove(self):
        self.s.targets = [o for o in self.s.targets if o.name!=self.selected]
        self.recompute()
        self.select(None)

    def recompute(self):
        self.sim = Simulation(self.s,self.sim.tick)
        self.world.key = self.last_plot = None

    def restart(self):
        self.sim = Simulation(self.s)
        self.elapsed = 0
        self.world.key = self.last_plot = None

    def defaults(self):
        self.s = airborne_scene()
        self.selected = "T02"
        self.restart()
        self.configure(self.tab)

    def change_rate(self):
        self.speed = {1:2,2:4,4:.5,.5:1}[self.speed]
        self.rate.config(text=f"{self.speed:g}×")

    def step(self):
        if self.running:
            self.pause()
        self.elapsed = 0
        self.sim.step()

    def pause(self):
        self.running = not self.running
        self.runbtn.config(text="Ⅱ  Pause" if self.running else "▶  Run")

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("Scenario","*.json")])
        if path:
            try:
                Path(path).write_text(self.s.dump(),encoding="utf8")
            except OSError as e:
                messagebox.showerror("Save failed",str(e))

    def load(self):
        path = filedialog.askopenfilename(initialdir=str(Path(__file__).parent/"examples"),filetypes=[("Scenario","*.json")])
        if path:
            try:
                s = Scenario.load(Path(path).read_text(encoding="utf8"))
                validate(s)
            except (OSError,ValueError,KeyError,TypeError,OverflowError) as e:
                return messagebox.showerror("Invalid scenario",str(e))
            self.s = s
            self.restart()
            self.configure(self.tab)

    def export(self):
        if self.running:
            self.pause()
        history = messagebox.askyesnocancel("Export CSV","Yes   •   Detection history\nNo    •   Current range profile")
        if history is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("Measurements","*.csv")])
        if path:
            try:
                with open(path,"w",newline="") as f:
                    out = csv.writer(f)
                    m = self.sim
                    if history:
                        out.writerow("seconds azimuth_deg range_km approach_mps power_dbm limit_dbm truth track".split())
                        out.writerows(m.history)
                    else:
                        out.writerow("seconds azimuth_deg range_km power_dbm limit_dbm".split())
                        out.writerows((m.t,m.az,i*DR,m.profile[i],m.limit[i]) for i in range(BINS))
            except OSError as e:
                messagebox.showerror("Export failed",str(e))


    def set_plot(self,name):
        self.plot = name
        for k,b in self.plots.items():
            b.config(bg=ACTIVE if k==name else BORDER,fg=CYAN if k==name else TEXT)

    def draw_plot(self):
        c,m = self.graph,self.sim
        w,h = c.winfo_width()-76,c.winfo_height()-40
        key = (w,h,m.tick,self.plot)
        if w<10 or h<10 or self.last_plot==key:
            return
        self.last_plot = key
        c.delete("all")
        l,t = 54,13
        if self.plot=="Range–Doppler":
            self.legend.config(text="m/s   ·   −130 to −70 dBm")
            rgb = np.array([[9,22,37],[18,61,89],[21,146,152],[98,234,195],[255,179,90]])
            levels = np.clip((m.rd[::-1]+130)/15,0,4)
            colors = np.stack([np.interp(levels,np.arange(5),x) for x in rgb.T],axis=-1).astype("uint8")
            pixels = colors[np.arange(h)*32//h][:,np.arange(w)*BINS//w]
            self.photo = tk.PhotoImage(data=f"P6 {w} {h} 255\n".encode()+pixels.tobytes(),format="PPM")
            c.create_image(l,t,image=self.photo,anchor="nw")
            for i in (0,8,16,24,31):
                c.create_text(l-6,t+(i+.5)*h/32,text=f"{(15-i)*self.s.vmax/16:.0f}",fill=MUTED,font=MONO,anchor="e")
        else:
            if self.plot=="Range":
                self.legend.config(text="dBm   ·   Amber threshold")
                lines = [(m.profile,CYAN),(m.limit,ORANGE)]
                low,high = -140, -40
                high = max(high,np.ceil(m.profile.max()/20)*20)
                low = min(low,np.floor(m.limit.min()/20)*20)
            else:
                self.legend.config(text="Pulse 1   ·   I teal / Q amber")
                z = m.raw[0,:BINS]
                z = z/max(abs(z).max(),1e-20)
                lines = [(z.real,CYAN),(z.imag,ORANGE)]
                low,high = -1,1
            for i in range(5):
                y = t+h*i/4
                c.create_line(l,y,l+w,y,fill=BORDER)
                c.create_text(l-6,y,text=f"{high-(high-low)*i/4:g}",fill=MUTED,font=MONO,anchor="e")
            def ymap(values):
                return t+h*np.clip((high-values)/(high-low),0,1)
            for values,color in lines:
                c.create_line(*zip(l+np.arange(BINS)*w/BINS,ymap(values)),fill=color,width=1.4)
            if self.plot=="Range":
                for i in m.indices:
                    x,y = l+i*w/BINS,ymap(m.profile[i])
                    c.create_oval(x-3,y-3,x+3,y+3,fill=ORANGE,outline="")
        for i in range(6):
            c.create_text(l+w*i/5,t+h+13,text=f"{i*2} km",fill=MUTED,font=MONO)

        if self.cursor:
            self.inspect(self.cursor)

    def leave(self,e):
        self.cursor = None
        self.graph.delete("readout")

    def inspect(self,e):
        self.cursor = e
        c,m = self.graph,self.sim
        c.delete("readout")
        w,h = c.winfo_width()-76,c.winfo_height()-40
        if not (54<=e.x<54+w and 13<=e.y<13+h):
            return
        i = int((e.x-54)*BINS/w)
        j = 31-int((e.y-13)*32/h)
        text = f"{i*DR:.3f} km   "
        if self.plot=="Range":
            text += f"{m.profile[i]:.1f} dBm"
        elif self.plot=="Range–Doppler":
            text += f"{(j-16)*self.s.vmax/16:.1f} m/s   {m.rd[j,i]:.1f} dBm"
        else:
            text += f"{m.raw[0,i]:.2e}"
        c.create_text(60,16,text=text,anchor="nw",font=MONO,fill="white",tags="readout")

    def refresh(self):
        now = time.perf_counter()
        if self.running:
            self.elapsed += min(.25,now-self.last)*self.speed
            while self.elapsed>=DT:
                self.sim.step()
                self.elapsed -= DT
        self.last = now
        m = self.sim
        self.clock.config(text=f"{int(m.t//60):02}:{m.t%60:04.1f}")
        self.world.draw(m,self.selected,self.truth.get(),self.tracks.get())
        self.draw_plot()
        if self.details:
            o = next(o for o in self.s.targets if o.name==self.selected)
            r,a,e,v = self.s.measure(o,m.t)
            self.details.config(text=f"{m.state[o.name]}   {r:.2f} km   {-v:+.1f} m/s")
        rmse = f"{1000*(m.error/m.hits)**.5:.0f} m" if m.hits else "—"
        cont = f"{m.same/m.links:.0%}" if m.links else "—"
        self.stats.config(text=f"Hits {m.hits}/{m.opportunities}    False {m.false}    RMS {rmse}    Same track {cont}")
        self.root.after(24,self.refresh)


if __name__=="__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()






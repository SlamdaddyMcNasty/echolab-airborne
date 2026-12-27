import unittest
import tkinter as tk
from desktop import App, validate
from radar import airborne_scene


class DesktopTest(unittest.TestCase):
    def test_controls(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        errors = []
        root.report_callback_exception = lambda *args: errors.append(args)
        root.geometry("1200x780+6000+6000")
        app = App(root)
        app.pause()
        root.update()
        app.world.draw(app.sim,app.selected,True,True)
        self.assertGreater(len(app.world.find_all()),200)
        for tab in app.tabs:
            app.configure(tab)
            root.update()
            self.assertGreater(app.world.winfo_height(),200)
            self.assertGreater(app.graph.winfo_height(),120)
            scale = next(w for w in app.controls.winfo_children() if isinstance(w,tk.Scale))
            scale.set(scale.get()+float(scale["resolution"]))
            root.update()
        app.option("adaptive",True)
        app.add()
        self.assertEqual(len(app.s.targets),5)
        app.remove()
        app.restart()
        app.step()
        self.assertEqual(app.sim.tick,1)
        validate(app.s)
        for plot in app.plots:
            app.set_plot(plot)
            app.draw_plot()
            root.update()
            self.assertGreater(len(app.graph.find_all()),6)
        app.defaults()
        self.assertEqual(app.s,airborne_scene())
        self.assertEqual(errors,[])




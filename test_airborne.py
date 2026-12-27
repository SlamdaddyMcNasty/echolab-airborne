import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from academy import QApplication,Academy,Qt,sys
from course import LESSONS
from flight_lessons import SCRIPTS,explain
from labs import experiment
from radar import airborne_scene,Scenario,Target,Simulation
from desktop import validate
from math import isclose


class Airborne(unittest.TestCase):
    def test_step_focus(self):
        app=QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory(dir='.') as tmp:
            w=Academy(tmp)
            w.setAttribute(Qt.WA_DontShowOnScreen)
            w.show()
            w.intro.auto.setChecked(False)
            for index,lesson in enumerate(LESSONS):
                w.list.setCurrentRow(index)
                w.enter_experiment()
                original=w.values.copy()
                for step in range(len(lesson['steps'])):
                    w.step=step
                    w.guide_text()
                    self.assertTrue(w.focus_keys,lesson['title'])
                    self.assertTrue(w.focus_note.text())
                    self.assertEqual(w.values,original)
                    self.assertEqual(set(w.fields),set(original))
                    for k,widget in w.fields.items():
                        self.assertTrue(widget.isVisible(),(lesson['title'],step,k))
                        self.assertEqual(widget.parent() is w.focus_panel,k in w.focus_keys)
                    for i,k in enumerate(w.focus_keys):
                        self.assertEqual(w.focus_layout.itemAt(i+1).widget(),w.fields[k])
                app.processEvents()
            w.list.setCurrentRow(1)
            w.spins['azimuth'].setValue(90)
            w.advance()
            w.advance()
            self.assertEqual(w.focus_keys,('azimuth','speed_est'))
            w.workspace('Laboratory')
            self.assertFalse(w.focus_panel.isVisible())
            w.workspace('Learn')
            w.back()
            self.assertEqual(w.focus_keys,('azimuth',))
            self.assertEqual(w.values['azimuth'],90)
            w.db.close()
            w.close()

    def test_geometry(self):
        s=airborne_scene()
        point=Target('T01',3,0,0,0,0,1)
        self.assertAlmostEqual(s.measure(point,0)[0],10**.5)
        self.assertAlmostEqual(s.measure(point,0)[3],-300/10**.5)
        self.assertAlmostEqual(s.measure(point,30)[3],0,places=8)
        self.assertGreater(s.measure(point,40)[3],0)
        point.speed=100
        point.heading=90
        self.assertAlmostEqual(s.measure(point,60)[3],0)

    def test_flight_correction(self):
        c=next(c for c in LESSONS if c['lab']=='ownship')
        r,fig=experiment('ownship',c['start'])
        self.assertIn('+75.00 m/s',r)
        self.assertTrue(isclose(fig[1][4][0][2][30],0))
        r,fig=experiment('ownship',{**c['start'],'speed_est':90})
        self.assertIn('Corrected +7.50',r)

    def test_airborne_examples(self):
        for path in Path('examples').glob('*.json'):
            scene=Scenario.load(path.read_text())
            validate(scene)
            self.assertGreater(scene.flight_height,0)
            Simulation(scene)

    def test_briefings(self):
        self.assertEqual(set(SCRIPTS),{c['title'] for c in LESSONS})
        app=QApplication.instance() or QApplication([])
        errors=[]
        with tempfile.TemporaryDirectory(dir='.') as tmp, patch.object(sys,'excepthook',lambda t,e,tb:errors.append(str(e))):
            w=Academy(tmp)
            w.setAttribute(Qt.WA_DontShowOnScreen)
            w.show()
            for i,c in enumerate(LESSONS):
                w.list.setCurrentRow(i)
                self.assertTrue(w.intro.isVisible())
                w.intro.stop()
                for j,t in enumerate((2,14,29)):
                    w.intro.seek(t)
                    self.assertEqual(w.intro.beat,j)
                    self.assertIn(SCRIPTS[c['title']][j+1][:20],w.intro.description.toPlainText())
                    self.assertFalse(w.intro.world.grab().isNull())
                self.assertIn('Current reading',explain(c,w.values,w.result))
                w.intro.seek(w.intro.duration)
                self.assertIn('complete',w.intro.prompt.text())
                self.assertEqual(w.intro.go.nudge.state().name,'Running')
                self.assertTrue(w.intro.go.isVisible())
                w.intro.go.grab()
                w.intro.go.click()
                self.assertEqual(w.intro.go.nudge.state().name,'Stopped')
                self.assertTrue(w.charts.isVisible())
                self.assertEqual(sum(x.isVisible() for x in w.graphs),len(experiment(c['lab'],c['start'])[1]))
            w.show_intro()
            w.intro.seek(36)
            w.intro.toggle()
            self.assertEqual(w.intro.prompt.text(),'Next step')
            self.assertEqual(w.intro.go.nudge.state().name,'Stopped')
            w.intro.go.click()
            self.assertTrue(w.charts.isVisible())
            w.show_intro()
            w.intro.auto.setChecked(False)
            w.list.setCurrentRow(0)
            self.assertFalse(w.intro.isVisible())
            w.db.close()
            w.close()
            self.assertEqual(errors,[])


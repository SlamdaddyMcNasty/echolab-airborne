import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
import numpy as np
from academy import Academy, QApplication, Qt, QTimer, LESSONS, sys
from briefs import BRIEFS,AFTER
from advanced import aperture,auto_map,virtual_cube
from labs import experiment,defaults
from studio import formulas
from radar import Scenario,lab_scene
from recordings import read_trace,DEFAULT_TRACE

class Teaching(unittest.TestCase):
    def test_interventions(self):
        self.assertEqual(set(AFTER),set(BRIEFS))
        for c in LESSONS:
            if 'story' not in c:continue
            base=c['start']
            altered={**base,**c['story']['change']}
            self.assertEqual(set(base),set(altered))
            self.assertGreater(len(c['story']['method']),80)
            self.assertNotEqual(experiment(c['lab'],base)[0],experiment(c['lab'],altered)[0],c['title'])

    def test_automotive(self):
        settings={**defaults('auto'),'f':77,'B':600,'v':7,'gap':0,'second':-4,'snr':15}
        x,y,z=auto_map(settings)
        profile=z[:,np.argmin(abs(x-16))]
        for speed in (7,-4):
            self.assertGreater(profile[np.argmin(abs(y-speed))],.5)

    def test_coupled(self):
        c=next(l for l in LESSONS if l['title']=='Altitude during descent')
        result,charts=experiment('mission',{**c['start'],'sweep':5})
        self.assertIn('115.20 m',result)
        self.assertIn('120.00 m',result)
        self.assertLess(charts[-1][-1][0][1][0],115.2)

    def test_imaging(self):
        x,y,z,raw=aperture({**defaults('sar'),'gap':1,'B':300})
        self.assertAlmostEqual(abs(x[np.argmax(z[32])]),.5,delta=.08)
        self.assertGreater(z[32].max(),raw.max())
        self.assertEqual(virtual_cube(defaults('volume')).shape,(8,16,64))

    def test_record(self):
        self.assertGreater(len(DEFAULT_TRACE),20)
        with TemporaryDirectory(dir='.') as tmp:
            bad=Path(tmp)/'bad.csv'
            bad.write_text('time_s,true_range_km,measured_range_km,speed_mps\n0,1,1,2\n1,1,nan,2')
            with self.assertRaises(ValueError):read_trace(bad)

    def test_equations(self):
        for c in LESSONS:
            for name,units,keys,fn,_ in formulas(c['start']):
                self.assertTrue(np.isfinite(fn(*(c['start'][k] for k in keys))))

    def test_ui(self):
        app=QApplication.instance() or QApplication([])
        with TemporaryDirectory(dir='.') as folder:
            w=Academy(folder)
            w.setAttribute(Qt.WA_DontShowOnScreen)
            w.show()
            errors=[]
            with patch.object(sys,'excepthook',lambda t,e,tb:errors.append(str(e))):
                for i,c in enumerate(w.course):
                    w.list.setCurrentRow(i)
                    if 'story' in c:
                        w.intervention()
                        app.processEvents()
                        self.assertIn(AFTER[c['title']][:30],w.read.toPlainText())
                        w.undo(False)
                        self.assertEqual(w.values,c['start'])
                    if c['lab']=='chain':
                        args=[]
                        w.start_link(args)
                        p=Path(args[-1])
                        s=Scenario.load(p.read_text())
                        s.power=50
                        p.with_suffix('.returned').write_text(s.dump())
                        w.receive()
                        self.assertEqual(lab_scene(w.values).power,50)
                w.theme()
                w.bookmark()
                w.section.setCurrentIndex(5)
                self.assertEqual(sum(not w.list.item(i).isHidden() for i in range(w.list.count())),1)
                for dialog in (w.equations,w.read_case):
                    QTimer.singleShot(75,lambda:app.activeModalWidget().accept())
                    dialog()
                w.db.close()
                w.close()
            self.assertFalse(errors,errors)


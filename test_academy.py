import unittest
import tempfile
from unittest.mock import patch
import zipfile
from academy import *
from labs import amb,folded,tracker,wave,WAVES


class Experiments(unittest.TestCase):
    def test_course(self):
        self.assertEqual(len({c['title'] for c in LESSONS}),len(LESSONS))
        for c in LESSONS:
            self.assertEqual(set(c['start']),set(defaults(c['lab'])))
            for k,v in c['start'].items():
                if len(P[k])==3:self.assertIn(v,P[k][1])
                else:self.assertTrue(P[k][1]<=v<=P[k][2],(c['title'],k,v))
            result,plots=experiment(c['lab'],c['start'])
            self.assertTrue(result and plots)

    def test_all_settings(self):
        for lab in FIELDS:
            d=defaults(lab)
            for k in d:
                for val in (P[k][1] if len(P[k])==3 else P[k][1:3]):
                    with self.subTest(lab=lab,k=k,v=val):
                        result,plots=experiment(lab,{**d,k:val})
                        self.assertTrue(plots)
                        for typ,_,_,_,values in plots:
                            if typ=='line':
                                for name,x,y in values:
                                    self.assertEqual(len(x),len(y))
                                    self.assertTrue(np.isfinite(y).all())

    def test_ambiguity(self):
        self.assertEqual(folded(18,80,10,3),(15,250,3,80))
        self.assertAlmostEqual(folded(18,80,2,3)[3],-20)
        for name in WAVES:
            z=amb(wave(name,np.arange(256)/256,12))
            self.assertAlmostEqual(z[32,255],1)
            self.assertLessEqual(z.max(),1+1e-12)
            np.testing.assert_allclose(z,z[::-1,::-1],atol=1e-10)

    def test_monte_carlo(self):
        result,_=experiment('roc',{**defaults('roc'),'trials':50000})
        p=float(result.split('Pfa ')[1].split()[0])
        self.assertLess(abs(p-np.exp(-4)),.003)

    def test_tracking(self):
        a,b,c,p=tracker({**defaults('track'),'turn':0})
        self.assertTrue(np.linalg.eigvalsh(p).min()>0)
        self.assertLess(np.mean((a-c)**2),np.mean((a-b)**2))


class Desktop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
        cls.app.setStyleSheet(CSS)

    def test_walkthrough(self):
        with tempfile.TemporaryDirectory(dir='.') as tmp:
            window=Academy(tmp)
            window.setAttribute(Qt.WA_DontShowOnScreen)
            window.show()
            errors=[]
            with patch.object(sys,'excepthook',lambda t,e,tb:errors.append(str(e))):
                for i,c in enumerate(window.course):
                    window.list.setCurrentRow(i)
                    self.app.processEvents()
                    self.assertEqual(window.result,experiment(c['lab'],c['start'])[0])
                    window.level.setCurrentIndex(i%3)
                    for _ in c['steps']:window.advance()
                    window.grade(c['wrong'])
                    self.assertFalse(window.passed)
                    window.grade(c['correct'])
                    self.assertTrue(window.passed)
                window.list.setCurrentRow(0)
                window.spins['R'].setValue(9)
                window.notes.setText('Trial 1')
                window.save_run()
                window.spins['R'].setValue(18)
                window.save_run()
                def accept():
                    self.app.activeModalWidget().accept()
                for dialog in (window.notebook,window.help,window.reference,window.sweep,window.author):
                    QTimer.singleShot(100,accept)
                    dialog()
                path=str(Path(tmp)/'report.zip')
                with patch.object(QFileDialog,'getSaveFileName',return_value=(path,'')):
                    window.report()
                with zipfile.ZipFile(path) as z:
                    self.assertEqual(len(z.namelist()),3)
                    self.assertIn(b'Trial 1',z.read('Report.md'))
                window.db.close()
                window.close()
                again=Academy(tmp)
                self.assertEqual(again.progress.value(),len(LESSONS))
                again.db.close()
                again.close()
            self.assertFalse(errors,errors)


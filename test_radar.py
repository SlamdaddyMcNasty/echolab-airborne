import unittest
import numpy as np
from radar import (Scenario, Simulation, Target, limits, peaks, received, obscured,
                   process, kernel, DR, PULSES, BINS)
from scene import Camera
from desktop import validate


class RadarTests(unittest.TestCase):
    def test_camera(self):
        c = Camera()
        c.pitch = 90
        p = c.project(920,1000)
        self.assertAlmostEqual(np.linalg.norm(np.subtract(p(3,4),p(0,0))),200)
        c.orbit(15,-25)
        self.assertLess(c.project(920,1000)(0,0,1)[1],p(0,0)[1])

    def test_motion(self):
        t = Target("T01",0,0,0,100,90,1)
        np.testing.assert_allclose(t.position(10),(1,0,0),atol=1e-12)

    def test_resolution(self):
        s = Scenario(bandwidth=3)
        self.assertEqual(s.resolution,2*Scenario(bandwidth=6).resolution)
        self.assertEqual(Scenario(waveform="Rectangular").resolution,300)

    def test_threshold(self):
        x = Simulation(Scenario()).profile
        self.assertTrue(set(peaks(x,limits(x,Scenario(threshold=-91)),2))
                        <= set(peaks(x,limits(x,Scenario(threshold=-107)),2)))
        np.testing.assert_allclose(limits(np.full(BINS,-100.),Scenario(adaptive=True)), -85)

    def test_replay(self):
        a = Simulation(Scenario(flight_height=1))
        s = Scenario.load(a.s.dump())
        validate(s)
        b = Simulation(s)
        for _ in range(10):
            a.step()
            b.step()
        self.assertEqual(a.history,b.history)
        np.testing.assert_array_equal(a.raw,b.raw)

    def test_link_budget(self):
        s = Scenario()
        self.assertAlmostEqual(received(s,1,1)-received(s,2,1),12.0412,places=4)
        self.assertAlmostEqual(received(s,1,10)-received(s,1,1),10)
        self.assertTrue(obscured(s,6,0,1))
        self.assertFalse(obscured(s,6,0,2))

    def test_tracking(self):
        m = Simulation(Scenario(noise=-140,clutter=-160,threshold=-93))
        for _ in range(4):
            m.step()
        self.assertTrue(any(track[3]>=3 for track in m.tracks.values()))
        m.s.targets.clear()
        m.s.rpm = 20
        for _ in range(51):
            m.step()
        self.assertFalse(m.tracks)

    def test_signed_delay_and_aliasing(self):
        s = Scenario()
        p,_,filt = kernel(s)
        for k in (-5,0,4,19):
            raw = np.zeros((PULSES,1024),complex)
            raw[:,250:250+len(p)] = np.exp(2j*np.pi*k*np.arange(PULSES)[:,None]/PULSES)*p
            rd = process(raw,filt)
            self.assertEqual(np.unravel_index(rd.argmax(),rd.shape),((16+k)%32,250))
            self.assertAlmostEqual(rd.max(),0,places=8)

    def test_two_returns(self):
        for style,expected in [("LFM chirp",2),("Rectangular",1)]:
            s = Scenario(waveform=style)
            p,_,filt = kernel(s)
            raw = np.zeros((PULSES,1024),complex)
            for i in (200,208):
                raw[:,i:i+len(p)] += p
            profile = process(raw,filt).max(axis=0)
            self.assertEqual(len(peaks(profile,np.full(BINS,-6),round(s.resolution/(DR*1000)))),expected)

    def test_end_to_end(self):
        s = Scenario(targets=[Target("T01",0,5,0,50,180,10)],beam=90,tilt=0,
                     noise=-140,clutter=-160,threshold=-99)
        m = Simulation(s)
        self.assertEqual(m.matched[400],"T01")
        self.assertAlmostEqual(m.history[0][3],50)
        self.assertAlmostEqual(m.profile[400],received(s,5,10)-24*(34/90)**2,places=2)



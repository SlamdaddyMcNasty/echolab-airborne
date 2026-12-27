"""Render the scenario text alongside the installed desktop guide."""
from pathlib import Path
from course import LESSONS
from briefs import AFTER
from labs import P,experiment

def publish():
    guide=["# EchoLab Airborne · 59 flight briefings"]
    for i,lesson in enumerate(LESSONS,1):
        template,scene,challenge,plots=lesson["flight"]
        guide.extend([f"## {i:02} · "+lesson["title"],"### Situation",scene,"### Challenge",challenge,"### Read the plots",plots])
    Path("BRIEFINGS.md").write_text("\n\n".join(guide),encoding="utf8")
    content=['# EchoLab Airborne · 20 worked cases',
             'For each problem, make a prediction before looking at the changed conditions. In the app select Scenarios, choose the named lesson, then use Try the change. Record evidence from both settings.']
    for lesson in LESSONS:
        if 'story' not in lesson:continue
        c=lesson['story']
        base=lesson['start']
        after={**base,**c['change']}
        key=lesson['lab']
        name=lesson['title']
        content+=['## '+name,'### What is happening?',c['scene'],'### Why is the measurement difficult?',c['challenge'],
             '### How the technique helps',c['method'],lesson['formula'],'### Read the starting experiment',c['observe'],
             '> '+experiment(key,base)[0],'### Predict the result',c['predict'],
             '\n'.join(f'- {P[k][0]}   {base[k]} → {v}' for k,v in c['change'].items()),
             '### Compare the evidence','> '+experiment(key,after)[0],AFTER[name],
             '### What could still go wrong?',c['limit'],'### Investigate',c['task']]
    Path('SCENARIOS.md').write_text('\n\n'.join(content),encoding='utf8')

if __name__=='__main__':publish()



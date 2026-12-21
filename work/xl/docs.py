from pathlib import Path
p=Path('outputs/Live')
def edit(n,a,b):
 f=p/n;t=f.read_text(encoding='utf-8-sig')
 if b not in t:f.write_text(t.replace(a,b+a,1),encoding='utf8')
edit('X-Touch.md','| PLAY | 94','| MARKER | 84 | Start Faded with its audio. The key lights during playback. |\n| NUDGE | 85 | Start WINSON – Save The World with its audio. The key lights during playback. |\n')
edit('Operator guide.md','## Aim the spots','''## Live control and timecode

[Stream Deck XL key guide](../Stream%20Deck%20XL/Guide.md) · [X-Touch photo manual](X-Touch.pdf)

Open **Scenes** to launch Faded or Save The World with audio. Both use the same four spots and four PARs. QLC+ takes over from the live mixer while the show runs. **Stop all** ends playback. **Go live** returns to the manual mix. Blackout leaves the soundtrack running. The Stream Deck Shows page and X-Touch MARKER and NUDGE keys use these same shows.

''')
edit('mix.py',"   self.act('stop');s['show']=x","   if x and x==s['show']:return\n")


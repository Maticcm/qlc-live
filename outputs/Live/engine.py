"""Busking layers for the QLC+ VC. No MIDI or transport I/O here."""
import math,json,time,random
from pathlib import Path
from statistics import median
from collections import deque
P=Path(__file__).parent
cfg=json.loads((P/'console.json').read_text())
defaults={int(k):v for k,v in cfg['defaults'].items()}
palette=[tuple(bytes.fromhex(c)) for c in cfg['colors']]
slots=json.loads((P/'playbacks.json').read_text())
# Spot / PAR colors, formation, motion, PAR rhythm, group levels,
# motion clock, travel, depth, fade. Keep a sustained lead above a quieter floor.
looks=[
 ('897aff','17309a',2,5,0,42,38,1,39,26,84), # Atmosphere, 16-beat breath
 ('ffdab1','5437ac',4,0,6,63,38,2,34,32,55), # Vocal, a fixed focal point
 ('58c8ff','2046cb',2,10,2,53,43,2,58,40,59),
 ('ff9b46','b41440',2,11,3,72,57,0,72,72,29),
 ('48ecff','283cff',1,7,2,92,81,0,89,72,12),
 ('fff0d6','ea2965',2,2,8,90,73,0,76,71,16),
 ('ffd294','3053a9',2,12,0,60,35,2,85,40,72),
 ('ff2846','4b22bd',3,8,1,82,58,0,77,76,18),
 ('ffac54','17ac9f',0,6,5,71,57,0,58,57,31),
 ('e542b7','23c5ed',1,5,7,82,68,0,88,67,26),
 ('bddeff','364c93',0,10,3,45,36,2,28,47,51),
 ('ae95e5','29346b',5,0,0,23,26,1,18,24,97)]
masks=[range(8),range(4),range(4,8),(1,2,5,6),(0,3,4,7),(0,1,4,5),(2,3,6,7),()]
def clamp(x,a=0,b=255):return min(b,max(a,x))


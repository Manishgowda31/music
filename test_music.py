from music21 import *

# Create a simple melody
melody = converter.parse('tinynotation: 4/4 c4 d8 e f4 g a b c')
melody.insert(0, instrument.Piano())
melody.write('midi', fp='test_input.mid')

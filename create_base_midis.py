from music21 import *

def create_theme_midi(theme_name, notes, tempo_value):
    s = stream.Score()
    p = stream.Part()
    
    # Set tempo
    mm = tempo.MetronomeMark(number=tempo_value)
    p.append(mm)
    
    # Add notes
    for note_name in notes:
        if isinstance(note_name, str):
            n = note.Note(note_name, quarterLength=1.0)
        else:  # it's a chord
            n = chord.Chord(note_name, quarterLength=1.0)
        p.append(n)
    
    s.append(p)
    s.write('midi', f'themes/{theme_name}_base.mid')

# Create patriotic theme
patriotic_notes = ['C4', 'E4', 'G4', 'C5', 'G4', 'E4', 'C4',
                   ['C4', 'E4', 'G4'], ['F4', 'A4', 'C5'], ['G4', 'B4', 'D5'], ['C4', 'E4', 'G4']]
create_theme_midi('patriotic', patriotic_notes, 120)

# Create romantic theme
romantic_notes = ['A4', 'C5', 'E5', 'A5', 'G5', 'E5', 'C5', 'A4',
                 ['A4', 'C5', 'E5'], ['F4', 'A4', 'C5'], ['G4', 'B4', 'D5'], ['A4', 'C5', 'E5']]
create_theme_midi('romantic', romantic_notes, 80)

# Create relaxing theme
relaxing_notes = ['C4', 'E4', 'G4', 'B4', 'A4', 'F4', 'D4', 'G4',
                 ['C4', 'E4', 'G4'], ['F4', 'A4', 'C5'], ['G4', 'B4', 'D5'], ['C4', 'E4', 'G4']]
create_theme_midi('relaxing', relaxing_notes, 70)

# Create energetic theme
energetic_notes = ['C5', 'G4', 'E4', 'C4', 'D4', 'E4', 'F4', 'G4',
                  ['C4', 'E4', 'G4'], ['F4', 'A4', 'C5'], ['G4', 'B4', 'D5'], ['C5', 'E5', 'G5']]
create_theme_midi('energetic', energetic_notes, 140)

print("Base MIDI files created successfully!")

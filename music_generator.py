import numpy as np
from music21 import *
import random
from tqdm import tqdm
from collections import defaultdict
import os
import traceback

class MusicGenerator:
    def __init__(self):
        self.note_transitions = defaultdict(list)
        self.duration_transitions = defaultdict(list)
        
        # Define default progressions for each theme
        self.default_progressions = {
            'patriotic': [
                ('C4', 1.0), ('E4', 1.0), ('G4', 1.0), ('C5', 1.0),
                (['C4', 'E4', 'G4'], 1.0), (['F4', 'A4', 'C5'], 1.0),
                (['G4', 'B4', 'D5'], 1.0), (['C4', 'E4', 'G4'], 1.0)
            ],
            'romantic': [
                ('A4', 1.0), ('C5', 1.0), ('E5', 1.0), ('A5', 1.0),
                (['A4', 'C5', 'E5'], 1.0), (['F4', 'A4', 'C5'], 1.0),
                (['G4', 'B4', 'D5'], 1.0), (['A4', 'C5', 'E5'], 1.0)
            ],
            'relaxing': [
                ('C4', 1.0), ('E4', 1.0), ('G4', 1.0), ('B4', 1.0),
                (['C4', 'E4', 'G4'], 1.0), (['F4', 'A4', 'C5'], 1.0),
                (['G4', 'B4', 'D5'], 1.0), (['C4', 'E4', 'G4'], 1.0)
            ],
            'energetic': [
                ('C5', 1.0), ('G4', 1.0), ('E4', 1.0), ('C4', 1.0),
                (['C4', 'E4', 'G4'], 1.0), (['F4', 'A4', 'C5'], 1.0),
                (['G4', 'B4', 'D5'], 1.0), (['C5', 'E5', 'G5'], 1.0)
            ]
        }
        
    def _extract_theme_from_path(self, path):
        """Extract theme name from path"""
        filename = os.path.basename(path)
        return filename.split('_')[0]
        
    def train(self, midi_path):
        """Train the generator on a MIDI file or use default progression"""
        print(f"Training on {midi_path}")
        theme = self._extract_theme_from_path(midi_path)
        
        try:
            if os.path.exists(midi_path):
                midi = converter.parse(midi_path)
                notes_to_parse = None
                
                try:
                    s2 = instrument.partitionByInstrument(midi)
                    notes_to_parse = s2.parts[0].recurse() 
                except:
                    notes_to_parse = midi.flat.notes
                
                prev_note = None
                prev_duration = None
                
                # Extract notes and their durations
                for element in notes_to_parse:
                    if isinstance(element, note.Note):
                        current_note = str(element.pitch)
                        current_duration = float(element.duration.quarterLength)
                        
                        if prev_note is not None:
                            self.note_transitions[prev_note].append(current_note)
                            self.duration_transitions[prev_duration].append(current_duration)
                        
                        prev_note = current_note
                        prev_duration = current_duration
                        
                    elif isinstance(element, chord.Chord):
                        current_note = '.'.join(str(n) for n in element.normalOrder)
                        current_duration = float(element.duration.quarterLength)
                        
                        if prev_note is not None:
                            self.note_transitions[prev_note].append(current_note)
                            self.duration_transitions[prev_duration].append(current_duration)
                        
                        prev_note = current_note
                        prev_duration = current_duration
            else:
                # Use default progression if MIDI file doesn't exist
                self._train_on_default_progression(theme)
                
        except Exception as e:
            print(f"Error loading MIDI file: {e}")
            print("Using default progression instead")
            self._train_on_default_progression(theme)
            
        print("Training complete!")
        
    def _train_on_default_progression(self, theme):
        """Train using the default progression for a theme"""
        if theme not in self.default_progressions:
            theme = 'relaxing'  # fallback to relaxing if theme not found
            
        progression = self.default_progressions[theme]
        prev_note = None
        prev_duration = None
        
        for note_value, duration in progression:
            if isinstance(note_value, list):
                current_note = '.'.join(str(n) for n in note_value)
            else:
                current_note = str(note_value)
                
            if prev_note is not None:
                self.note_transitions[prev_note].append(current_note)
                self.duration_transitions[prev_duration].append(duration)
                
            prev_note = current_note
            prev_duration = duration
    
    def generate(self, length=50, start_note=None):
        """Generate a sequence of notes"""
        if not self.note_transitions:
            raise ValueError("Model needs to be trained first!")
        
        if start_note is None:
            start_note = random.choice(list(self.note_transitions.keys()))
        
        current_note = start_note
        current_duration = random.choice(list(self.duration_transitions.keys()))
        
        generated_notes = []
        generated_durations = []
        
        for _ in tqdm(range(length)):
            generated_notes.append(current_note)
            generated_durations.append(current_duration)
            
            # Get next note and duration
            if current_note in self.note_transitions:
                current_note = random.choice(self.note_transitions[current_note])
            else:
                current_note = random.choice(list(self.note_transitions.keys()))
                
            if current_duration in self.duration_transitions:
                current_duration = random.choice(self.duration_transitions[current_duration])
            else:
                current_duration = random.choice(list(self.duration_transitions.keys()))
        
        return generated_notes, generated_durations
    
    def create_midi(self, notes, durations, filename="generated_output.mid", instrument_name="Piano", tempo=120):
        """Create a MIDI file from the generated notes"""
        try:
            output_notes = []
            
            # Create the instrument object
            selected_instrument = self._get_instrument_object(instrument_name)
            
            # Create a metadata track with tempo
            meta_track = stream.Stream()
            mm = tempo.MetronomeMark(number=tempo)
            meta_track.append(mm)
            
            for note_str, duration in zip(notes, durations):
                try:
                    # Create note and chord objects
                    if isinstance(note_str, list) or ('.' in str(note_str)):
                        # Handle chord
                        if isinstance(note_str, list):
                            notes_in_chord = note_str
                        else:
                            notes_in_chord = note_str.split('.')
                        
                        chord_notes = []
                        for current_note in notes_in_chord:
                            try:
                                new_note = note.Note(current_note)
                                new_note.storedInstrument = selected_instrument
                                chord_notes.append(new_note)
                            except Exception as e:
                                print(f"Error creating note in chord {current_note}: {e}")
                                continue
                        
                        if chord_notes:  # Only create chord if we have valid notes
                            new_chord = chord.Chord(chord_notes)
                            new_chord.duration.quarterLength = duration
                            output_notes.append(new_chord)
                    else:
                        # Handle single note
                        try:
                            new_note = note.Note(note_str)
                            new_note.duration.quarterLength = duration
                            new_note.storedInstrument = selected_instrument
                            output_notes.append(new_note)
                        except Exception as e:
                            print(f"Error creating single note {note_str}: {e}")
                            continue
                except Exception as e:
                    print(f"Error processing note/chord {note_str}: {e}")
                    continue
            
            if not output_notes:
                print("No valid notes were created")
                return False
            
            # Create main stream and add metadata and notes
            main_stream = stream.Stream()
            main_stream.append(meta_track)
            note_stream = stream.Stream(output_notes)
            main_stream.append(note_stream)
            
            # Ensure the directory exists
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Write the MIDI file
            main_stream.write('midi', fp=filename)
            print(f"Generated music saved to {filename}")
            return True
            
        except Exception as e:
            print(f"Error creating MIDI file: {e}")
            print("Traceback:", traceback.format_exc())
            return False
    
    def _get_instrument_object(self, instrument_name):
        """Get the appropriate instrument object based on the instrument name"""
        instrument_map = {
            'Piano': instrument.Piano(),
            'Violin': instrument.Violin(),
            'Guitar': instrument.Guitar(),
            'Flute': instrument.Flute(),
            'Trumpet': instrument.Trumpet(),
            'Cello': instrument.Cello(),
            'Harp': instrument.Harp(),
            'Electric Guitar': instrument.ElectricGuitar(),
            'Drums': instrument.Percussion()
        }
        return instrument_map.get(instrument_name, instrument.Piano())

if __name__ == "__main__":
    # Example usage
    generator = MusicGenerator()
    
    # Train the model (you'll need to provide a MIDI file)
    # generator.train("path_to_your_midi_file.mid")
    
    # Generate new music
    # notes, durations = generator.generate(length=50)
    
    # Create MIDI file
    # generator.create_midi(notes, durations, "new_song.mid")

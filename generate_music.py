from music_generator import MusicGenerator

# Create an instance of the music generator
generator = MusicGenerator()

# Train the model on our test MIDI file
generator.train("test_input.mid")

# Generate new music (50 notes)
notes, durations = generator.generate(length=50)

# Create MIDI file
generator.create_midi(notes, durations, "generated_song.mid")

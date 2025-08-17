from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from music_generator import MusicGenerator
import os
import time
import traceback

app = Flask(__name__)
app.debug = True

# Theme configurations
THEME_CONFIGS = {
    'patriotic': {'tempo': 120, 'base_file': 'themes/patriotic_base.mid'},
    'romantic': {'tempo': 80, 'base_file': 'themes/romantic_base.mid'},
    'relaxing': {'tempo': 70, 'base_file': 'themes/relaxing_base.mid'},
    'energetic': {'tempo': 140, 'base_file': 'themes/energetic_base.mid'}
}

# Ensure required directories exist
os.makedirs('themes', exist_ok=True)
os.makedirs('static/output', exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_music():
    try:
        # Log all form data
        print("Form data received:", request.form)
        
        # Get form data
        theme = request.form.get('theme', '').lower()  # Convert to lowercase
        instrument = request.form.get('instrument')
        duration = request.form.get('duration')
        tempo = request.form.get('tempo')
        
        print(f"Processing request - Theme: {theme}, Instrument: {instrument}, Duration: {duration}, Tempo: {tempo}")
        
        # Validate all required fields are present
        if not all([theme, instrument, duration, tempo]):
            missing = []
            if not theme: missing.append('theme')
            if not instrument: missing.append('instrument')
            if not duration: missing.append('duration')
            if not tempo: missing.append('tempo')
            error = f"Missing required fields: {', '.join(missing)}"
            print("Error:", error)
            return render_template('index.html', error=error)
        
        # Convert numeric values
        try:
            duration = int(duration)
            tempo = int(tempo)
        except ValueError as e:
            error = f"Invalid numeric values: duration={duration}, tempo={tempo}"
            print("Error:", error)
            return render_template('index.html', error=error)
        
        # Ensure output directory exists
        os.makedirs('static/output', exist_ok=True)
        
        # Get base file path
        if theme not in THEME_CONFIGS:
            error = f"Invalid theme: {theme}"
            print("Error:", error)
            return render_template('index.html', error=error)
            
        base_file = THEME_CONFIGS[theme]['base_file']
        if not os.path.exists(base_file):
            error = f"Theme file not found: {base_file}"
            print("Error:", error)
            return render_template('index.html', error=error)
        
        print(f"Using base file: {base_file}")
        
        # Initialize generator
        generator = MusicGenerator()
        
        # Train the model
        print("Training generator...")
        generator.train(base_file)
        
        # Calculate notes length
        notes_length = int((duration * tempo) / 60)
        print(f"Generating {notes_length} notes...")
        
        # Generate notes
        notes, durations = generator.generate(length=notes_length)
        
        # Create output filename
        timestamp = int(time.time())
        filename = f'generated_{timestamp}.mid'
        output_file = os.path.join('static/output', filename)
        
        print(f"Creating MIDI file: {output_file}")
        
        # Create MIDI file
        success = generator.create_midi(
            notes=notes,
            durations=durations,
            filename=output_file,
            instrument_name=instrument,
            tempo=tempo
        )
        
        if success:
            print("Successfully created MIDI file")
            # Ensure file exists before redirecting
            if os.path.exists(output_file):
                return redirect(url_for('player', 
                                      filename=filename,
                                      theme=theme,
                                      instrument=instrument,
                                      duration=duration))
            else:
                error = "Generated file not found. Please try again."
                print("Error:", error)
                return render_template('index.html', error=error)
        else:
            error = "Failed to create music file. Please try again."
            print("Error:", error)
            return render_template('index.html', error=error)
            
    except Exception as e:
        print("Exception occurred:", str(e))
        print("Traceback:", traceback.format_exc())
        return render_template('index.html', error=f"An error occurred: {str(e)}")

@app.route('/player')
def player():
    try:
        # Get URL parameters
        filename = request.args.get('filename')
        theme = request.args.get('theme')
        instrument = request.args.get('instrument')
        duration = request.args.get('duration')
        
        print(f"Player route - Filename: {filename}, Theme: {theme}, Instrument: {instrument}, Duration: {duration}")
        
        # Validate parameters
        if not all([filename, theme, instrument, duration]):
            error = "Missing required parameters for player"
            print("Error:", error)
            return redirect(url_for('index'))
        
        # Check if file exists
        output_file = os.path.join('static/output', filename)
        if not os.path.exists(output_file):
            error = f"Generated file not found: {output_file}"
            print("Error:", error)
            return render_template('index.html', error="Generated music file not found. Please try again.")
        
        print(f"Rendering player template for file: {output_file}")
        
        return render_template('player.html',
                             filename=filename,
                             theme=theme,
                             instrument=instrument,
                             duration=duration,
                             audio_file=f'output/{filename}')
                             
    except Exception as e:
        print("Exception in player route:", str(e))
        print("Traceback:", traceback.format_exc())
        return render_template('index.html', error=f"An error occurred: {str(e)}")

@app.route('/download/<path:filename>')
def download_file(filename):
    try:
        # Ensure the file is from the output directory
        file_path = os.path.join(app.root_path, 'static/output', filename)
        
        # Validate the file exists and is within the output directory
        if not os.path.exists(file_path) or not file_path.startswith(os.path.join(app.root_path, 'static/output')):
            print(f"Download file not found or invalid path: {file_path}")
            return jsonify({
                'status': 'error',
                'message': 'File not found'
            }), 404
            
        print(f"Sending file: {file_path}")
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        print("Exception in download route:", str(e))
        print("Traceback:", traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': f'Error downloading file: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True)

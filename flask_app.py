"""
Flask App
"""

import os

from flask import Flask, flash, request, redirect, render_template, send_from_directory, url_for
from werkzeug.utils import secure_filename

from src.pipeline import Logo

UPLOAD_FOLDER = 'data/uploads'
ALLOWED_EXTENSIONS = {'svg'}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')


def allowed_file(filename):
    """ Check if the uploaded file is a SVG

    Args:
        filename (str): Name of a file

    Returns:
        (boolean): True if the file is a SVG

    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':

        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            try:
                logo = Logo(data_dir=os.path.join(app.config['UPLOAD_FOLDER'], filename))
                logo.animate()
                animation_filename_genetic = filename.replace(".svg", "_animated_ga.svg")
                animation_filename_entmoot = filename.replace(".svg", "_animated_entmoot.svg")
                return render_template('show.html', filename=filename,
                                       animation_filename_genetic=animation_filename_genetic,
                                       animation_filename_entmoot=animation_filename_entmoot)
            except Exception as e:
                flash(f'Error processing SVG: {e}')
                return redirect(request.url)
    return render_template('index.html')


@app.route('/data/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'],
                               filename)



@app.route('/redirect_button')
def redirect_button():
    return redirect(url_for('index', _anchor='upload_svg_logo'))


if __name__ == '__main__':
    app.debug = True
    app.run()

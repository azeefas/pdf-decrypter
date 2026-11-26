import os
import uuid
import threading
import time
from flask import Flask, request, jsonify, send_file, render_template
import pikepdf

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'temp'
MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100 MB limit

app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# In-memory job store: { job_id: { status, filename, output_path, error } }
jobs = {}
jobs_lock = threading.Lock()


def cleanup_file(path, delay=300):
    """Delete a file after `delay` seconds (default 5 min)."""
    def _delete():
        time.sleep(delay)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
    t = threading.Thread(target=_delete, daemon=True)
    t.start()


def decrypt_pdf(job_id, input_path, original_name, password):
    output_filename = f"unlocked_{original_name}"
    output_path = os.path.join(OUTPUT_FOLDER, f"{job_id}_{output_filename}")

    try:
        open_kwargs = {}
        if password:
            open_kwargs['password'] = password

        pdf = pikepdf.open(input_path, **open_kwargs)
        pdf.save(output_path)
        pdf.close()

        with jobs_lock:
            jobs[job_id].update({
                'status': 'done',
                'output_path': output_path,
                'output_filename': output_filename,
            })

        # Schedule cleanup of both files
        cleanup_file(input_path)
        cleanup_file(output_path)

    except pikepdf.PasswordError:
        with jobs_lock:
            jobs[job_id].update({
                'status': 'error',
                'error': 'Wrong password or the PDF requires a password to open.',
            })
        cleanup_file(input_path)

    except Exception as e:
        with jobs_lock:
            jobs[job_id].update({
                'status': 'error',
                'error': str(e),
            })
        cleanup_file(input_path)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided.'}), 400

    file = request.files['file']
    password = request.form.get('password', '')

    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Only PDF files are allowed.'}), 400

    job_id = str(uuid.uuid4())
    safe_name = os.path.basename(file.filename)
    input_path = os.path.join(UPLOAD_FOLDER, f"{job_id}_{safe_name}")
    file.save(input_path)

    with jobs_lock:
        jobs[job_id] = {
            'status': 'processing',
            'filename': safe_name,
            'output_path': None,
            'output_filename': None,
            'error': None,
        }

    t = threading.Thread(
        target=decrypt_pdf,
        args=(job_id, input_path, safe_name, password),
        daemon=True,
    )
    t.start()

    return jsonify({'job_id': job_id})


@app.route('/status/<job_id>')
def status(job_id):
    with jobs_lock:
        job = jobs.get(job_id)

    if not job:
        return jsonify({'error': 'Job not found.'}), 404

    return jsonify({
        'status': job['status'],
        'filename': job['filename'],
        'output_filename': job.get('output_filename'),
        'error': job.get('error'),
    })


@app.route('/download/<job_id>')
def download(job_id):
    with jobs_lock:
        job = jobs.get(job_id)

    if not job or job['status'] != 'done':
        return jsonify({'error': 'File not ready or not found.'}), 404

    output_path = job['output_path']
    if not os.path.exists(output_path):
        return jsonify({'error': 'File has expired. Please re-upload.'}), 410

    return send_file(
        output_path,
        as_attachment=True,
        download_name=job['output_filename'],
        mimetype='application/pdf',
    )


if __name__ == '__main__':
    print("\n🔓 PDF Decrypter running at http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)

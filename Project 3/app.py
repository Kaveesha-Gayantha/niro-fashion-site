from flask import Flask, render_template, request, redirect, url_for
import psycopg2
import psycopg2.extras 
import os
import cloudinary
import cloudinary.uploader
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- Cloudinary Setup ---
cloudinary.config( 
  cloud_name = "dpqq9w7em", # Methanata oyage Cloud Name eka danna
  api_key = "679463147468233",       # Methanata oyage API Key eka danna
  api_secret = "yKLXYAZyAEMcJ1Pn1it-nKBjHwg"  # Methanata oyage API Secret eka danna
)

def get_db_connection():
    # Internet eke thiyeddi Render database eka gannawa, Local innam oyage eka gannawa
    db_url = os.environ.get('DATABASE_URL')
    
    if db_url:
        conn = psycopg2.connect(db_url)
    else:
        conn = psycopg2.connect(
            host="localhost",
            database="gallery_db",
            user="postgres",
            password="123" # Oyage kalin db password eka methana thiyanna
        )
    return conn

# --- MAIN PAGES ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/gallery')
def gallery():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute("SELECT * FROM images ORDER BY id DESC") 
    db_images = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('gallery.html', images=db_images)

@app.route('/services')
def services():
    return render_template('service.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# --- ADMIN PANEL & UPLOAD/DELETE ---

@app.route('/admin')
def admin_panel():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute("SELECT * FROM images ORDER BY id DESC")
    db_images = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('admin.html', images=db_images) 

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'dress-photo' not in request.files:
        return redirect(url_for('admin_panel'))
    
    file = request.files['dress-photo']
    description = request.form.get('description', '') 

    if file and file.filename != '':
        # Cloudinary ekata photo eka upload karanawa
        upload_result = cloudinary.uploader.upload(file)
        # Upload unata passe ena online link eka allagannawa
        image_url = upload_result['secure_url'] 

        conn = get_db_connection()
        cur = conn.cursor()
        # Local nama wenuwata online link ekama database eke save karanawa
        cur.execute(
            "INSERT INTO images (filename, description) VALUES (%s, %s)",
            (image_url, description)
        )
        conn.commit()
        cur.close()
        conn.close()

    return redirect(url_for('gallery'))

@app.route('/delete/<int:id>', methods=['POST'])
def delete_photo(id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT filename FROM images WHERE id = %s", (id,))
    img = cur.fetchone()
    
    if img:
        image_url = img[0]
        # Cloudinary eken photo eka makanna eke ID eka hoyagannawa
        public_id = image_url.split('/')[-1].split('.')[0]
        cloudinary.uploader.destroy(public_id) # Cloudinary eken makanawa
        
        cur.execute("DELETE FROM images WHERE id = %s", (id,))
        conn.commit()
        
    cur.close()
    conn.close()
    
    return redirect(url_for('admin_panel'))

if __name__ == '__main__':
    app.run(debug=True)
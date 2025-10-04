import os
from flask import Flask, render_template, request, send_file, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

# Абсолютный путь к папке uploads
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Бегущая строка
бегущая_строка = "Добро пожаловать на сайт meme ecology! Сделайте свой экологический мем прямо сейчас! Поддержи проект донатом!"

# --- Проверка расширения ---
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Функция шрифта ---
def get_font(size=40):
    possible_paths = [
        "C:/Windows/Fonts/arial.ttf",   # Windows
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
        "/System/Library/Fonts/Supplemental/Arial.ttf",     # macOS
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()

# --- HEX → RGB ---
def hex_to_rgb(value: str):
    value = value.lstrip('#')
    lv = len(value)
    return tuple(int(value[i:i + lv // 3], 16) for i in range(0, lv, lv // 3))

# --- Генерация мема ---
def generate_meme(image_path, text_top, text_bottom, text_top_x, text_top_y,
                  text_bottom_x, text_bottom_y, font_size, color, stroke_color):
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    font = get_font(font_size)

    text_color = hex_to_rgb(color)
    stroke_color = hex_to_rgb(stroke_color)
    stroke_width = int(font_size * 0.08)

    if text_top:
        draw.text(
            (int(text_top_x), int(text_top_y)),
            text_top,
            font=font,
            fill=text_color,
            stroke_width=stroke_width,
            stroke_fill=stroke_color
        )

    if text_bottom:
        draw.text(
            (int(text_bottom_x), int(text_bottom_y)),
            text_bottom,
            font=font,
            fill=text_color,
            stroke_width=stroke_width,
            stroke_fill=stroke_color
        )

    output_path = os.path.join(app.config['UPLOAD_FOLDER'], "result.png")
    img.save(output_path)
    return output_path

# --- Маршрут главной страницы ---
@app.route('/', methods=['GET', 'POST'])
def index():
    meme_url = None
    meme_filename = None

    if request.method == 'POST':
        file = request.files['image']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Забираем данные из формы
            text_top = request.form.get('textTop', '')
            text_bottom = request.form.get('textBottom', '')
            text_top_x = request.form.get('textTop_x', 10)
            text_top_y = request.form.get('textTop_y', 10)
            text_bottom_x = request.form.get('textBottom_x', 10)
            text_bottom_y = request.form.get('textBottom_y', 400)
            font_size = int(request.form.get('font_size', 30))
            color = request.form.get('color', '#ffffff')
            stroke_color = request.form.get('stroke_color', '#000000')

            output_path = generate_meme(filepath, text_top, text_bottom,
                                        text_top_x, text_top_y,
                                        text_bottom_x, text_bottom_y,
                                        font_size, color, stroke_color)
            meme_filename = os.path.basename(output_path)
            meme_url = f"/uploads/{meme_filename}"

    return render_template('index.html',
                           бегущая_строка=бегущая_строка,
                           meme_url=meme_url,
                           meme_filename=meme_filename)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename))

@app.route('/download/<filename>')
def download_meme(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename),
                     as_attachment=True)

@app.route('/robots.txt')
def robots():
    return send_from_directory('static', 'robots.txt')

@app.route('/sitemap.xml')
def sitemap():
    return send_from_directory('static', 'sitemap.xml')

@app.route('/donate')
def donate():
    return render_template('donate.html')

if __name__ == "__main__":
    app.run(debug=True)
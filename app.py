from flask import Flask, render_template, render_template_string, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure key

# Database path using os.path for cross-platform compatibility
DB_PATH = os.path.join(os.path.dirname(__file__), 'flowers_store.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    flowers = conn.execute('''
        SELECT f.*, c.name as category_name
        FROM Flowers f
        JOIN Categories c ON f.category_id = c.category_id
        ORDER BY f.created_at DESC
    ''').fetchall()
    conn.close()
    return render_template('index.html', flowers=flowers)

@app.route('/categories')
def categories():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    conn.close()
    return render_template_string(categories_template, categories=categories)

@app.route('/add_flower', methods=['GET', 'POST'])
def add_flower():
    if request.method == 'POST':
        name = request.form['name']
        category_id = request.form['category_id']
        price = request.form['price']
        stock = request.form['stock']
        color = request.form['color']

        conn = get_db_connection()
        conn.execute('INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?)',
                     (name, category_id, price, stock, color))
        conn.commit()
        conn.close()
        flash('Flower added successfully!')
        return redirect(url_for('index'))

    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return render_template_string(add_flower_template, categories=categories)

@app.route('/edit_flower/<int:flower_id>', methods=['GET', 'POST'])
def edit_flower(flower_id):
    conn = get_db_connection()
    flower = conn.execute('SELECT * FROM Flowers WHERE flower_id = ?', (flower_id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        category_id = request.form['category_id']
        price = request.form['price']
        stock = request.form['stock']
        color = request.form['color']

        conn.execute('UPDATE Flowers SET name = ?, category_id = ?, price = ?, stock = ?, color = ? WHERE flower_id = ?',
                     (name, category_id, price, stock, color, flower_id))
        conn.commit()
        conn.close()
        flash('Flower updated successfully!')
        return redirect(url_for('index'))

    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return render_template_string(edit_flower_template, flower=flower, categories=categories)

@app.route('/delete_flower/<int:flower_id>')
def delete_flower(flower_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Flowers WHERE flower_id = ?', (flower_id,))
    conn.commit()
    conn.close()
    flash('Flower deleted successfully!')
    return redirect(url_for('index'))

@app.route('/add_category', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']

        conn = get_db_connection()
        conn.execute('INSERT INTO Categories (name, description) VALUES (?, ?)', (name, description))
        conn.commit()
        conn.close()
        flash('Category added successfully!')
        return redirect(url_for('categories'))

    return render_template_string(add_category_template)

@app.route('/edit_category/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    conn = get_db_connection()
    category = conn.execute('SELECT * FROM Categories WHERE category_id = ?', (category_id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']

        conn.execute('UPDATE Categories SET name = ?, description = ? WHERE category_id = ?',
                     (name, description, category_id))
        conn.commit()
        conn.close()
        flash('Category updated successfully!')
        return redirect(url_for('categories'))

    conn.close()
    return render_template_string(edit_category_template, category=category)

@app.route('/delete_category/<int:category_id>')
def delete_category(category_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Categories WHERE category_id = ?', (category_id,))
    conn.commit()
    conn.close()
    flash('Category deleted successfully!')
    return redirect(url_for('categories'))

# Template strings for all pages except index
categories_template = '''
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>หมวดหมู่ - BU-Flower Store</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        'purple-500': '#8B5CF6',
                        'purple-600': '#7C3AED',
                        'orange-500': '#F97316',
                        'orange-600': '#EA580C'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-gradient-to-br from-purple-50 to-orange-50 min-h-screen">
    <nav class="bg-white shadow-lg">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <div class="flex items-center">
                    <h1 class="text-2xl font-bold text-purple-600">BU-Flower Store</h1>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="{{ url_for('index') }}" class="text-purple-600 hover:text-purple-800 font-medium">หน้าหลัก</a>
                    <a href="{{ url_for('categories') }}" class="text-purple-600 hover:text-purple-800 font-medium">หมวดหมู่</a>
                    <a href="{{ url_for('add_category') }}" class="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2 rounded-lg font-medium">เพิ่มหมวดหมู่</a>
                </div>
            </div>
        </div>
    </nav>

    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="flex justify-between items-center mb-8">
            <div>
                <h2 class="text-3xl font-bold text-gray-900">จัดการหมวดหมู่</h2>
                <p class="text-gray-600">เพิ่ม แก้ไข และลบหมวดหมู่สินค้า</p>
            </div>
            <a href="{{ url_for('index') }}" class="bg-purple-500 hover:bg-purple-600 text-white px-6 py-3 rounded-lg font-medium">
                กลับหน้าหลัก
            </a>
        </div>

        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded mb-4">
                        {{ message }}
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {% for category in categories %}
            <div class="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-shadow duration-300">
                <div class="bg-gradient-to-r from-purple-500 to-orange-500 h-24 flex items-center justify-center">
                    <div class="text-white text-center">
                        <div class="text-3xl mb-1">🏷️</div>
                    </div>
                </div>
                <div class="p-6">
                    <h3 class="text-xl font-bold text-gray-900 mb-2">{{ category.name }}</h3>
                    <p class="text-gray-600 text-sm mb-4">{{ category.description or 'ไม่มีคำอธิบาย' }}</p>
                    <div class="flex space-x-2">
                        <a href="{{ url_for('edit_category', category_id=category.category_id) }}"
                           class="flex-1 bg-purple-500 hover:bg-purple-600 text-white text-center py-2 px-4 rounded-lg font-medium transition-colors duration-200">
                            แก้ไข
                        </a>
                        <a href="{{ url_for('delete_category', category_id=category.category_id) }}"
                           onclick="return confirm('ต้องการลบหมวดหมู่นี้หรือไม่?')"
                           class="flex-1 bg-red-500 hover:bg-red-600 text-white text-center py-2 px-4 rounded-lg font-medium transition-colors duration-200">
                            ลบ
                        </a>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>

        {% if not categories %}
        <div class="text-center py-12">
            <div class="text-6xl mb-4">📂</div>
            <h3 class="text-xl font-medium text-gray-900 mb-2">ยังไม่มีหมวดหมู่</h3>
            <p class="text-gray-600 mb-4">เริ่มเพิ่มหมวดหมู่แรกของคุณ</p>
            <a href="{{ url_for('add_category') }}" class="bg-orange-500 hover:bg-orange-600 text-white px-6 py-3 rounded-lg font-medium">
                เพิ่มหมวดหมู่แรก
            </a>
        </div>
        {% endif %}
    </div>
</body>
</html>
'''

add_flower_template = '''
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>เพิ่มสินค้า - BU-Flower Store</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        'purple-500': '#8B5CF6',
                        'purple-600': '#7C3AED',
                        'orange-500': '#F97316',
                        'orange-600': '#EA580C'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-gradient-to-br from-purple-50 to-orange-50 min-h-screen">
    <nav class="bg-white shadow-lg">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <div class="flex items-center">
                    <h1 class="text-2xl font-bold text-purple-600">BU-Flower Store</h1>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="{{ url_for('index') }}" class="text-purple-600 hover:text-purple-800 font-medium">หน้าหลัก</a>
                    <a href="{{ url_for('categories') }}" class="text-purple-600 hover:text-purple-800 font-medium">หมวดหมู่</a>
                </div>
            </div>
        </div>
    </nav>

    <div class="max-w-md mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="bg-white rounded-xl shadow-lg p-8">
            <div class="flex justify-between items-center mb-6">
                <h2 class="text-2xl font-bold text-gray-900">เพิ่มสินค้าใหม่</h2>
                <a href="{{ url_for('index') }}" class="bg-purple-500 hover:bg-purple-600 text-white px-4 py-2 rounded-lg font-medium">
                    กลับหน้าหลัก
                </a>
            </div>

            <form method="POST" class="space-y-6">
                <div>
                    <label for="name" class="block text-sm font-medium text-gray-700 mb-2">ชื่อสินค้า</label>
                    <input type="text" id="name" name="name" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="category_id" class="block text-sm font-medium text-gray-700 mb-2">หมวดหมู่</label>
                    <select id="category_id" name="category_id" required
                            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                        {% for category in categories %}
                        <option value="{{ category.category_id }}">{{ category.name }}</option>
                        {% endfor %}
                    </select>
                </div>

                <div>
                    <label for="price" class="block text-sm font-medium text-gray-700 mb-2">ราคา (บาท)</label>
                    <input type="number" id="price" name="price" step="0.01" min="0" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="stock" class="block text-sm font-medium text-gray-700 mb-2">จำนวนคงเหลือ</label>
                    <input type="number" id="stock" name="stock" min="0" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="color" class="block text-sm font-medium text-gray-700 mb-2">สี</label>
                    <input type="text" id="color" name="color"
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 px-4 rounded-lg font-medium transition-colors duration-200">
                    เพิ่มสินค้า
                </button>
            </form>
        </div>
    </div>
</body>
</html>
'''

edit_flower_template = '''
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>แก้ไขสินค้า - BU-Flower Store</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        'purple-500': '#8B5CF6',
                        'purple-600': '#7C3AED',
                        'orange-500': '#F97316',
                        'orange-600': '#EA580C'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-gradient-to-br from-purple-50 to-orange-50 min-h-screen">
    <nav class="bg-white shadow-lg">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <div class="flex items-center">
                    <h1 class="text-2xl font-bold text-purple-600">BU-Flower Store</h1>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="{{ url_for('index') }}" class="text-purple-600 hover:text-purple-800 font-medium">หน้าหลัก</a>
                    <a href="{{ url_for('categories') }}" class="text-purple-600 hover:text-purple-800 font-medium">หมวดหมู่</a>
                </div>
            </div>
        </div>
    </nav>

    <div class="max-w-md mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="bg-white rounded-xl shadow-lg p-8">
            <div class="flex justify-between items-center mb-6">
                <h2 class="text-2xl font-bold text-gray-900">แก้ไขสินค้า</h2>
                <a href="{{ url_for('index') }}" class="bg-purple-500 hover:bg-purple-600 text-white px-4 py-2 rounded-lg font-medium">
                    กลับหน้าหลัก
                </a>
            </div>

            <form method="POST" class="space-y-6">
                <div>
                    <label for="name" class="block text-sm font-medium text-gray-700 mb-2">ชื่อสินค้า</label>
                    <input type="text" id="name" name="name" value="{{ flower.name }}" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="category_id" class="block text-sm font-medium text-gray-700 mb-2">หมวดหมู่</label>
                    <select id="category_id" name="category_id" required
                            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                        {% for category in categories %}
                        <option value="{{ category.category_id }}" {% if category.category_id == flower.category_id %}selected{% endif %}>{{ category.name }}</option>
                        {% endfor %}
                    </select>
                </div>

                <div>
                    <label for="price" class="block text-sm font-medium text-gray-700 mb-2">ราคา (บาท)</label>
                    <input type="number" id="price" name="price" step="0.01" min="0" value="{{ flower.price }}" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="stock" class="block text-sm font-medium text-gray-700 mb-2">จำนวนคงเหลือ</label>
                    <input type="number" id="stock" name="stock" min="0" value="{{ flower.stock }}" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="color" class="block text-sm font-medium text-gray-700 mb-2">สี</label>
                    <input type="text" id="color" name="color" value="{{ flower.color or '' }}"
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 px-4 rounded-lg font-medium transition-colors duration-200">
                    บันทึกการเปลี่ยนแปลง
                </button>
            </form>
        </div>
    </div>
</body>
</html>
'''

add_category_template = '''
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>เพิ่มหมวดหมู่ - BU-Flower Store</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        'purple-500': '#8B5CF6',
                        'purple-600': '#7C3AED',
                        'orange-500': '#F97316',
                        'orange-600': '#EA580C'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-gradient-to-br from-purple-50 to-orange-50 min-h-screen">
    <nav class="bg-white shadow-lg">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <div class="flex items-center">
                    <h1 class="text-2xl font-bold text-purple-600">BU-Flower Store</h1>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="{{ url_for('index') }}" class="text-purple-600 hover:text-purple-800 font-medium">หน้าหลัก</a>
                    <a href="{{ url_for('categories') }}" class="text-purple-600 hover:text-purple-800 font-medium">หมวดหมู่</a>
                </div>
            </div>
        </div>
    </nav>

    <div class="max-w-md mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="bg-white rounded-xl shadow-lg p-8">
            <div class="flex justify-between items-center mb-6">
                <h2 class="text-2xl font-bold text-gray-900">เพิ่มหมวดหมู่ใหม่</h2>
                <a href="{{ url_for('categories') }}" class="bg-purple-500 hover:bg-purple-600 text-white px-4 py-2 rounded-lg font-medium">
                    กลับหน้าหมวดหมู่
                </a>
            </div>

            <form method="POST" class="space-y-6">
                <div>
                    <label for="name" class="block text-sm font-medium text-gray-700 mb-2">ชื่อหมวดหมู่</label>
                    <input type="text" id="name" name="name" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="description" class="block text-sm font-medium text-gray-700 mb-2">คำอธิบาย</label>
                    <textarea id="description" name="description" rows="3"
                              class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"></textarea>
                </div>

                <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 px-4 rounded-lg font-medium transition-colors duration-200">
                    เพิ่มหมวดหมู่
                </button>
            </form>
        </div>
    </div>
</body>
</html>
'''

edit_category_template = '''
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>แก้ไขหมวดหมู่ - BU-Flower Store</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        'purple-500': '#8B5CF6',
                        'purple-600': '#7C3AED',
                        'orange-500': '#F97316',
                        'orange-600': '#EA580C'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-gradient-to-br from-purple-50 to-orange-50 min-h-screen">
    <nav class="bg-white shadow-lg">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <div class="flex items-center">
                    <h1 class="text-2xl font-bold text-purple-600">BU-Flower Store</h1>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="{{ url_for('index') }}" class="text-purple-600 hover:text-purple-800 font-medium">หน้าหลัก</a>
                    <a href="{{ url_for('categories') }}" class="text-purple-600 hover:text-purple-800 font-medium">หมวดหมู่</a>
                </div>
            </div>
        </div>
    </nav>

    <div class="max-w-md mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="bg-white rounded-xl shadow-lg p-8">
            <div class="flex justify-between items-center mb-6">
                <h2 class="text-2xl font-bold text-gray-900">แก้ไขหมวดหมู่</h2>
                <a href="{{ url_for('categories') }}" class="bg-purple-500 hover:bg-purple-600 text-white px-4 py-2 rounded-lg font-medium">
                    กลับหน้าหมวดหมู่
                </a>
            </div>

            <form method="POST" class="space-y-6">
                <div>
                    <label for="name" class="block text-sm font-medium text-gray-700 mb-2">ชื่อหมวดหมู่</label>
                    <input type="text" id="name" name="name" value="{{ category.name }}" required
                           class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                </div>

                <div>
                    <label for="description" class="block text-sm font-medium text-gray-700 mb-2">คำอธิบาย</label>
                    <textarea id="description" name="description" rows="3"
                              class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent">{{ category.description or '' }}</textarea>
                </div>

                <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 px-4 rounded-lg font-medium transition-colors duration-200">
                    บันทึกการเปลี่ยนแปลง
                </button>
            </form>
        </div>
    </div>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(debug=True)
from pathlib import Path
import sqlite3, json, sys
from flask import Flask, jsonify, render_template, request

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database' / 'automobile.db'
CLEAN_SCRIPT = ROOT / 'preprocessing' / 'clean_data.py'
app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')


def ensure_database():
    if not DB.exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location('clean_data', CLEAN_SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); module.run()


def query(sql, params=()):
    ensure_database()
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(sql, params).fetchall()]

@app.route('/')
def home():
    ensure_database()
    return render_template('index.html')

@app.route('/api/summary')
def summary():
    rows = query('SELECT COUNT(*) total, ROUND(AVG(Selling_Price),0) avg_price, ROUND(AVG(KM_Driven),0) avg_km, COUNT(DISTINCT Brand) brands FROM automobiles')
    return jsonify(rows[0])

@app.route('/api/insights')
def insights():
    return jsonify({
      'brands': query('SELECT Brand label, COUNT(*) value FROM automobiles GROUP BY Brand ORDER BY value DESC LIMIT 8'),
      'fuel': query('SELECT Fuel label, COUNT(*) value FROM automobiles GROUP BY Fuel ORDER BY value DESC'),
      'transmission': query('SELECT Transmission label, ROUND(AVG(Selling_Price),0) value FROM automobiles GROUP BY Transmission'),
      'owners': query('SELECT Owner label, ROUND(AVG(Selling_Price),0) value, COUNT(*) listings FROM automobiles GROUP BY Owner ORDER BY value DESC'),
      'models': query('SELECT Brand, Model, COUNT(*) listings, ROUND(AVG(Selling_Price),0) average_price FROM automobiles GROUP BY Brand, Model HAVING COUNT(*) >= 5 ORDER BY average_price DESC LIMIT 8')
    })

@app.route('/api/cars')
def cars():
    search = request.args.get('search','').strip()
    limit = min(max(int(request.args.get('limit', 25)), 1), 100)
    return jsonify(query('SELECT Brand, Model, Year, Selling_Price, KM_Driven, Fuel, Transmission, Owner FROM automobiles WHERE Brand LIKE ? OR Model LIKE ? ORDER BY Selling_Price DESC LIMIT ?', (f'%{search}%',f'%{search}%',limit)))

@app.route('/api/cleaning-report')
def cleaning_report():
    path = ROOT/'data'/'cleaning_report.json'
    return jsonify(json.loads(path.read_text(encoding='utf-8')) if path.exists() else {})

if __name__ == '__main__':
    ensure_database()
    app.run(host='0.0.0.0', port=5000, debug=True)

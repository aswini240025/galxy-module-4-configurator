from flask import Flask, request, jsonify
from flask_cors import CORS
from db import db

app = Flask(__name__)
# Enable CORS so Next.js on port 3000 can talk to this Flask API on port 5000
CORS(app, resources={r"/api/*": {"origins": "*"}})

def calculate_custom_price(config, settings):
    """
    Calculate customization price based on:
    - Base price
    - Size: Add size_price_per_percent for each percent > 100%
    - Glow color: Extra cost associated with specific premium glow colors
    - Design text: Add text_price_per_char for each character
    - Floating height/intensity: Add float_price_per_level * float_intensity
    """
    base_price = settings.get("base_price", 99.0)
    size_price_per_percent = settings.get("size_price_per_percent", 1.0)
    color_prices = settings.get("color_prices", {})
    text_price_per_char = settings.get("text_price_per_char", 2.0)
    float_price_per_level = settings.get("float_price_per_level", 5.0)

    # 1. Base price
    total_price = base_price

    # 2. Size adjustment (+ cost for scale > 100%)
    # Input size is e.g. 100, meaning 100%. If size is 120, that's +20%
    size = float(config.get("size", 100))
    if size > 100:
        total_price += (size - 100) * size_price_per_percent

    # 3. Glow color price
    glow_color = config.get("glow_color", "").lower()
    # Match by hex code or color name
    color_extra = 0.0
    for key, value in color_prices.items():
        if key.lower() == glow_color:
            color_extra = float(value)
            break
    total_price += color_extra

    # 4. Custom design text length price
    design_text = config.get("design_text", "")
    total_price += len(design_text) * text_price_per_char

    # 5. Floating height/intensity level price
    float_intensity = float(config.get("float_intensity", 5))
    total_price += float_intensity * float_price_per_level

    return round(total_price, 2)
@app.route("/", methods=["GET"])
def home_status():
    db_status = "JSON File Fallback Database" if db.is_fallback else "MongoDB Database"
    return f"""
    <html>
        <head>
            <title>GALXY API Server</title>
            <style>
                body {{
                    background: #050508;
                    color: #f3f3f6;
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                }}
                .status-card {{
                    background: rgba(13, 13, 22, 0.8);
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    padding: 3rem;
                    border-radius: 20px;
                    text-align: center;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
                    max-width: 450px;
                }}
                h1 {{
                    color: #00f3ff;
                    margin: 0.5rem 0 1.5rem 0;
                    font-size: 1.8rem;
                    letter-spacing: 1px;
                }}
                .status-badge {{
                    background: #00ff66;
                    color: #020206;
                    padding: 0.3rem 0.8rem;
                    border-radius: 40px;
                    font-weight: 700;
                    font-size: 0.8rem;
                    display: inline-block;
                    letter-spacing: 1px;
                }}
                p {{
                    color: #8e90a6;
                    line-height: 1.6;
                    margin: 0.8rem 0;
                }}
                a {{
                    color: #00f3ff;
                    text-decoration: none;
                    font-weight: 600;
                    transition: all 0.3s ease;
                }}
                a:hover {{
                    text-shadow: 0 0 8px #00f3ff;
                }}
            </style>
        </head>
        <body>
            <div class="status-card">
                <span class="status-badge">ONLINE</span>
                <h1>GALXY API SERVER</h1>
                <p>The backend services are running successfully on port <strong>5000</strong>.</p>
                <p>Database Connection: <strong style="color: #f3f3f6;">{db_status}</strong></p>
                <p style="margin-top: 2rem; font-size: 0.95rem;">
                    Launch the visualizer app at: <br/>
                    <a href="http://localhost:3000" target="_blank">http://localhost:3000</a>
                </p>
            </div>
        </body>
    </html>
    """
@app.route("/api/price", methods=["POST"])
def get_price():
    try:
        config = request.json or {}
        settings = db.get_admin_settings()
        computed_price = calculate_custom_price(config, settings)
        return jsonify({
            "success": True,
            "price": computed_price
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route("/api/config", methods=["POST"])
def save_config():
    try:
        config_data = request.json or {}
        
        # Calculate final price on backend for verification/security
        settings = db.get_admin_settings()
        config_data["price"] = calculate_custom_price(config_data, settings)
        
        saved_config = db.save_configuration(config_data)
        return jsonify({
            "success": True,
            "configuration": saved_config
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route("/api/config", methods=["GET"])
def get_configs():
    try:
        configs = db.get_configurations()
        return jsonify({
            "success": True,
            "configurations": configs
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route("/api/config/<config_id>", methods=["DELETE"])
def delete_config(config_id):
    try:
        success = db.delete_configuration(config_id)
        return jsonify({
            "success": success
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route("/api/admin/settings", methods=["GET"])
def get_settings():
    try:
        settings = db.get_admin_settings()
        return jsonify({
            "success": True,
            "settings": settings
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route("/api/admin/settings", methods=["POST"])
def update_settings():
    try:
        new_settings = request.json or {}
        updated = db.update_admin_settings(new_settings)
        return jsonify({
            "success": True,
            "settings": updated
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

if __name__ == "__main__":
    # Run Flask server locally on port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)

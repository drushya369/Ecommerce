from flask import Flask, request, render_template_string

# ==============================================================================
# PHASE 1: THE BACKEND ENGINE - DATA DESCRIPTORS
# ==============================================================================
class NonNegativeNumber:
    """
    Advanced Data Descriptor protecting object properties from invalid states.
    Completely encapsulates validation logic away from the main class view.
    """
    def __set_name__(self, owner, name):
        # Converts 'price' to '_price' at startup to prevent infinite loop recursion
        self.private_name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.private_name)

    def __set__(self, instance, value):
        # Security Guard Rules: Validates inputs before updating object memory
        try:
            numeric_value = float(value)
        except (ValueError, TypeError):
            raise ValueError(f"Property '{self.private_name.strip('_')}' must be a valid numeric calculation!")

        if numeric_value < 0:
            raise ValueError(f"Data Boundary Failure: '{self.private_name.strip('_')}' cannot be negative!")
        
        setattr(instance, self.private_name, numeric_value)


class Product:
    # Binding our descriptors directly to the class variables
    price = NonNegativeNumber()
    stock = NonNegativeNumber()

    def __init__(self, name, price, stock):
        self.name = name
        self.price = price    # Instantly triggers __set__ in NonNegativeNumber
        self.stock = stock    # Instantly triggers __set__ in NonNegativeNumber

    def __str__(self):
        return f"Product Instance: {self.name} | Price: ${self.price:.2f} | Stock: {int(self.stock)}"


# ==============================================================================
# PHASE 2: THE FRONTEND ENGINE - UI LAYER (Pasted right inside Python!)
# ==============================================================================
app = Flask(__name__)

# This string holds your attractive, responsive HTML/CSS UI layout perfectly
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>E-Commerce Core Inventory Portal</title>
    <style>
        :root {
            --bg-color: #f8fafc;
            --card-bg: #ffffff;
            --primary: #4f46e5;
            --primary-hover: #4338ca;
            --text-dark: #0f172a;
            --text-light: #475569;
            --border: #e2e8f0;
            --success: #15803d;
            --success-bg: #dcfce7;
            --danger: #b91c1c;
            --danger-bg: #fee2e2;
        }

        body { 
            font-family: 'Segoe UI', system-ui, sans-serif; 
            background-color: var(--bg-color); 
            margin: 0; 
            padding: 16px; 
            display: flex; 
            justify-content: center; 
            align-items: center;
            min-height: 95vh;
        }

        .container { 
            background-color: var(--card-bg); 
            padding: 24px; 
            border-radius: 16px; 
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05); 
            width: 100%;
            max-width: 480px; 
            box-sizing: border-box;
        }

        h2 { 
            color: var(--text-dark); 
            border-bottom: 2px solid var(--border); 
            padding-bottom: 12px; 
            font-weight: 600;
            margin-top: 0;
            font-size: 1.4rem;
        }

        .form-group { margin-bottom: 16px; }
        
        label { 
            display: block; 
            margin-bottom: 6px; 
            font-weight: 500; 
            color: var(--text-light); 
            font-size: 0.95rem;
        }

        input { 
            width: 100%; 
            padding: 12px; 
            border: 1px solid var(--border); 
            border-radius: 8px; 
            box-sizing: border-box; 
            font-size: 16px; 
            color: var(--text-dark);
            background-color: #fafafa;
        }

        input:focus { 
            border-color: var(--primary); 
            background-color: #fff;
            outline: none; 
        }

        button { 
            background-color: var(--primary); 
            color: white; 
            border: none; 
            padding: 14px; 
            font-size: 16px; 
            font-weight: 600; 
            border-radius: 8px; 
            width: 100%; 
            cursor: pointer; 
            transition: background-color 0.2s; 
            margin-top: 10px;
        }

        button:hover { background-color: var(--primary-hover); }

        .alert { 
            padding: 14px; 
            border-radius: 8px; 
            margin-bottom: 20px; 
            font-weight: 500; 
            font-size: 0.9rem;
            line-height: 1.4;
        }
        .alert-success { background-color: var(--success-bg); color: var(--success); border: 1px solid #bbf7d0; }
        .alert-danger { background-color: var(--danger-bg); color: var(--danger); border: 1px solid #fecaca; }

        .system-status { 
            background-color: #f1f5f9; 
            border: 1px solid var(--border); 
            padding: 14px; 
            border-radius: 8px; 
            font-family: monospace; 
            font-size: 12px; 
            color: var(--text-light); 
            margin-top: 24px; 
            word-wrap: break-word; 
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>📦 Product Inventory Portal</h2>
        
        {% if status == 'success' %}
            <div class="alert alert-success">✅ <strong>State Compiled:</strong> Object initialized securely in memory.</div>
        {% elif status == 'error' %}
            <div class="alert alert-danger">🔒 <strong>Security Guard Blocked:</strong> {{ error_msg }}</div>
        {% endif %}

        <form method="POST" action="/">
            <div class="form-group">
                <label>Item Name</label>
                <input type="text" name="name" value="{{ prev_name }}" required placeholder="e.g., Mechanical Keyboard">
            </div>
            <div class="form-group">
                <label>Unit Price ($)</label>
                <input type="text" name="price" value="{{ prev_price }}" required placeholder="e.g., 59.99">
            </div>
            <div class="form-group">
                <label>Stock Quantity</label>
                <input type="number" name="stock" value="{{ prev_stock }}" required placeholder="e.g., 45">
            </div>
            <button type="submit">Verify & Submit</button>
        </form>

        {% if status == 'success' %}
            <div class="system-status">
                <strong>[Hidden Backend Memory State]</strong><br>
                {{ object_str }}<br><br>
                <strong>Instance Dict Space (__dict__):</strong><br>
                {{ object_dict }}
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

# ==============================================================================
# INTERACTION CONTROLLER & PORT CONFIGURATION
# ==============================================================================
@app.route("/", methods=["GET", "POST"])
def inventory_dashboard():
    status, error_msg, object_str, object_dict = None, "", "", ""
    prev_name, prev_price, prev_stock = "", "", ""

    if request.method == "POST":
        prev_name = request.form.get("name", "")
        prev_price = request.form.get("price", "")
        prev_stock = request.form.get("stock", "")

        try:
            # INSTANTIATION STEP: Triggers our internal validation descriptor logic
            new_item = Product(name=prev_name, price=prev_price, stock=prev_stock)
            status = "success"
            object_str = str(new_item)
            object_dict = str(new_item.__dict__)
        except ValueError as ex:
            status = "error"
            error_msg = str(ex)

    # Uses render_template_string to process the embedded layout variable directly
    return render_template_string(
        HTML_TEMPLATE, 
        status=status, error_msg=error_msg, 
        object_str=object_str, object_dict=object_dict,
        prev_name=prev_name, prev_price=prev_price, prev_stock=prev_stock
    )

if __name__ == "__main__":
    # Runs on port 9999 to guarantee no conflicting ghost background processes
    app.run(debug=True, port=9999)

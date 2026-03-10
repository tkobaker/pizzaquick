import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, g

app = Flask(__name__)
DATABASE = "pizzaquick.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_name TEXT NOT NULL,
            price INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total_price INTEGER NOT NULL,
            order_time TEXT NOT NULL
        )
    """)
    db.commit()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/order/<pizza>", methods=["GET", "POST"])
def order(pizza):
    pizza_data = {
        "margherita": {"name": "マルゲリータ", "price": 1200},
        "pepperoni": {"name": "ペパロニ", "price": 1300},
        "seafood": {"name": "シーフード", "price": 1500},
    }

    if pizza not in pizza_data:
        return "そのピザは存在しません"

    if request.method == "POST":
        quantity = int(request.form["quantity"])
        price = pizza_data[pizza]["price"]
        total_price = price * quantity
        order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db = get_db()
        db.execute(
            """
            INSERT INTO orders (pizza_name, price, quantity, total_price, order_time)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                pizza_data[pizza]["name"],
                price,
                quantity,
                total_price,
                order_time
            )
        )
        db.commit()

        return f"""
        <h1>注文完了</h1>
        <p>{pizza_data[pizza]["name"]} を {quantity} 個注文しました！</p>
        <p>合計金額: {total_price}円</p>
        <p><a href="/">メニューへ戻る</a></p>
        <p><a href="/orders">注文一覧を見る</a></p>
        """

    return render_template("order_form.html", pizza=pizza_data[pizza])


@app.route("/orders")
def orders():
    db = get_db()

    rows = db.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()

    total = db.execute(
        "SELECT SUM(total_price) AS grand_total FROM orders"
    ).fetchone()["grand_total"]

    if total is None:
        total = 0

    return render_template(
        "orders.html",
        orders=rows,
        total=total
    )


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
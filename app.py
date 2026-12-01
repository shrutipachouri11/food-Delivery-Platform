from flask import Flask, render_template, request, session, redirect, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Secret key from .env
app.secret_key = os.getenv("SECRET_KEY")


# MySQL Connection Function
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE", "food_delivery_db")
    )


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Signup Page
@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        # Password Hashing
        hashed_password = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
        INSERT INTO Customer
        (name, email, phone, password_hash)
        VALUES (%s, %s, %s, %s)
        """

        values = (name, email, phone, hashed_password)

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return "Signup Successful! Data Saved in Database."

    return render_template('signup.html')


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
        SELECT customer_id, name, password_hash
        FROM Customer
        WHERE email = %s
        """

        cursor.execute(query, (email,))
        customer = cursor.fetchone()

        cursor.close()
        connection.close()

        if customer and check_password_hash(customer[2], password):

            session['customer_id'] = customer[0]
            session['customer_name'] = customer[1]

            return redirect(url_for('home'))

        else:
            return render_template(
                'login.html',
                error="Invalid Email or Password"
            )

    return render_template('login.html')


if __name__ == '__main__':
    app.run(debug=False)
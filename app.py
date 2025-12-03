from flask import Flask, render_template, request, url_for, redirect
import otp_utils
import mysql.connector
import random
app = Flask(__name__)

mydb = mysql.connector.connect(
    host='localhost',
    user='root',
    password='Sowmya@2001',
    database='flask'
)

cursor=mydb.cursor(dictionary=True)

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():

    
    if request.method == 'POST':
        emp_id = request.form.get('empid') 
        password = request.form.get('password')

        cursor.execute("SELECT password, emp_id FROM employee WHERE emp_id = %s", (emp_id,)) 
        account = cursor.fetchone()

        if account and account['password']==password:
            return redirect(url_for('admin_dashboard'))
        else:
            error = "Invalid Employee ID or password."
        
        return render_template('admin_login.html', error=error)
    
    return render_template('admin_login.html')
@app.route("/admin")
def admin_dashboard():
    cursor.execute("SELECT mob_no, acc_no, name, balance FROM accounts")
    accounts_data = cursor.fetchall() 
    return render_template("admin.html", accounts=accounts_data)

@app.route('/admin_logout')
def admin_logout():
    return redirect(url_for('home'))

@app.route('/request_otp', methods=['POST'])
def request_otp():
    mob = request.form['mob']
    cursor.execute("SELECT * FROM accounts WHERE mob_no = %s", (mob,))
    account = cursor.fetchone()
    
    if account:
        otp = otp_utils.generate_otp()
        otp_utils.save_otp(mob, otp)
        stored_otp = otp_utils.get_stored_otp(mob)
        if stored_otp:
            return render_template(
            'login.html', 
            show_otp_form=True, 
            mobile=mob, 
            display_otp=stored_otp, 
            success_message=f"OTP sent to {mob}. Please verify."
        )
        return render_template('login.html', show_otp_form=True, mobile=mob)
    
    return render_template('login.html', error="Account not found. Please check your mobile number.")

@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    mob = request.form['mob']
    user_otp = request.form['otp']
    
    cursor.execute("SELECT * FROM accounts WHERE mob_no = %s", (mob,))
    account = cursor.fetchone()
    
    if account and otp_utils.verify_otp(mob, user_otp):
        return redirect(url_for('dashboard', acc_no=account['acc_no']))
    
    return render_template('login.html', error="Invalid or expired OTP. Please try again.")

@app.route('/index')
def index():
    return render_template('index.html')

def generate_unique_account_number():
    """Generate a unique 10-digit account number"""
    while True:
        acc_no = ''.join([str(random.randint(0, 9)) for _ in range(10)])
        cursor.execute("SELECT acc_no FROM accounts WHERE acc_no = %s", (acc_no,))
        if not cursor.fetchone():
            return acc_no

@app.route("/create", methods=["POST"])
def create_account():
    try:
        mob_no = request.form["mob_no"]
        name = request.form["name"]
        balance = int(request.form["balance"])
        
        if not mob_no or not name or not balance:
            return "All fields are required"
            
        cursor.execute("SELECT * FROM accounts WHERE mob_no = %s", (mob_no,))
        if cursor.fetchone():
            return """
            <script>
                alert('This mobile number is already registered!');
                window.location.href = '/index';
            </script>
            """
            
        acc_no = generate_unique_account_number()
        
        cursor.execute("INSERT INTO accounts (mob_no, acc_no, name, balance) VALUES (%s, %s, %s, %s)", 
                     (mob_no, acc_no, name, balance))
        mydb.commit()
        
        return """
        <script>
            alert('Account created successfully!\\nYour Account Number is: """ + acc_no + """\\nPlease save this number.');
            window.location.href = '/';
        </script>
        """
            
    except mysql.connector.Error as err:
        return f"Database error: {err}"
    except ValueError:
        return "Invalid balance amount"

@app.route("/dashboard/<acc_no>")
def dashboard(acc_no):
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    data = cursor.fetchone()
    if data:
        return render_template("dashboard.html", acc_no=acc_no, data=data)
    return "Account not found"

@app.route("/deposit/<acc_no>", methods=["POST"])
def deposit(acc_no):
    amount = int(request.form["amount"])
    cursor.execute("UPDATE accounts SET balance = balance + %s WHERE acc_no = %s", (amount, acc_no))
    mydb.commit()
    return redirect(url_for("dashboard", acc_no=acc_no))

@app.route('/withdraw/<acc_no>', methods=['POST'])
def Withdrawn(acc_no):
    amount = int(request.form['amount'])  
    cursor.execute("SELECT balance FROM accounts WHERE acc_no = %s", (acc_no,))
    balance=cursor.fetchone()
    if balance['balance'] >= amount:
        cursor.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, acc_no))
        mydb.commit()
        return redirect(url_for("dashboard", acc_no=acc_no))


@app.route("/delete/<acc_no>")
def delete(acc_no):
    cursor.execute("DELETE FROM accounts WHERE acc_no = %s", (acc_no,))
    mydb.commit()
    return redirect(url_for("home"))
   

if __name__=='__main__':
    app.run(debug=True)
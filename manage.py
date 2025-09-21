from flask import Flask,redirect,url_for,request,render_template
import psycopg2
from psycopg2.extras import DictCursor

app=Flask(__name__)

db_params = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": "5432"
}
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/products',methods=['GET'])
def products():
    return render_template('products.html')

@app.route('/tickets',methods=['GET'])
def tickets():
    return render_template('tickets.html')

@app.route('/createcustomer',methods=['GET'])
def createcustomer():
    return render_template('create.html')


@app.route('/customer_details/<int:cus_id>',methods=['GET'])
def customer_details(cus_id):
    customer=None
    with psycopg2.connect(**db_params) as conn:
        with conn.cursor(cursor_factory=DictCursor) as cursor:
            cursor.execute("select * from customer where cus_id=%s",(cus_id,))
            customer=cursor.fetchone()
    if customer:
        return render_template('customer_details.html', customer=customer)
    else:
        return "Customer not found.", 404
        
    
@app.route('/retrieve', methods=['POST'])
def retrieve():
    quick = request.form["quick"]
    customers = []
    column_names = []

    try:
        with psycopg2.connect(**db_params) as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                if quick.isdigit():
                    cursor.execute("SELECT cus_id,cus_name,cus_phone FROM customer WHERE cus_id = %s", (quick,))
                else:
                    cursor.execute("SELECT cus_id,cus_name,cus_phone FROM customer WHERE cus_name ILIKE %s", (f"%{quick}%",))

                customers = cursor.fetchall()
                if customers:
                    column_names = customers[0].keys()

    except (psycopg2.Error, Exception) as error:
        print(f"Database or other error: {error}") 
        return render_template('index.html', message="An error occurred while retrieving data.")
    return render_template('index.html', customers=customers, query=quick, column_names=column_names)
            
@app.route('/add_customer',methods=['POST'])
def add_customer():
    cus_id=request.form["id"]
    cus_name=request.form["name"]
    cus_age=request.form["age"]
    cus_phone=request.form["phone"]
    cus_adr=request.form["adr"]
    with psycopg2.connect(**db_params) as conn:
        with conn.cursor(cursor_factory=DictCursor) as cursor:
           cursor.execute(
                    "INSERT INTO customer (cus_id, cus_name, cus_age, cus_phone, cus_adr) VALUES (%s, %s, %s, %s, %s)",
                    (cus_id, cus_name, cus_age, cus_phone, cus_adr)
                )
           conn.commit()
    return render_template('successfull.html')



@app.route('/success',methods=['GET'])
def success():
    return render_template('successfull.html')

   

if __name__ == '__main__':
   app.run(debug=True)

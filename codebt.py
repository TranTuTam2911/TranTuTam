Python 3.13.5 (v3.13.5:6cb20a219a8, Jun 11 2025, 12:23:45) [Clang 16.0.0 (clang-1600.0.26.6)] on darwin
Enter "help" below or click "Help" above for more information.
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
import redis
import random
import time

app = Flask(__name__)

# Cấu hình cơ sở dữ liệu
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://username:password@localhost/ticketresell'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your_jwt_secret_key'

db = SQLAlchemy(app)
jwt = JWTManager(app)

# Kết nối Redis
redis_client = redis.StrictRedis(host='localhost', port=6379, db=0)

# Mô hình người dùng
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(15), unique=True, nullable=True)
    password = db.Column(db.String(200), nullable=False)
    is_email_verified = db.Column(db.Boolean, default=False)
    is_phone_verified = db.Column(db.Boolean, default=False)

# Đăng ký người dùng
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    new_user = User(email=data.get('email'), phone=data.get('phone'), password=data.get('password'))
    db.session.add(new_user)
    db.session.commit()
    
    # Gửi mã OTP qua email/SMS (giả lập)
    otp = random.randint(100000, 999999)
    redis_client.setex(f"otp:{new_user.phone}", 300, otp)  # Lưu OTP trong 5 phút
    print(f"OTP cho {new_user.phone}: {otp}")  # Thay thế bằng dịch vụ gửi SMS thực tế
    
    return jsonify({"message": "User  registered. OTP sent."}), 201

... # Xác thực số điện thoại
... @app.route('/verify_phone', methods=['POST'])
... def verify_phone():
...     data = request.json
...     user = User.query.filter_by(phone=data.get('phone')).first()
...     otp = data.get('otp')
...     
...     if user and redis_client.get(f"otp:{user.phone}") == otp.encode():
...         user.is_phone_verified = True
...         db.session.commit()
...         return jsonify({"message": "Phone verified successfully."}), 200
...     return jsonify({"message": "Invalid OTP."}), 400
... 
... # Đăng nhập
... @app.route('/login', methods=['POST'])
... def login():
...     data = request.json
...     user = User.query.filter_by(email=data.get('email')).first()
...     
...     if user and user.password == data.get('password'):
...         access_token = create_access_token(identity=user.id)
...         return jsonify(access_token=access_token), 200
...     return jsonify({"message": "Invalid credentials."}), 401
... 
... # Xác thực email
... @app.route('/verify_email', methods=['POST'])
... def verify_email():
...     data = request.json
...     user = User.query.filter_by(email=data.get('email')).first()
...     
...     # Giả lập xác thực email
...     user.is_email_verified = True
...     db.session.commit()
...     
...     return jsonify({"message": "Email verified successfully."}), 200
... 
... if __name__ == '__main__':
...     db.create_all()  # Tạo bảng nếu chưa tồn tại
...     app.run(debug=True)

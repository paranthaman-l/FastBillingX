# FastBillingX

# 🛒 AI Checkout Prototype

A fast prototype of a **computer-vision-powered checkout system**.  
It uses a **TensorFlow pretrained model** to detect retail items via a PC webcam, maintains a live cart on screen, logs detected items to a **FastAPI + MySQL backend**, and integrates a **Razorpay** payment gateway for checkout.

---

## 🚀 Features
- Real-time **item detection** using TensorFlow + OpenCV.
- **Live cart overlay**: updates item names, quantity, and running total.
- **FastAPI backend** for cart logging and checkout.
- **MySQL database** for storing detected items and transactions.
- **Secure Razorpay integration** (UPI / Cards).
- Environment variable handling via `.env` (keys and DB credentials).

---

## 📂 Repository Structure
```

.
├── vision_demo/
│   ├── detect.py          # TensorFlow inference + cart overlay + backend POST
│   ├── model/             # Pretrained TF model (SavedModel or .h5)
│   ├── labels.json        # Maps model labels → product names & prices
│   └── sample_images/     # Test images (optional)
│
├── backend_api/
│   ├── app.py             # FastAPI app (cart + Razorpay endpoints)
│   ├── db.py              # MySQL connection helper
│   ├── schemas.py         # Pydantic request/response models
│   └── requirements.txt   # Backend dependencies
│
├── payments_security/
│   └── payments_security.md  # Conceptual note on payments & privacy
│
├── .env.example           # Example environment file (DO NOT COMMIT real keys)
└── README.md              # Project documentation

````

---

## ⚙️ Requirements
- **OS**: Windows / Linux / macOS (PC)
- **Python**: 3.8+
- **Webcam**: Built-in or USB
- **Database**: MySQL
- **Razorpay**: Test account & API keys

---

## 🔑 Environment Variables
Create a `.env` file (based on `.env.example`):

```ini
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DB=checkout_db

RAZORPAY_KEY_ID=rzp_test_xxxxxxxxx
RAZORPAY_KEY_SECRET=sk_test_yyyyyyyyyyyy
````

⚠️ **Do not commit real `.env` files**. Keep keys safe.

---

## 🖥️ Setup & Run

### 1. Clone the repo

```bash
git clone https://github.com/your-username/ai-checkout-prototype.git
cd ai-checkout-prototype
```

---

### 2. Backend Setup (FastAPI + MySQL)

```bash
cd backend_api
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create DB & table in MySQL:

```sql
CREATE DATABASE checkout_db;
USE checkout_db;

CREATE TABLE cart_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  item VARCHAR(255),
  price DECIMAL(10,2),
  quantity INT DEFAULT 1,
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  order_id VARCHAR(255) NULL
);
```

Run the backend:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Key endpoints:

* `POST /cart` → Log an item
* `GET /cart` → List cart items
* `POST /create_order` → Razorpay order
* `POST /verify_payment` → Payment verification

---

### 3. Vision Demo (TensorFlow + OpenCV)

```bash
cd vision_demo
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run detection:

```bash
python detect.py --model model/saved_model --source 0 --backend-url http://127.0.0.1:8000
```

* `--source 0` → use PC webcam
* Detected items appear on screen + in backend DB.

---

## 🛒 labels.json Example

```json
{
  "banana": { "name": "Banana", "price": 10.0 },
  "apple": { "name": "Apple", "price": 25.0 },
  "milk_carton": { "name": "Milk 1L", "price": 60.0 },
  "water_bottle": { "name": "Mineral Water 1L", "price": 20.0 },
  "soap_bar": { "name": "Soap Bar", "price": 40.0 }
}
```

---

## 💳 Checkout Flow (Razorpay)

1. `detect.py` → computes total and calls backend.
2. Backend `/create_order` → Razorpay Orders API.
3. Client → Razorpay Checkout popup (test mode).
4. On success → `razorpay_order_id`, `payment_id`, `signature`.
5. Backend `/verify_payment` → validates HMAC signature.
6. Order saved in MySQL as *paid*.

---

## 🔐 Security Notes

* Secrets (`RAZORPAY_KEY_SECRET`, DB creds) stored in `.env`.
* Payments verified with HMAC (SHA-256).
* Use HTTPS in production.
* Store minimal data (item, price, time, order_id). No card/UPI details.

---

## 🎥 Demo Checklist

* Item detection with bounding boxes
* Cart overlay updates
* Checkout via Razorpay (test mode)
* DB entries visible in MySQL

---

## 🙌 Acknowledgements

* [TensorFlow](https://www.tensorflow.org/)
* [OpenCV](https://opencv.org/)
* [FastAPI](https://fastapi.tiangolo.com/)
* [Razorpay](https://razorpay.com/)

---

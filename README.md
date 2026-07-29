# Calculator Project (Flask + MySQL + HTML/CSS/JS)

## Setup Instructions

### 1. MySQL Setup
1. Start your MySQL Server (XAMPP / WAMP / MySQL Workbench / Command Line).
2. Open MySQL and run `schema.sql` or let Flask auto-create the database:
   ```sql
   CREATE DATABASE IF NOT EXISTS calculator_db;
   ```

### 2. Install Dependencies
Run the following command in terminal:
```bash
pip install -r requirements.txt
```

### 3. Configure Database Credentials
In `app.py`, update `DB_CONFIG` if your MySQL username or password is different:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # Put your MySQL password here
    'database': 'calculator_db',
    'port': 3306
}
```

### 4. Run the Flask Server
```bash
python app.py
```

### 5. Access Application
Open your browser and visit:
`http://127.0.0.1:5000`

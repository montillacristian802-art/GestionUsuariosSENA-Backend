from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from database import db
from flask_jwt_extended import JWTManager
import os

load_dotenv()

api = Flask(__name__)

api.config['UPLOAD_FOLDER'] = './static/fotos'

CORS(
    api,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://localhost:3000"
            ],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    }
)

# Variables de conexión a PostgreSQL
DB_USER = os.getenv("DB_USER")
DB_NAME = os.getenv("DB_NAME")
DB_PORT = os.getenv("DB_PORT")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")

api.config['SQLALCHEMY_DATABASE_URI'] = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode=require"

api.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configuración JWT
api.config['JWT_SECRET_KEY'] = os.getenv(
    'JWT_SECRET_KEY',
    'clave-secreta-jwt-extended-key'
)

# Inicializar conexiones
db.init_app(api)

jwt = JWTManager(api)

# Importar modelos para reconocer las tablas
from models import personaModel, usuarioModel

# Importar rutas
from routers.usuarioRouter import *

if __name__ == '__main__':

    with api.app_context():
        db.create_all()

    api.run(port=5000, host="0.0.0.0", debug=True)

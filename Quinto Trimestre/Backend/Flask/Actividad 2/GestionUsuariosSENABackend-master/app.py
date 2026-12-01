import os
from urllib.parse import quote_plus
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from database import db
from models import personaModel, usuarioModel

load_dotenv()

api = Flask(__name__)
CORS(api)

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "6543")
DB_NAME = os.getenv("DB_NAME", "postgres")

if not all([DB_USER, DB_PASSWORD, DB_HOST]):
    raise RuntimeError(
        "Faltan variables de entorno de base de datos (DB_USER, DB_PASSWORD, DB_HOST). "
        "Configúralas en .env (local) o en Environment (Render)."
    )

password_codificada = quote_plus(DB_PASSWORD)

api.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql+psycopg2://{DB_USER}:{password_codificada}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode=require"
)
api.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
api.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 300,
}
api.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "cambia-esta-clave-en-produccion")

db.init_app(api)
jwt = JWTManager(api)

# Registrar rutas después de inicializar api, db y jwt
from routers.usuarioRouter import *

@api.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "servicio": "GestionUsuariosSENABackend"}), 200

# Crea las tablas si no existen al iniciar (útil para Render con Gunicorn)
with api.app_context():
    db.create_all()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    api.run(host="0.0.0.0", port=port, debug=True)
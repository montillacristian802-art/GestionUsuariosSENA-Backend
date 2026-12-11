from flask import request, jsonify

from app import api

from flask_jwt_extended import create_access_token

from controllers.usuarioController import UsuarioController


# Registrar usuario
@api.route('/api/usuarios', methods=['POST'])
def registrarUsuario():

    if request.content_type and 'multipart/form-data' in request.content_type:

        data = request.form.to_dict()

        fileFoto = request.files.get('fileFoto')

    else:

        data = request.get_json() or {}

        fileFoto = None

    resultado, status_code = UsuarioController.registrarUsuario(
        data,
        fileFoto
    )

    return jsonify(resultado), status_code


# Iniciar sesión
@api.route('/api/auth/login', methods=['POST'])
def login():

    data = request.get_json() or {}

    username = data.get('username')

    password = data.get('password')

    if not username or not password:

        return jsonify({
            "error": "Se requiere username y password"
        }), 400

    resultado = UsuarioController.validarCredenciales(
        username,
        password
    )

    if isinstance(resultado, tuple):

        return jsonify(resultado[0]), resultado[1]

    usuario = resultado

    # Crear token JWT
    tokenAcceso = create_access_token(
        identity=str(usuario.idUsuario)
    )

    return jsonify({

        "mensaje": "Inicio de sesión exitoso",

        "tokenAcceso": tokenAcceso,

        "usuario": usuario.toDict()

    }), 200


# Recuperar contraseña
@api.route('/api/auth/recuperar-password', methods=['POST'])
def recuperarPassword():

    data = request.get_json() or {}

    correo = data.get('correo')

    if not correo:

        return jsonify({
            "error": "Se requiere el correo electrónico"
        }), 400

    resultado, status_code = UsuarioController.recuperarContrasena(
        correo
    )

    return jsonify(resultado), status_code


# Cambiar contraseña
@api.route('/api/auth/cambiar-password', methods=['POST'])
def cambiarPassword():

    data = request.get_json() or {}

    token = data.get('token')

    password = data.get('password')

    if not token or not password:

        return jsonify({
            "error": "Se requiere token y password"
        }), 400

    resultado, status_code = UsuarioController.cambiarContrasena(
        token,
        password
    )

    return jsonify(resultado), status_code
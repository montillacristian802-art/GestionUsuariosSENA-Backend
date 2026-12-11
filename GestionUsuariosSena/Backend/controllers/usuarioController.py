import os
import random
import string
import yagmail

from flask import current_app

from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature

from database import db

from models.personaModel import Persona
from models.usuarioModel import Usuario

from controllers.storageController import StorageController


class UsuarioController:

    # Generar contraseña temporal
    @staticmethod
    def generarPasswordTemporal(longitud=8):

        caracteres = string.ascii_letters + string.digits + "!@#$*"

        return "".join(random.choice(caracteres) for _ in range(longitud))


    # Enviar credenciales al correo electrónico
    @staticmethod
    def enviarCredencialesAlCorreo(destinatario, username, password):

        try:

            userCorreo = os.getenv('USERNAME_CORREO')
            passwordCorreo = os.getenv('PASSWORD_CORREO')

            if not userCorreo or not passwordCorreo:

                print("Credenciales de correo no configuradas")

                return False

            email = yagmail.SMTP(
                user=userCorreo,
                password=passwordCorreo
            )

            asunto = "Credenciales de Acceso - Sistema Gestión Usuarios Sena"

            mensaje = f"""
            Hola,

            Se ha registrado exitosamente en el sistema.

            Usuario: {username}

            Contraseña temporal: {password}

            Saludos,
            Sistema Gestión Usuarios Sena.
            """

            email.send(
                to=destinatario,
                subject=asunto,
                contents=mensaje
            )

            return True

        except Exception as e:

            print(f"Error al enviar correo: {str(e)}")

            return False


    # Registrar usuario
    @staticmethod
    def registrarUsuario(data, fileFoto=None):

        identificacion = data.get('identificacion')
        nombres = data.get('nombres')
        apellidos = data.get('apellidos')
        correo = data.get('correo')
        username = data.get('username')
        tipo = data.get('tipo')

        # Validar campos obligatorios
        if not all([identificacion, nombres, apellidos, correo, username, tipo]):

            return {
                "error": "Faltan campos obligatorios para el registro"
            }, 400

        # Validar identificación
        if Persona.query.filter_by(identificacion=identificacion).first():

            return {
                "error": "La identificación ya se encuentra registrada"
            }, 400

        # Validar correo
        if Persona.query.filter_by(correo=correo).first():

            return {
                "error": "El correo electrónico ya se encuentra registrado"
            }, 400

        # Validar username
        if Usuario.query.filter_by(username=username).first():

            return {
                "error": "El nombre de usuario ya existe"
            }, 400

        # Validar tipo de usuario
        if tipo not in ['Aprendiz', 'Instructor']:

            return {
                "error": "El tipo de usuario no es válido"
            }, 400

        # Procesar fotografía
        rutaFoto = None

        if fileFoto and fileFoto.filename:

            try:

                rutaFoto = StorageController.subirFotoUsuario(
                    fileFoto,
                    identificacion
                )

            except Exception as e:

                return {
                    "error": f"Error al subir la foto: {str(e)}"
                }, 500

        try:

            # Crear persona
            nuevaPersona = Persona(
                identificacion=identificacion,
                nombres=nombres,
                apellidos=apellidos,
                correo=correo,
                foto=rutaFoto
            )

            db.session.add(nuevaPersona)

            db.session.flush()

            # Generar contraseña temporal
            passwordTemporal = UsuarioController.generarPasswordTemporal()

            # Crear usuario
            nuevoUsuario = Usuario(
                idPersona=nuevaPersona.idPersona,
                username=username,
                tipo=tipo,
                estado='Activo'
            )

            # Cifrar contraseña
            nuevoUsuario.setPassword(passwordTemporal)

            db.session.add(nuevoUsuario)

            db.session.commit()

            # Enviar credenciales
            correoEnviado = UsuarioController.enviarCredencialesAlCorreo(
                correo,
                username,
                passwordTemporal
            )

            if correoEnviado:

                mensaje = "Usuario registrado exitosamente y credenciales enviadas por correo."

            else:

                mensaje = "Usuario registrado exitosamente, pero no fue posible enviar las credenciales."

            return {

                "mensaje": mensaje,

                "correoEnviado": correoEnviado,

                "usuario": nuevoUsuario.toDict()

            }, 201

        except Exception as e:

            db.session.rollback()

            return {
                "error": f"Error interno al registrar usuario: {str(e)}"
            }, 500


    # Validar credenciales de inicio de sesión
    @staticmethod
    def validarCredenciales(username, password):

        usuario = Usuario.query.filter_by(username=username).first()

        if not usuario or not usuario.verificarPassword(password):

            return {
                "error": "Credenciales inválidas"
            }, 401

        if usuario.estado != 'Activo':

            return {
                "error": "El usuario se encuentra inactivo"
            }, 403

        return usuario


    # Generar token para recuperar contraseña
    @staticmethod
    def generarTokenRecuperacion(idUsuario):

        serializer = URLSafeTimedSerializer(
            current_app.config['JWT_SECRET_KEY']
        )

        token = serializer.dumps(
            idUsuario,
            salt='recuperar-contrasena'
        )

        return token


    # Enviar correo para recuperar contraseña
    @staticmethod
    def enviarCorreoRecuperacion(destinatario, token):

        try:

            userCorreo = os.getenv('USERNAME_CORREO')
            passwordCorreo = os.getenv('PASSWORD_CORREO')

            frontendUrl = os.getenv(
                'FRONTEND_URL',
                'http://localhost:5173'
            )

            if not userCorreo or not passwordCorreo:

                return False

            enlace = f"{frontendUrl}/cambiar-contrasena?token={token}"

            email = yagmail.SMTP(
                user=userCorreo,
                password=passwordCorreo
            )

            asunto = "Recuperar contraseña"

            mensaje = f"""
            Hola,

            Hemos recibido una solicitud para recuperar tu contraseña.

            Ingresa al siguiente enlace para cambiarla:

            {enlace}

            El enlace tiene una duración de 30 minutos.

            Saludos,
            Sistema Gestión Usuarios Sena.
            """

            email.send(
                to=destinatario,
                subject=asunto,
                contents=mensaje
            )

            return True

        except Exception as e:

            print(f"Error al enviar correo: {str(e)}")

            return False


    # Recuperar contraseña
    @staticmethod
    def recuperarContrasena(correo):

        persona = Persona.query.filter_by(
            correo=correo
        ).first()

        if not persona:

            return {
                "error": "El correo no se encuentra registrado"
            }, 404

        usuario = Usuario.query.filter_by(
            idPersona=persona.idPersona
        ).first()

        if not usuario:

            return {
                "error": "No se encontró un usuario asociado al correo"
            }, 404

        token = UsuarioController.generarTokenRecuperacion(
            usuario.idUsuario
        )

        correoEnviado = UsuarioController.enviarCorreoRecuperacion(
            correo,
            token
        )

        if correoEnviado:

            return {
                "mensaje": "Se envió un enlace para recuperar la contraseña"
            }, 200

        return {
            "error": "No fue posible enviar el correo"
        }, 500


    # Cambiar contraseña
    @staticmethod
    def cambiarContrasena(token, password):

        serializer = URLSafeTimedSerializer(
            current_app.config['JWT_SECRET_KEY']
        )

        try:

            idUsuario = serializer.loads(
                token,
                salt='recuperar-contrasena',
                max_age=1800
            )

        except SignatureExpired:

            return {
                "error": "El enlace ha expirado"
            }, 400

        except BadSignature:

            return {
                "error": "El enlace no es válido"
            }, 400

        usuario = Usuario.query.filter_by(
            idUsuario=idUsuario
        ).first()

        if not usuario:

            return {
                "error": "Usuario no encontrado"
            }, 404

        if len(password) < 6:

            return {
                "error": "La contraseña debe tener mínimo 6 caracteres"
            }, 400

        # Cifrar nueva contraseña
        usuario.setPassword(password)

        db.session.commit()

        return {
            "mensaje": "Contraseña actualizada correctamente"
        }, 200
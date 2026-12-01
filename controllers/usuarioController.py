import os
import random
import string
import yagmail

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

                print("Advertencia: Credenciales de correo no configuradas en .env")

                return False

            # Conectar con Gmail
            email = yagmail.SMTP(
                user=userCorreo,
                password=passwordCorreo
            )

            asunto = "Credenciales de Acceso - Sistema Gestión Usuarios Sena"

            mensaje = f"""
            Hola,

            Se ha registrado exitosamente en el sistema Gestión Usuarios Sena.

            Para ingresar al sistema tenga en cuenta las siguientes credenciales:

            Usuario: {username}

            Contraseña temporal: {password}

            Por favor, ingresa a la plataforma y cambia tu contraseña.

            Saludos,
            Sistema Gestión Usuarios Sena.
            """

            # Enviar correo
            email.send(
                to=destinatario,
                subject=asunto,
                contents=mensaje
            )

            print(f"Credenciales enviadas correctamente a: {destinatario}")

            return True

        except Exception as e:

            print(f"Error al enviar correo con yagmail: {str(e)}")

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
                "error": "El nombre de usuario (username) ya existe"
            }, 400

        # Validar tipo de usuario
        if tipo not in ['Aprendiz', 'Instructor']:

            return {
                "error": "El tipo de usuario no es válido"
            }, 400

        # Procesar fotografía opcional
        rutaFoto = None

        if fileFoto and fileFoto.filename:

            try:

                rutaFoto = StorageController.subirFotoUsuario(
                    fileFoto,
                    identificacion
                )

            except Exception as e:

                return {
                    "error": f"Error al subir la foto a Supabase Storage: {str(e)}"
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

            # Enviar credenciales al correo
            correoEnviado = UsuarioController.enviarCredencialesAlCorreo(
                correo,
                username,
                passwordTemporal
            )

            if correoEnviado:

                mensaje = "Usuario registrado exitosamente y credenciales enviadas por correo."

            else:

                mensaje = "Usuario registrado exitosamente, pero no fue posible enviar las credenciales al correo."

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
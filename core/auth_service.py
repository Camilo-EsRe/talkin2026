from data.user_repository import UserRepository
from data.database_manager import get_connection

class AuthService:
    @staticmethod
    def login(email, password):
        user = UserRepository.get_user_by_email(email)
        
        if user:
            # Verificamos si la contraseña coincide
            if user['password_usuario'] == password:
                return {"success": True, "user": user}
            else:
                return {"success": False, "message": "Contraseña incorrecta."}
        
        return {"success": False, "message": "El usuario no existe."}

    @staticmethod
    def register_user(nombres, apellidos, telefono, correo, password):
        try:
            connection = get_connection()
            if connection:
                cursor = connection.cursor()
                # Sentencia SQL para insertar el nuevo usuario
                query = """
                    INSERT INTO usuarios (nombres, apellidos, telefono, correo_usuario, password_usuario) 
                    VALUES (%s, %s, %s, %s, %s)
                """
                values = (nombres, apellidos, telefono, correo, password)
                
                cursor.execute(query, values)
                connection.commit() # ¡Muy importante para que se guarden los cambios!
                
                cursor.close()
                connection.close()
                return {"success": True, "message": "Usuario registrado correctamente"}
            
            return {"success": False, "message": "No hay conexión con la base de datos"}
            
        except Exception as e:
            return {"success": False, "message": f"Error al registrar: {str(e)}"}
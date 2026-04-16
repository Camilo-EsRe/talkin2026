from data.database_manager import get_connection

class UserRepository:
    @staticmethod
    def get_user_by_email(email):
        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            sql = "SELECT * FROM usuarios WHERE correo_usuario = %s"
            cursor.execute(sql, (email,))
            user_data = cursor.fetchone()
            conn.close()
            return user_data
        return None

    @staticmethod
    def actualizar_puntos_db(user_id, nuevos_puntos, bono_estado=None):
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            if bono_estado is not None:
                sql = "UPDATE usuarios SET puntos = %s, bono_reclamado = %s WHERE id_usuario = %s"
                cursor.execute(sql, (nuevos_puntos, bono_estado, user_id))
            else:
                sql = "UPDATE usuarios SET puntos = %s WHERE id_usuario = %s"
                cursor.execute(sql, (nuevos_puntos, user_id))
            conn.commit()
            conn.close()
            return True
        return False

    @staticmethod
    def get_all_users():
        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            # Traemos todos los datos necesarios para la tabla del admin
            sql = "SELECT nombres, correo_usuario, puntos, bono_reclamado FROM usuarios WHERE es_admin = 0 ORDER BY puntos DESC"
            cursor.execute(sql)
            usuarios = cursor.fetchall()
            conn.close()
            return usuarios
        return []

    @staticmethod
    def get_all_products():
        """
        Obtiene la lista completa de productos desde la base de datos
        para mostrarla en el panel de administrador.
        """
        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                sql = "SELECT id_producto,marca, nombre_producto, cantidad_inicial, cantidad_actual, puntos_requeridos FROM productos"
                cursor.execute(sql)
                productos = cursor.fetchall()
                return productos
            except Exception as e:
                print(f"Error al obtener productos: {e}")
                return []
            finally:
                conn.close()
        return []
    
    @staticmethod
    def redimir_premio_admin(email, producto_id):
        conn = get_connection()
        if not conn: return False, "Error de conexión"
        
        try:
            cursor = conn.cursor(dictionary=True)
            
            # 1. Obtener datos del usuario y del producto
            cursor.execute("SELECT id_usuario, puntos FROM usuarios WHERE correo_usuario = %s", (email,))
            user = cursor.fetchone()
            cursor.execute("SELECT marca, puntos_requeridos, cantidad_actual FROM productos WHERE id_producto = %s", (producto_id,))
            prod = cursor.fetchone()

            if not user: return False, "Usuario no encontrado"
            if not prod: return False, "Premio no encontrado"
            if prod['cantidad_actual'] <= 0: return False, "Premio sin stock"
            if user['puntos'] < prod['puntos_requeridos']: return False, "Puntos insuficientes"

            # 2. Verificar si ya redimió esa marca
            sql_check = "SELECT COUNT(*) as total FROM redenciones r JOIN productos p ON r.id_producto = p.id_producto WHERE r.id_usuario = %s AND p.marca = %s"
            cursor.execute(sql_check, (user['id_usuario'], prod['marca']))
            if cursor.fetchone()['total'] > 0:
                return False, "El usuario ya redimió un premio de esta marca"

            # 3. Ejecutar Redención
            # Restar puntos
            cursor.execute("UPDATE usuarios SET puntos = puntos - %s WHERE id_usuario = %s", (prod['puntos_requeridos'], user['id_usuario']))
            # Restar stock
            cursor.execute("UPDATE productos SET cantidad_actual = cantidad_actual - 1 WHERE id_producto = %s", (producto_id,))
            # Registrar (Asegúrate de tener la tabla 'redenciones' creada)
            cursor.execute("INSERT INTO redenciones (id_usuario, id_producto) VALUES (%s, %s)", (user['id_usuario'], producto_id))
            
            conn.commit()
            return True, "¡Redención exitosa!"
        except Exception as e:
            conn.rollback()
            return False, f"Error: {str(e)}"
        finally:
            conn.close()
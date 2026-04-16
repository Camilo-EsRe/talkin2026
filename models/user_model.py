class User:
    def __init__(self, id_usuario, nombres, apellidos, correo, puntos=0, bono_reclamado=0, es_admin=0):
        self.id = id_usuario
        self.nombres = nombres
        self.apellidos = apellidos
        self.correo = correo
        self.puntos = puntos
        self.bono_reclamado = bono_reclamado  # 0 = No, 1 = Sí
        self.es_admin = es_admin              # 0 = Usuario, 1 = Admin

    @staticmethod
    def from_dict(data):
        if not data: return None
        return User(
            id_usuario=data.get('id_usuario'),
            nombres=data.get('nombres_usuario'),
            apellidos=data.get('apellidos_usuario'),
            correo=data.get('correo_usuario'),
            puntos=data.get('puntos', 0),
            bono_reclamado=data.get('bono_reclamado', 0),
            es_admin=data.get('es_admin', 0)
        )
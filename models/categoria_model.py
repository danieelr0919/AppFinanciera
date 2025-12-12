from database import DataBase

class CategoriaModel:
    def __init__(self):
        self.db = DataBase()
        
    def crear_categoria(self, nombre, tipo):
        if not nombre or not nombre.strip():
            return (False, "El nombre de la categoría es requerido")
        
        if not tipo or not tipo.strip():
            return (False, "El tipo de la categoría es requerido")
        
        if tipo not in ["ingreso", "gasto"]:
            return (False, "El tipo de la categoría debe ser 'ingreso' o 'gasto'")
        
        resultado = self.db.agregar_categoria(nombre, tipo)
        if resultado:
            return (True, resultado)
        else:
            return (False, "Error al crear la categoría en la base de datos")
    
    def obtener_todas(self):
        return self.db.obtener_categorias()
    
    def editar_categoria(self, id, nombre, tipo):
        return self.db.editar_categoria(id, nombre, tipo)
    
    def eliminar_categoria(self, id):
        return self.db.eliminar_categoria(id)
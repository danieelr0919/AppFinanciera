from database import DataBase

class PresupuestoModel:
    def __init__(self):
        self.db = DataBase()

    def crear(self, categoria_id, limite, fecha):
        if limite <= 0:
            return False, "El límite debe ser mayor a 0."

        # Aceptar tanto formato YYYY-MM como YYYY-MM-DD
        if len(fecha) != 7 and len(fecha) != 10:
            return False, "La fecha debe tener formato YYYY-MM o YYYY-MM-DD."

        result = self.db.agregar_presupuesto(categoria_id, limite, fecha)
        return (True, result) if result else (False, "Error al crear el presupuesto.")

    def obtener_todos(self):
        return self.db.obtener_presupuestos()

    def obtener_actual(self, categoria_id, mes_año):
        return self.db.obtener_presupuesto_actual(categoria_id, mes_año)

    def editar(self, id, limite):
        return self.db.editar_presupuesto(id, limite)

    def eliminar(self, id):
        return self.db.eliminar_presupuesto(id)

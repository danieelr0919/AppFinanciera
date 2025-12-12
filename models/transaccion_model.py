from database import DataBase
from datetime import datetime

class TransaccionModel:
    def __init__(self):
        self.db = DataBase()

    def crear(self, tipo, monto, fecha, descripcion, fuente, categoria_id):
        if tipo not in ["ingreso", "gasto"]:
            return False, "El tipo debe ser ingreso o gasto."

        if monto <= 0:
            return False, "El monto debe ser mayor a 0."

        try:
            fecha = datetime.strptime(fecha, "%Y-%m-%d")
        except:
            return False, "La fecha no tiene el formato correcto (YYYY-MM-DD)."

        self.db.registrar_transaccion(tipo, monto, fecha, descripcion, fuente, categoria_id)
        return True, "Transacción registrada correctamente."

    def obtener_todas(self):
        return self.db.obtener_transacciones()

    def editar(self, id, tipo, monto, fecha, descripcion, fuente, categoria_id):
        return self.db.editar_transaccion(id, tipo, monto, fecha, descripcion, fuente, categoria_id)

    def eliminar(self, id):
        return self.db.eliminar_transaccion(id)

from database import DataBase

class AlertaModel:
    def __init__(self):
        self.db = DataBase()

    def obtener_todas(self):
        return self.db.obtener_alertas()

    def marcar_vista(self, id):
        return self.db.marcar_alerta_como_vista(id)

    def eliminar(self, id):
        return self.db.eliminar_alerta(id)

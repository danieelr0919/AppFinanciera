import mysql.connector
from mysql.connector import Error
from datetime import datetime


class DataBase:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host="localhost",
                database="finanzas_app",
                user="root",
                password=''
            )
            if self.connection.is_connected():
                print("Conexión exitosa a la base de datos")
        except Error as e:
            print(f"Error al conectar a la base de datos: {e}")
            self.connection = None

    def get_connection(self):
        if self.connection is None or not self.connection.is_connected():
            self.connect()
            return self.connection
        return self.connection

    def close_connection(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Conexion a la base de datos cerrada")

    def obtener_resumen_mes_actual(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            # Obtener mes actual usando NOW() de MySQL para evitar problemas de zona horaria
            # Consulta para total ingresos del mes actual
            sql_ingresos = """
                SELECT COALESCE(SUM(monto), 0) as total
                FROM transacciones
                WHERE tipo = 'ingreso'
                AND DATE_FORMAT(fecha, '%Y-%m') = DATE_FORMAT(NOW(), '%Y-%m')
            """

            # Consulta para total gastos del mes actual
            sql_gastos = """
                SELECT COALESCE(SUM(monto), 0) as total
                FROM transacciones
                WHERE tipo = 'gasto'
                AND DATE_FORMAT(fecha, '%Y-%m') = DATE_FORMAT(NOW(), '%Y-%m')
            """

            cursor.execute(sql_ingresos)
            resultado_ingresos = cursor.fetchone()
            total_ingresos = resultado_ingresos['total'] if resultado_ingresos else 0
            
            cursor.execute(sql_gastos)
            resultado_gastos = cursor.fetchone()
            total_gastos = resultado_gastos['total'] if resultado_gastos else 0
            
            cursor.close()
            
            return {
                "ingresos": float(total_ingresos),
                "gastos": float(total_gastos)
            }
        except Error as e:
            print(f"Error al obtener el resumen del mes actual: {e}")
            return None

    def obtener_saldo_actual(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            # Suma de todos los ingresos y gastos
            sql_ingresos = "SELECT COALESCE(SUM(monto), 0) as total from transacciones where tipo = 'ingreso'"
            
            cursor.execute(sql_ingresos)
            
            total_ingresos = float(cursor.fetchone()['total'])
            
            # Suma de todos los gastos sin filtrar por mes
            sql_gastos = "SELECT COALESCE(SUM(monto), 0) as total from transacciones where tipo = 'gasto'"
            
            cursor.execute(sql_gastos)
            total_gastos = float(cursor.fetchone()['total'])
            
            cursor.close()
            
            # Calcular Saldo (ingresos - gastos)
            saldo = total_ingresos - total_gastos
            return saldo
            
        except Error as e:
            print(f"Error al obtener el saldo actual: {e}")
            return None
    
    def obtener_ultimas_transacciones(self, limite=5):
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            sql = """
                SELECT 
                    t.id,
                    t.tipo,
                    t.monto,
                    t.fecha,
                    t.descripcion,
                    t.fuente,
                    c.nombre as categoria_nombre
                FROM transacciones t
                LEFT JOIN categorias c ON t.categoria_id = c.id
                ORDER BY t.fecha DESC
                LIMIT %s
            """
            
            cursor.execute(sql, (limite,))
            transacciones = cursor.fetchall()
            cursor.close()
            
            return transacciones
        except Error as e:
            print(f"Error al obtener las últimas transacciones: {e}")
            return None
    
    def obtener_datos_mensuales(self, meses=6):
        """Obtiene ingresos y gastos de los últimos N meses para gráfico de línea"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = """
                SELECT 
                    DATE_FORMAT(fecha, '%Y-%m') as mes,
                    SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END) as ingresos,
                    SUM(CASE WHEN tipo = 'gasto' THEN monto ELSE 0 END) as gastos
                FROM transacciones
                WHERE fecha >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
                GROUP BY DATE_FORMAT(fecha, '%Y-%m')
                ORDER BY mes ASC
            """
            cursor.execute(sql, (meses,))
            datos = cursor.fetchall()
            cursor.close()
            return datos
        except Error as e:
            print(f"Error al obtener datos mensuales: {e}")
            return []
    
    def obtener_mes_actual(self):
        """Obtiene el mes actual en formato YYYY-MM usando la fecha de la base de datos"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            # Usar NOW() en lugar de CURDATE() para obtener la fecha y hora actual del servidor
            sql = "SELECT DATE_FORMAT(NOW(), '%Y-%m') as mes_actual"
            cursor.execute(sql)
            resultado = cursor.fetchone()
            mes = resultado['mes_actual'] if resultado else None
            cursor.close()
            
            # Verificar que el mes sea válido (formato YYYY-MM)
            if mes and len(mes) == 7 and mes[4] == '-':
                return mes
            else:
                # Si hay algún problema, usar la fecha de Python como fallback
                return datetime.now().strftime("%Y-%m")
        except Error as e:
            print(f"Error al obtener el mes actual: {e}")
            return datetime.now().strftime("%Y-%m")
    
    def obtener_gastos_por_categoria(self, mes_año=None):
        """Obtiene total de gastos por categoría para gráfico de pastel"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            if mes_año:
                sql = """
                    SELECT 
                        c.nombre as categoria,
                        COALESCE(SUM(t.monto), 0) as total
                    FROM categorias c
                    LEFT JOIN transacciones t ON c.id = t.categoria_id 
                        AND t.tipo = 'gasto'
                        AND DATE_FORMAT(t.fecha, '%Y-%m') = %s
                    WHERE c.tipo = 'gasto'
                    GROUP BY c.id, c.nombre
                    HAVING total > 0
                    ORDER BY total DESC
                """
                cursor.execute(sql, (mes_año,))
            else:
                sql = """
                    SELECT 
                        c.nombre as categoria,
                        COALESCE(SUM(t.monto), 0) as total
                    FROM categorias c
                    LEFT JOIN transacciones t ON c.id = t.categoria_id 
                        AND t.tipo = 'gasto'
                    WHERE c.tipo = 'gasto'
                    GROUP BY c.id, c.nombre
                    HAVING total > 0
                    ORDER BY total DESC
                """
                cursor.execute(sql)
            datos = cursor.fetchall()
            cursor.close()
            return datos
        except Error as e:
            print(f"Error al obtener gastos por categoría: {e}")
            return []
    
    def obtener_ingresos_vs_gastos_mensuales(self, meses=6):
        """Obtiene ingresos y gastos por mes para BarChart"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = """
                SELECT 
                    DATE_FORMAT(fecha, '%Y-%m') as mes,
                    SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END) as ingresos,
                    SUM(CASE WHEN tipo = 'gasto' THEN monto ELSE 0 END) as gastos
                FROM transacciones
                WHERE fecha >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
                GROUP BY DATE_FORMAT(fecha, '%Y-%m')
                ORDER BY mes ASC
            """
            cursor.execute(sql, (meses,))
            datos = cursor.fetchall()
            cursor.close()
            return datos
        except Error as e:
            print(f"Error al obtener ingresos vs gastos mensuales: {e}")
            return []
        
    # CRUD Categorias
    def agregar_categoria(self, nombre, tipo):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "INSERT INTO categorias (nombre, tipo) VALUES (%s, %s)"
            cursor.execute(sql, (nombre, tipo))
            self.connection.commit()
            id_categoria = cursor.lastrowid
            cursor.close()
            return id_categoria
        except Error as e:
            print(f"Error al agregar la categoría: {e}")
            return None
        
        
    def obtener_categorias(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "SELECT id, nombre, tipo FROM categorias"
            cursor.execute(sql)
            categorias = cursor.fetchall()
            cursor.close()
            return categorias
            
        except Error as e:
            print(f"Error al obtener las categorías: {e}")
            return None

    def editar_categoria(self, id, nombre, tipo):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "UPDATE categorias SET nombre = %s, tipo = %s WHERE id = %s"
            cursor.execute(sql, (nombre, tipo, id))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error al editar la categoría: {e}")
            return None
        
    def eliminar_categoria(self, id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "DELETE FROM categorias WHERE id = %s"
            cursor.execute(sql, (id,))
            filas_afectadas = cursor.rowcount
            self.connection.commit()
            cursor.close()
            return filas_afectadas > 0
        except Error as e:
            print(f"Error al eliminar la categoría: {e}")
            return False
        
    # CRUD Transacciones
    def registrar_transaccion(self, tipo, monto, fecha, descripcion, fuente, categoria_id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "INSERT INTO transacciones (tipo, monto, fecha, descripcion, fuente, categoria_id) VALUES (%s, %s, %s, %s, %s, %s)"
            cursor.execute(sql, (tipo, monto, fecha, descripcion, fuente, categoria_id))
            self.connection.commit()
            id_transaccion = cursor.lastrowid
            cursor.close()
            
            # SI es gasto: Verificacion del presupuesto automático
            if tipo == 'gasto':
                mes_año = fecha.strftime("%Y-%m") if hasattr(fecha, "strftime") else fecha[:7]
                self.verificar_presupuesto(categoria_id, mes_año)
            
            return id_transaccion
        
        except Error as e:
            print(f"Error al registrar la transacción: {e}")
            return None
        
    def obtener_transacciones(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = """
                SELECT 
                    t.id,
                    t.tipo,
                    t.monto,
                    t.fecha,
                    t.descripcion,
                    t.fuente,
                    t.categoria_id,
                    c.nombre as categoria_nombre
                FROM transacciones t
                LEFT JOIN categorias c ON t.categoria_id = c.id
                ORDER BY t.fecha DESC
            """
            cursor.execute(sql)
            transacciones = cursor.fetchall()
            cursor.close()
            return transacciones
        except Error as e:
            print(f"Error al obtener las transacciones: {e}")
            return None
        
    def editar_transaccion(self, id, tipo, monto, fecha, descripcion, fuente, categoria_id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "UPDATE transacciones SET tipo = %s, monto = %s, fecha = %s, descripcion = %s, fuente = %s, categoria_id = %s WHERE id = %s"
            cursor.execute(sql, (tipo, monto, fecha, descripcion, fuente, categoria_id, id))
            self.connection.commit()
            cursor.close()
            
            # SI es gasto: Verificacion del presupuesto automático
            if tipo == 'gasto':
                mes_año = fecha.strftime("%Y-%m") if hasattr(fecha, "strftime") else fecha[:7]
                self.verificar_presupuesto(categoria_id, mes_año)
                
            return True
        
        
        except Error as e:
            print(f"Error al editar la transacción: {e}")
            return None
        
    def eliminar_transaccion(self, id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "DELETE FROM transacciones WHERE id = %s"
            cursor.execute(sql, (id,))
            filas_afectadas = cursor.rowcount
            self.connection.commit()
            cursor.close()
            return filas_afectadas > 0
        except Error as e:
            print(f"Error al eliminar la transacción: {e}")
            return False
        
    # CRUD Presupuestos
    def agregar_presupuesto(self, categoria_id, limite, mes_año):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "INSERT INTO presupuestos (categoria_id, limite, mes_año) VALUES (%s, %s, %s)"
            cursor.execute(sql, (categoria_id, limite, mes_año))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error al agregar el presupuesto: {e}")
            return None
        
    def obtener_presupuestos(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = """
                SELECT 
                    p.id,
                    p.categoria_id,
                    p.limite,
                    p.mes_año,
                    c.nombre as categoria_nombre,
                    c.tipo as categoria_tipo
                FROM presupuestos p
                JOIN categorias c ON p.categoria_id = c.id
                ORDER BY p.mes_año DESC
            """
            cursor.execute(sql)
            presupuestos = cursor.fetchall()
            cursor.close()
            return presupuestos
        except Error as e:
            print(f"Error al obtener los presupuestos: {e}")
            return None
        
    def obtener_presupuesto_actual(self, categoria_id, mes_año):
        try:
            cursor = self.connection.cursor(dictionary=True)
            # Extraer solo el mes (YYYY-MM) si la fecha es completa (YYYY-MM-DD)
            mes_comparar = mes_año[:7] if len(mes_año) >= 7 else mes_año
            # Comparar usando DATE_FORMAT para manejar tanto YYYY-MM como YYYY-MM-DD
            sql = "SELECT id, categoria_id, limite, mes_año FROM presupuestos WHERE categoria_id = %s AND DATE_FORMAT(mes_año, '%Y-%m') = %s"
            cursor.execute(sql, (categoria_id, mes_comparar))
            presupuesto = cursor.fetchone()
            cursor.close()
            return presupuesto
        except Error as e:
            print(f"Error al obtener el presupuesto actual: {e}")
            return None
        
    def editar_presupuesto(self, id, limite):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "UPDATE presupuestos SET limite = %s WHERE id = %s"
            cursor.execute(sql, (limite, id))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error al editar el presupuesto: {e}")
            return None
        
    def eliminar_presupuesto(self, id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "DELETE FROM presupuestos WHERE id = %s"
            cursor.execute(sql, (id,))
            filas_afectadas = cursor.rowcount
            self.connection.commit()
            cursor.close()
            return filas_afectadas > 0
        except Error as e:
            print(f"Error al eliminar el presupuesto: {e}")
            return False
        
    def obtener_total_gastos_mes(self, categoria_id, mes_año):
        try:
            cursor = self.connection.cursor(dictionary=True)
            # Extraer solo el mes (YYYY-MM) si la fecha es completa (YYYY-MM-DD)
            mes_comparar = mes_año[:7] if len(mes_año) >= 7 else mes_año
            sql = "SELECT COALESCE(SUM(monto), 0) as total FROM transacciones WHERE categoria_id = %s AND tipo = 'gasto' AND DATE_FORMAT(fecha, '%Y-%m') = %s"
            cursor.execute(sql, (categoria_id, mes_comparar))
            total = cursor.fetchone()['total']
            cursor.close()
            return total
        except Error as e:
            print(f"Error al obtener el total de gastos del mes: {e}")
            return None
        
    # CRUD Alertas
    def crear_alerta(self, categoria_id, presupuesto_id, tipo, mensaje):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "INSERT INTO alertas (categoria_id, presupuesto_id, tipo, mensaje) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (categoria_id, presupuesto_id, tipo, mensaje))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error al crear la alerta: {e}")
            return None


    def obtener_alertas(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = """
                SELECT 
                    a.id,
                    a.categoria_id,
                    c.nombre AS categoria_nombre,
                    a.presupuesto_id,
                    a.tipo,
                    a.mensaje,
                    a.vista,
                    a.fecha
                FROM alertas a
                JOIN categorias c ON a.categoria_id = c.id
                ORDER BY a.fecha DESC
        """
            cursor.execute(sql)
            alertas = cursor.fetchall()
            cursor.close()
            return alertas
        except Error as e:
            print(f"Error al obtener las alertas: {e}")
            return None
        
    def marcar_alerta_como_vista(self, id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "UPDATE alertas SET vista = TRUE WHERE id = %s"
            cursor.execute(sql, (id,))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error al marcar la alerta como vista: {e}")
            return None
    def eliminar_alerta(self, id):
        try:
            cursor = self.connection.cursor(dictionary=True)
            sql = "DELETE FROM alertas WHERE id = %s"
            cursor.execute(sql, (id,))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error al eliminar la alerta: {e}")
            return None
    
    def verificar_presupuesto(self, categoria_id, mes_año):
        try:
            cursor = self.connection.cursor(dictionary=True)
            # Extraer solo el mes (YYYY-MM) si la fecha es completa (YYYY-MM-DD)
            mes_comparar = mes_año[:7] if len(mes_año) >= 7 else mes_año
            # Comparar usando DATE_FORMAT para manejar tanto YYYY-MM como YYYY-MM-DD
            sql = "SELECT * FROM presupuestos WHERE categoria_id = %s AND DATE_FORMAT(mes_año, '%Y-%m') = %s"
            cursor.execute(sql, (categoria_id, mes_comparar))
            presupuesto = cursor.fetchone()
            cursor.close()
            
            if not presupuesto:
                return False
            
            limite = float(presupuesto['limite'])
            total_gastos = float(self.obtener_total_gastos_mes(categoria_id, mes_año) or 0)
            
            # Verificar si ya existe una alerta para este presupuesto este mes
            cursor = self.connection.cursor(dictionary=True)
            sql_check = """
                SELECT id FROM alertas 
                WHERE presupuesto_id = %s 
                AND DATE_FORMAT(fecha, '%Y-%m') = %s
                AND vista = 0
            """
            cursor.execute(sql_check, (presupuesto['id'], mes_comparar))
            alerta_existente = cursor.fetchone()
            cursor.close()
            
            # Alerta cuando se alcanza el 80% del presupuesto
            if total_gastos >= limite * 0.8 and total_gastos < limite:
                if not alerta_existente:
                    mensaje = f'Ya has gastado el {int((total_gastos/limite)*100)}% del presupuesto este mes (${total_gastos:,.2f} de ${limite:,.2f})'
                    self.crear_alerta(categoria_id, presupuesto['id'], 'advertencia', mensaje)
                return "advertencia"

            # Exceso de presupuesto
            if total_gastos >= limite:
                if not alerta_existente:
                    mensaje = f'Has superado el presupuesto mensual. Límite: ${limite:,.2f}, Gastos: ${total_gastos:,.2f}'
                    self.crear_alerta(categoria_id, presupuesto['id'], 'exceso', mensaje)
                return "exceso"
            
            return False
        except Error as e:
            print(f"Error al verificar el presupuesto: {e}")
            return False
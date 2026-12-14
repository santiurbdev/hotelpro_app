from decimal import Decimal, ROUND_HALF_UP
from models.database import DatabaseConnector


class ConsumoMaestroDetalleModel:

    def __init__(self, db: DatabaseConnector, tasa_impuesto: Decimal = Decimal("0.19")):
        self.db = db
        self.tasa_impuesto = Decimal(str(tasa_impuesto))

    def get_servicios_adicionales(self):
        """Trae los servicios de la BD para el ComboBox de la vista."""
        cursor = None
        try:
            ok, err = self.db.connect()
            if not ok:
                return False, err

            cursor = self.db.connection.cursor(dictionary=True)
            cursor.execute("""
                           SELECT id_servicio_adicional, nombre_servicio, precio, capacidad_maxima
                           FROM servicio_adicional
                           ORDER BY nombre_servicio ASC
                           """)
            filas = cursor.fetchall()
            return True, filas
        except Exception as err:
            return False, getattr(err, "msg", None) or str(err)
        finally:
            if cursor is not None:
                cursor.close()

    def get_all_invoices(self, fecha_inicio=None, fecha_fin=None):
        """Obtiene todas las facturas (maestro) opcionalmente filtradas por rango de fechas."""
        return self.db.call_procedure("sp_GetFacturasPorFecha", (fecha_inicio, fecha_fin))

    def calcular_totales(self, lineas: list[dict]) -> dict:
        """Calcula subtotales, impuesto y total. (Matemática en el Modelo)"""
        subtotal_general = Decimal("0.00")
        lineas_calculadas = []

        for item in lineas:
            cantidad = int(item["cantidad"])
            precio_unitario = Decimal(str(item["precio_aplicado"]))
            subtotal_linea = (Decimal(cantidad) * precio_unitario).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            subtotal_general += subtotal_linea

            copia = dict(item)
            copia["subtotal"] = subtotal_linea
            lineas_calculadas.append(copia)

        impuesto = (subtotal_general * self.tasa_impuesto).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        total = (subtotal_general + impuesto).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        subtotal_general = subtotal_general.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        return {
            "lineas": lineas_calculadas,
            "subtotal": subtotal_general,
            "impuesto": impuesto,
            "total": total,
        }

    def guardar_maestro_detalle(self, encabezado: dict, detalles: list[dict]):
        """Transacción Atómica: Guarda el Maestro y el Detalle. Todo o nada."""
        if not detalles:
            return False, "Agrega al menos un servicio antes de guardar."

        calculos = self.calcular_totales(detalles)

        def _operacion(cursor):
            # 1. INSERTAR EL MAESTRO
            sql_maestro = """
                          INSERT INTO consumo_maestro
                          (fecha_hora_consumo, id_cliente, id_habitacion, id_empleado, observaciones, subtotal, \
                           impuesto, total)
                          VALUES (%s, %s, %s, %s, %s, %s, %s, %s) \
                          """
            cursor.execute(sql_maestro, (
                encabezado["fecha_hora_consumo"],
                int(encabezado["id_cliente"]),
                int(encabezado["id_habitacion"]),
                int(encabezado["id_empleado"]),
                encabezado.get("observaciones", ""),
                calculos["subtotal"],
                calculos["impuesto"],
                calculos["total"]
            ))

            id_maestro = cursor.lastrowid

            # 2. INSERTAR EL DETALLE
            sql_detalle = """
                          INSERT INTO consumo_detalle
                          (id_consumo_maestro, id_servicio_adicional, cantidad, precio_aplicado, subtotal)
                          VALUES (%s, %s, %s, %s, %s) \
                          """
            for item in detalles:
                cantidad = int(item["cantidad"])
                if cantidad <= 0:
                    raise ValueError("La cantidad debe ser mayor a 0.")

                capacidad = item.get("capacidad_maxima")
                if capacidad is not None and int(capacidad) > 0 and cantidad > int(capacidad):
                    raise ValueError(
                        f"Capacidad insuficiente para '{item.get('nombre_servicio')}'. Máximo permitido: {capacidad}. Solicitado: {cantidad}."
                    )

                precio_float = float(item["precio_aplicado"])
                subtotal_float = float(cantidad) * precio_float

                cursor.execute(sql_detalle, (
                    id_maestro,
                    int(item["id_servicio_adicional"]),
                    cantidad,
                    precio_float,
                    subtotal_float
                ))

            return len(detalles)

        return self.db.execute_in_transaction(_operacion)

    def delete_invoice(self, invoice_id: int):
        """Elimina una factura (maestro) y sus detalles en cascada."""
        cursor = None
        try:
            ok, err = self.db.connect()
            if not ok:
                return False, err

            cursor = self.db.connection.cursor()
            cursor.execute("DELETE FROM consumo_maestro WHERE id_consumo_maestro = %s", (invoice_id,))
            self.db.connection.commit()
            return True, None
        except Exception as err:
            if self.db.connection and self.db.connection.in_transaction:
                self.db.connection.rollback()
            return False, getattr(err, "msg", None) or str(err)
        finally:
            if cursor is not None:
                cursor.close()
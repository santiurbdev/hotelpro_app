from views.gui.consumo_maestro_detalle_view import ConsumoMaestroDetalleView
from models.consumo_maestro_detalle_model import ConsumoMaestroDetalleModel

class ConsumoMaestroDetalleController:
    def __init__(self, db):
        self.model = ConsumoMaestroDetalleModel(db)

    def abrir_ventana(self, parent_window):
        """Abre la ventana modal y espera a que se cierre."""
        ventana = ConsumoMaestroDetalleView(parent=parent_window, model=self.model)
        parent_window.wait_window(ventana)
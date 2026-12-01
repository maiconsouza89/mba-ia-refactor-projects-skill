"""Fluxos de pedido que combinam persistência e notificação."""
from models.pedido_model import StatusPedido


class PedidoService:
    def __init__(self, pedidos, notificador):
        self._pedidos = pedidos
        self._notificador = notificador

    def criar(self, usuario_id, itens):
        pedido_criado = self._pedidos.criar_pedido(usuario_id, itens)
        self._notificador.pedido_criado(pedido_criado["pedido_id"], usuario_id)
        return pedido_criado

    def alterar_status(self, pedido_id, novo_status):
        self._pedidos.atualizar_status_pedido(pedido_id, novo_status)
        if novo_status == StatusPedido.APROVADO:
            self._notificador.pedido_aprovado(pedido_id)
        elif novo_status == StatusPedido.CANCELADO:
            self._notificador.pedido_cancelado(pedido_id)

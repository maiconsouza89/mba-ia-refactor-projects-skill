"""Controller de produtos: ler → validar → delegar → responder. Erros sobem para o error handler."""
import logging

from flask import jsonify, request

from controllers.validators import validar_filtros_busca, validar_produto

logger = logging.getLogger(__name__)


class ProdutoController:
    def __init__(self, produtos):
        self._produtos = produtos

    def listar_produtos(self):
        produtos = self._produtos.listar_produtos()
        logger.info("Listando %s produtos", len(produtos))
        return jsonify({"dados": produtos, "sucesso": True}), 200

    def obter_produto(self, produto_id):
        produto = self._produtos.obter_produto(produto_id)
        return jsonify({"dados": produto, "sucesso": True}), 200

    def criar_produto(self):
        campos = validar_produto(request.get_json(silent=True))
        novo_id = self._produtos.criar_produto(**campos)
        logger.info("Produto criado com ID: %s", novo_id)
        return jsonify({"dados": {"id": novo_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    def atualizar_produto(self, produto_id):
        campos = validar_produto(request.get_json(silent=True))
        self._produtos.atualizar_produto(produto_id, **campos)
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    def deletar_produto(self, produto_id):
        self._produtos.remover_produto(produto_id)
        logger.info("Produto %s deletado", produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

    def pesquisar_produtos(self):
        filtros = validar_filtros_busca(request.args)
        encontrados = self._produtos.pesquisar_produtos(**filtros)
        return jsonify({"dados": encontrados, "total": len(encontrados), "sucesso": True}), 200

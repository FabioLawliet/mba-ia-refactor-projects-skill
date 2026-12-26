from src.controllers import pedido_controller, produto_controller, sistema_controller, usuario_controller
from src.middlewares.auth import require_admin

ROTAS = (
    ("GET", "/", sistema_controller.index),
    ("GET", "/health", sistema_controller.health),
    ("POST", "/admin/reset-db", require_admin(sistema_controller.resetar_banco)),
    ("POST", "/admin/query", require_admin(sistema_controller.executar_consulta)),
    ("GET", "/produtos", produto_controller.listar),
    ("GET", "/produtos/busca", produto_controller.buscar),
    ("GET", "/produtos/<int:produto_id>", produto_controller.buscar_por_id),
    ("POST", "/produtos", produto_controller.criar),
    ("PUT", "/produtos/<int:produto_id>", produto_controller.atualizar),
    ("DELETE", "/produtos/<int:produto_id>", produto_controller.deletar),
    ("GET", "/usuarios", usuario_controller.listar),
    ("GET", "/usuarios/<int:usuario_id>", usuario_controller.buscar_por_id),
    ("POST", "/usuarios", usuario_controller.criar),
    ("POST", "/login", usuario_controller.login),
    ("POST", "/pedidos", pedido_controller.criar),
    ("GET", "/pedidos", pedido_controller.listar),
    ("GET", "/pedidos/usuario/<int:usuario_id>", pedido_controller.listar),
    ("PUT", "/pedidos/<int:pedido_id>/status", pedido_controller.atualizar_status),
    ("GET", "/relatorios/vendas", pedido_controller.relatorio_de_vendas),
)


def register_routes(app):
    for metodo, caminho, controller in ROTAS:
        app.add_url_rule(caminho, endpoint=f"{metodo} {caminho}", view_func=controller, methods=[metodo])

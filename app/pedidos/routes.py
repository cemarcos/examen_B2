from flask import render_template, request, redirect, url_for, Blueprint
from app import db
from app.models import Pedido, Cliente, Producto
from datetime import datetime

bp_pedidos = Blueprint('bp_pedidos', __name__, template_folder='templates')

@bp_pedidos.route('/')
def index():
    pedidos = Pedido.query.all()
    return render_template('pedidos/index.html', pedidos=pedidos)

@bp_pedidos.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        cliente_id = int(request.form['cliente_id'])
        producto_id = int(request.form['producto_id'])
        producto = Producto.query.get(producto_id)
        if producto.stock < 1:
            return "Stock insuficiente", 400
        monto = producto.precio  # asumimos 1 unidad por pedido
        pedido = Pedido(
            cliente_id=cliente_id,
            producto_id=producto_id,
            monto=monto,
            fecha=datetime.utcnow()
        )
        producto.stock -= 1
        db.session.add(pedido)
        db.session.commit()
        return redirect(url_for('bp_pedidos.index'))
    clientes = Cliente.query.all()
    productos = Producto.query.all()
    return render_template('pedidos/create.html', clientes=clientes, productos=productos)

@bp_pedidos.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    pedido = Pedido.query.get_or_404(id)
    if request.method == 'POST':
        nuevo_cliente_id = int(request.form['cliente_id'])
        nuevo_producto_id = int(request.form['producto_id'])
        producto_anterior = Producto.query.get(pedido.producto_id)
        # devolver stock del producto anterior
        producto_anterior.stock += 1
        nuevo_producto = Producto.query.get(nuevo_producto_id)
        if nuevo_producto.stock < 1:
            return "Stock insuficiente", 400
        pedido.cliente_id = nuevo_cliente_id
        pedido.producto_id = nuevo_producto_id
        pedido.monto = nuevo_producto.precio
        nuevo_producto.stock -= 1
        db.session.commit()
        return redirect(url_for('bp_pedidos.index'))
    clientes = Cliente.query.all()
    productos = Producto.query.all()
    return render_template('pedidos/edit.html', pedido=pedido, clientes=clientes, productos=productos)

@bp_pedidos.route('/delete/<int:id>')
def delete(id):
    pedido = Pedido.query.get_or_404(id)
    producto = Producto.query.get(pedido.producto_id)
    producto.stock += 1  # devolver stock
    db.session.delete(pedido)
    db.session.commit()
    return redirect(url_for('bp_pedidos.index'))
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app.models import db, CartItem, Goods, GoodsSku, User, Coupon, UserCoupon
from app.utils import success_response, error_response, format_datetime

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/list', methods=['GET'])
@jwt_required()
def get_cart_list():
    user_id = get_jwt_identity()
    
    cart_items = CartItem.query.filter_by(user_id=user_id).order_by(
        CartItem.create_time.desc()
    ).all()
    
    items = []
    total_count = 0
    total_price = 0.0
    selected_count = 0
    selected_price = 0.0
    
    for item in cart_items:
        goods = Goods.query.get(item.goods_id)
        if goods:
            item.stock = goods.stock
            if item.sku_id:
                sku = GoodsSku.query.get(item.sku_id)
                if sku:
                    item.stock = sku.stock
        
        allergens = item.allergens.split(',') if item.allergens else []
        
        items.append({
            'id': item.id,
            'goodsId': item.goods_id,
            'goodsName': item.goods_name,
            'goodsImage': item.goods_image,
            'skuId': item.sku_id,
            'skuName': item.sku_name,
            'skuSpecs': item.sku_specs,
            'price': item.price,
            'originalPrice': item.original_price,
            'quantity': item.quantity,
            'stock': item.stock,
            'selected': item.selected,
            'allergens': allergens,
            'isExpiringSoon': item.is_expiring_soon
        })
        
        total_count += item.quantity
        total_price += item.price * item.quantity
        
        if item.selected:
            selected_count += item.quantity
            selected_price += item.price * item.quantity
    
    discount = 0.0
    final_price = selected_price - discount
    
    summary = {
        'totalCount': total_count,
        'totalPrice': round(total_price, 2),
        'selectedCount': selected_count,
        'selectedPrice': round(selected_price, 2),
        'discount': round(discount, 2),
        'finalPrice': round(final_price, 2)
    }
    
    return success_response({
        'list': items,
        'summary': summary
    })

@cart_bp.route('/add', methods=['POST'])
@jwt_required()
def add_to_cart():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    goods_id = data.get('goodsId', 0)
    sku_id = data.get('skuId', 0)
    quantity = data.get('quantity', 1)
    
    if not goods_id:
        return error_response('缺少商品ID', 400)
    
    goods = Goods.query.get(goods_id)
    if not goods or goods.status != 1:
        return error_response('商品不存在或已下架', 404)
    
    if sku_id:
        sku = GoodsSku.query.get(sku_id)
        if not sku or sku.status != 1:
            return error_response('商品规格不存在', 404)
        if sku.stock < quantity:
            return error_response('库存不足', 400)
        price = sku.price
        original_price = sku.original_price
        sku_name = sku.name
        sku_specs = sku.specs
        sku_image = sku.image
    else:
        if goods.stock < quantity:
            return error_response('库存不足', 400)
        price = goods.price
        original_price = goods.original_price
        sku_name = ''
        sku_specs = ''
        sku_image = goods.image
    
    existing_item = CartItem.query.filter_by(
        user_id=user_id,
        goods_id=goods_id,
        sku_id=sku_id
    ).first()
    
    if existing_item:
        new_quantity = existing_item.quantity + quantity
        if sku_id:
            sku = GoodsSku.query.get(sku_id)
            if sku and sku.stock < new_quantity:
                return error_response('添加后超过库存', 400)
        else:
            if goods.stock < new_quantity:
                return error_response('添加后超过库存', 400)
        
        existing_item.quantity = new_quantity
        db.session.commit()
        
        return success_response({
            'id': existing_item.id,
            'quantity': existing_item.quantity
        })
    
    new_item = CartItem(
        user_id=user_id,
        goods_id=goods_id,
        goods_name=goods.name,
        goods_image=goods.image,
        sku_id=sku_id,
        sku_name=sku_name,
        sku_specs=sku_specs,
        price=price,
        original_price=original_price,
        quantity=quantity,
        stock=sku.stock if sku_id else goods.stock,
        selected=True,
        allergens=goods.allergens,
        is_expiring_soon=goods.is_expiring_soon
    )
    
    db.session.add(new_item)
    db.session.commit()
    
    return success_response({
        'id': new_item.id,
        'quantity': new_item.quantity
    })

@cart_bp.route('/<int:cart_id>/quantity', methods=['PUT'])
@jwt_required()
def update_cart_quantity(cart_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    
    quantity = data.get('quantity', 1)
    
    if quantity < 1:
        return error_response('数量必须大于0', 400)
    
    cart_item = CartItem.query.filter_by(id=cart_id, user_id=user_id).first()
    
    if not cart_item:
        return error_response('购物车项不存在', 404)
    
    if cart_item.sku_id:
        sku = GoodsSku.query.get(cart_item.sku_id)
        if sku and sku.stock < quantity:
            return error_response('库存不足', 400)
    else:
        goods = Goods.query.get(cart_item.goods_id)
        if goods and goods.stock < quantity:
            return error_response('库存不足', 400)
    
    cart_item.quantity = quantity
    db.session.commit()
    
    return success_response(message='更新成功')

@cart_bp.route('/<int:cart_id>/select', methods=['PUT'])
@jwt_required()
def toggle_cart_item(cart_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    
    selected = data.get('selected', True)
    
    cart_item = CartItem.query.filter_by(id=cart_id, user_id=user_id).first()
    
    if not cart_item:
        return error_response('购物车项不存在', 404)
    
    cart_item.selected = selected
    db.session.commit()
    
    return success_response(message='更新成功')

@cart_bp.route('/select-all', methods=['PUT'])
@jwt_required()
def toggle_all_cart_items():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    selected = data.get('selected', True)
    
    CartItem.query.filter_by(user_id=user_id).update({'selected': selected})
    db.session.commit()
    
    return success_response(message='更新成功')

@cart_bp.route('/<int:cart_id>', methods=['DELETE'])
@jwt_required()
def remove_cart_item(cart_id):
    user_id = get_jwt_identity()
    
    cart_item = CartItem.query.filter_by(id=cart_id, user_id=user_id).first()
    
    if not cart_item:
        return error_response('购物车项不存在', 404)
    
    db.session.delete(cart_item)
    db.session.commit()
    
    return success_response(message='删除成功')

@cart_bp.route('/selected', methods=['DELETE'])
@jwt_required()
def remove_selected_cart_items():
    user_id = get_jwt_identity()
    
    CartItem.query.filter_by(user_id=user_id, selected=True).delete()
    db.session.commit()
    
    return success_response(message='删除成功')

@cart_bp.route('/all', methods=['DELETE'])
@jwt_required()
def clear_cart():
    user_id = get_jwt_identity()
    
    CartItem.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    
    return success_response(message='清空成功')

@cart_bp.route('/count', methods=['GET'])
@jwt_required()
def get_cart_count():
    user_id = get_jwt_identity()
    
    count = db.session.query(db.func.sum(CartItem.quantity)).filter_by(
        user_id=user_id
    ).scalar() or 0
    
    return success_response({
        'count': count
    })

@cart_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_cart_summary():
    user_id = get_jwt_identity()
    
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    
    total_count = 0
    total_price = 0.0
    selected_count = 0
    selected_price = 0.0
    
    for item in cart_items:
        total_count += item.quantity
        total_price += item.price * item.quantity
        
        if item.selected:
            selected_count += item.quantity
            selected_price += item.price * item.quantity
    
    discount = 0.0
    final_price = selected_price - discount
    
    return success_response({
        'totalCount': total_count,
        'totalPrice': round(total_price, 2),
        'selectedCount': selected_count,
        'selectedPrice': round(selected_price, 2),
        'discount': round(discount, 2),
        'finalPrice': round(final_price, 2)
    })

@cart_bp.route('/check-stock', methods=['GET'])
@jwt_required()
def check_cart_stock():
    user_id = get_jwt_identity()
    
    cart_items = CartItem.query.filter_by(user_id=user_id, selected=True).all()
    
    has_stock = True
    out_of_stock_items = []
    
    for item in cart_items:
        if item.sku_id:
            sku = GoodsSku.query.get(item.sku_id)
            if sku and sku.stock < item.quantity:
                has_stock = False
                out_of_stock_items.append({
                    'id': item.id,
                    'goodsName': item.goods_name,
                    'skuName': item.sku_name,
                    'stock': sku.stock,
                    'requested': item.quantity
                })
        else:
            goods = Goods.query.get(item.goods_id)
            if goods and goods.stock < item.quantity:
                has_stock = False
                out_of_stock_items.append({
                    'id': item.id,
                    'goodsName': item.goods_name,
                    'skuName': '',
                    'stock': goods.stock,
                    'requested': item.quantity
                })
    
    return success_response({
        'hasStock': has_stock,
        'outOfStockItems': out_of_stock_items
    })

@cart_bp.route('/allergens', methods=['GET'])
@jwt_required()
def check_cart_allergens():
    user_id = get_jwt_identity()
    
    cart_items = CartItem.query.filter_by(user_id=user_id, selected=True).all()
    
    items = []
    unique_allergens = set()
    
    for item in cart_items:
        if item.allergens:
            allergens = item.allergens.split(',')
            items.append({
                'id': item.id,
                'goodsName': item.goods_name,
                'skuName': item.sku_name,
                'allergens': allergens
            })
            for allergen in allergens:
                unique_allergens.add(allergen)
    
    return success_response({
        'items': items,
        'uniqueAllergens': list(unique_allergens)
    })

@cart_bp.route('/sync', methods=['POST'])
@jwt_required()
def sync_cart_to_server():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    local_cart = data.get('items', [])
    
    for item in local_cart:
        goods_id = item.get('goodsId', 0)
        sku_id = item.get('skuId', 0)
        quantity = item.get('quantity', 1)
        
        if not goods_id:
            continue
        
        existing_item = CartItem.query.filter_by(
            user_id=user_id,
            goods_id=goods_id,
            sku_id=sku_id
        ).first()
        
        if existing_item:
            existing_item.quantity = existing_item.quantity + quantity
        else:
            goods = Goods.query.get(goods_id)
            if goods and goods.status == 1:
                if sku_id:
                    sku = GoodsSku.query.get(sku_id)
                    if not sku or sku.status != 1:
                        continue
                    price = sku.price
                    original_price = sku.original_price
                    sku_name = sku.name
                    sku_specs = sku.specs
                else:
                    price = goods.price
                    original_price = goods.original_price
                    sku_name = ''
                    sku_specs = ''
                
                new_item = CartItem(
                    user_id=user_id,
                    goods_id=goods_id,
                    goods_name=goods.name,
                    goods_image=goods.image,
                    sku_id=sku_id,
                    sku_name=sku_name,
                    sku_specs=sku_specs,
                    price=price,
                    original_price=original_price,
                    quantity=quantity,
                    stock=sku.stock if sku_id else goods.stock,
                    selected=True,
                    allergens=goods.allergens,
                    is_expiring_soon=goods.is_expiring_soon
                )
                db.session.add(new_item)
    
    db.session.commit()
    
    return success_response(message='同步成功')

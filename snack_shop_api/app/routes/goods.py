from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, Goods, GoodsCategory, GoodsSpec, GoodsSku
from app.utils import success_response, error_response, format_datetime, parse_bool

goods_bp = Blueprint('goods', __name__)

@goods_bp.route('/categories', methods=['GET'])
def get_category_list():
    categories = GoodsCategory.query.filter_by(level=1, status=1).order_by(GoodsCategory.sort).all()
    
    result = []
    for cat in categories:
        children = GoodsCategory.query.filter_by(parent_id=cat.id, status=1).order_by(GoodsCategory.sort).all()
        
        children_list = []
        for child in children:
            children_list.append({
                'id': child.id,
                'name': child.name,
                'icon': child.icon,
                'sort': child.sort
            })
        
        result.append({
            'id': cat.id,
            'name': cat.name,
            'icon': cat.icon,
            'sort': cat.sort,
            'children': children_list if children_list else None
        })
    
    return success_response(result)

@goods_bp.route('/category-goods', methods=['GET'])
def get_category_goods():
    category_id = request.args.get('categoryId', 0, type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    if not category_id:
        return error_response('缺少分类ID', 400)
    
    category = GoodsCategory.query.get(category_id)
    if not category:
        return error_response('分类不存在', 404)
    
    if category.level == 1:
        child_categories = GoodsCategory.query.filter_by(parent_id=category_id).all()
        category_ids = [cat.id for cat in child_categories] + [category_id]
        query = Goods.query.filter(Goods.category_id.in_(category_ids))
    else:
        query = Goods.query.filter_by(category_id=category_id)
    
    query = query.filter_by(status=1).order_by(Goods.sort.desc(), Goods.id.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    goods_list = []
    for goods in pagination.items:
        goods_list.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'isNew': goods.is_new,
            'isHot': goods.is_hot,
            'isRecommend': goods.is_recommend,
            'expireDate': format_datetime(goods.expire_date),
            'isExpiringSoon': goods.is_expiring_soon
        })
    
    return success_response({
        'list': goods_list,
        'total': pagination.total
    })

@goods_bp.route('/<int:goods_id>', methods=['GET'])
def get_goods_detail(goods_id):
    goods = Goods.query.get(goods_id)
    
    if not goods or goods.status != 1:
        return error_response('商品不存在', 404)
    
    specs = GoodsSpec.query.filter_by(goods_id=goods.id).order_by(GoodsSpec.sort).all()
    skus = GoodsSku.query.filter_by(goods_id=goods.id, status=1).all()
    
    specs_list = []
    for spec in specs:
        values = spec.values.split(',') if spec.values else []
        specs_list.append({
            'id': spec.id,
            'name': spec.name,
            'values': values
        })
    
    skus_list = []
    for sku in skus:
        skus_list.append({
            'id': sku.id,
            'goodsId': sku.goods_id,
            'name': sku.name,
            'specs': sku.specs,
            'price': sku.price,
            'originalPrice': sku.original_price,
            'stock': sku.stock,
            'image': sku.image
        })
    
    allergens = goods.allergens.split(',') if goods.allergens else []
    
    result = {
        'id': goods.id,
        'name': goods.name,
        'image': goods.image,
        'images': goods.images.split(',') if goods.images else [],
        'price': goods.price,
        'originalPrice': goods.original_price,
        'stock': goods.stock,
        'sales': goods.sales,
        'unit': goods.unit,
        'categoryId': goods.category_id,
        'categoryName': goods.category_name,
        'brandId': goods.brand_id,
        'brandName': goods.brand_name,
        'description': goods.description,
        'details': goods.details,
        'isNew': goods.is_new,
        'isHot': goods.is_hot,
        'isRecommend': goods.is_recommend,
        'allergens': allergens,
        'expireDate': format_datetime(goods.expire_date),
        'isExpiringSoon': goods.is_expiring_soon,
        'createTime': format_datetime(goods.create_time),
        'specs': specs_list,
        'skus': skus_list
    }
    
    return success_response(result)

@goods_bp.route('/list', methods=['GET'])
def get_goods_list():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    category_id = request.args.get('categoryId', None, type=int)
    brand_id = request.args.get('brandId', None, type=int)
    is_new = request.args.get('isNew', None)
    is_hot = request.args.get('isHot', None)
    is_recommend = request.args.get('isRecommend', None)
    sort_field = request.args.get('sortField', None)
    sort_order = request.args.get('sortOrder', 'desc')
    
    query = Goods.query.filter_by(status=1)
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    if brand_id:
        query = query.filter_by(brand_id=brand_id)
    if is_new is not None:
        query = query.filter_by(is_new=parse_bool(is_new))
    if is_hot is not None:
        query = query.filter_by(is_hot=parse_bool(is_hot))
    if is_recommend is not None:
        query = query.filter_by(is_recommend=parse_bool(is_recommend))
    
    if sort_field == 'price':
        order_func = db.asc if sort_order == 'asc' else db.desc
        query = query.order_by(order_func(Goods.price))
    elif sort_field == 'sales':
        order_func = db.asc if sort_order == 'asc' else db.desc
        query = query.order_by(order_func(Goods.sales))
    elif sort_field == 'createTime':
        order_func = db.asc if sort_order == 'asc' else db.desc
        query = query.order_by(order_func(Goods.create_time))
    else:
        query = query.order_by(Goods.sort.desc(), Goods.id.desc())
    
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    goods_list = []
    for goods in pagination.items:
        goods_list.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'isNew': goods.is_new,
            'isHot': goods.is_hot,
            'isRecommend': goods.is_recommend
        })
    
    return success_response({
        'list': goods_list,
        'total': pagination.total
    })

@goods_bp.route('/recommend', methods=['GET'])
def get_recommend_goods():
    limit = request.args.get('limit', 10, type=int)
    
    goods_list = Goods.query.filter_by(status=1, is_recommend=True).order_by(
        Goods.sort.desc(), Goods.id.desc()
    ).limit(limit).all()
    
    result = []
    for goods in goods_list:
        result.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'isNew': goods.is_new,
            'isHot': goods.is_hot,
            'isRecommend': goods.is_recommend
        })
    
    return success_response(result)

@goods_bp.route('/hot', methods=['GET'])
def get_hot_goods():
    limit = request.args.get('limit', 10, type=int)
    
    goods_list = Goods.query.filter_by(status=1, is_hot=True).order_by(
        Goods.sales.desc(), Goods.id.desc()
    ).limit(limit).all()
    
    result = []
    for goods in goods_list:
        result.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'isNew': goods.is_new,
            'isHot': goods.is_hot,
            'isRecommend': goods.is_recommend
        })
    
    return success_response(result)

@goods_bp.route('/new', methods=['GET'])
def get_new_goods():
    limit = request.args.get('limit', 10, type=int)
    
    goods_list = Goods.query.filter_by(status=1, is_new=True).order_by(
        Goods.create_time.desc()
    ).limit(limit).all()
    
    result = []
    for goods in goods_list:
        result.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'isNew': goods.is_new,
            'isHot': goods.is_hot,
            'isRecommend': goods.is_recommend
        })
    
    return success_response(result)

@goods_bp.route('/search', methods=['GET'])
def search_goods():
    keyword = request.args.get('keyword', '').strip()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    if not keyword:
        return success_response({
            'list': [],
            'total': 0
        })
    
    query = Goods.query.filter(
        db.and_(
            Goods.status == 1,
            db.or_(
                Goods.name.like(f'%{keyword}%'),
                Goods.description.like(f'%{keyword}%')
            )
        )
    ).order_by(Goods.sales.desc())
    
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    goods_list = []
    for goods in pagination.items:
        goods_list.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'isNew': goods.is_new,
            'isHot': goods.is_hot,
            'isRecommend': goods.is_recommend
        })
    
    return success_response({
        'list': goods_list,
        'total': pagination.total
    })

@goods_bp.route('/search-suggestions', methods=['GET'])
def get_search_suggestions():
    keyword = request.args.get('keyword', '').strip()
    
    if not keyword or len(keyword) < 1:
        return success_response([])
    
    goods = Goods.query.filter(
        db.and_(
            Goods.status == 1,
            Goods.name.like(f'%{keyword}%')
        )
    ).limit(10).all()
    
    suggestions = [g.name for g in goods]
    
    return success_response(suggestions)

@goods_bp.route('/personalized', methods=['GET'])
def get_personalized_recommend():
    limit = request.args.get('limit', 10, type=int)
    
    goods_list = Goods.query.filter_by(status=1, is_recommend=True).order_by(
        db.func.random()
    ).limit(limit).all()
    
    result = []
    for goods in goods_list:
        result.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'unit': goods.unit
        })
    
    return success_response(result)

@goods_bp.route('/check-stock', methods=['GET'])
def check_stock():
    sku_id = request.args.get('skuId', 0, type=int)
    quantity = request.args.get('quantity', 1, type=int)
    
    if sku_id:
        sku = GoodsSku.query.get(sku_id)
        if not sku:
            return error_response('SKU不存在', 404)
        available = sku.stock >= quantity
        available_stock = sku.stock
    else:
        return error_response('缺少必要参数', 400)
    
    return success_response({
        'available': available,
        'availableStock': available_stock
    })

@goods_bp.route('/<int:goods_id>/sku', methods=['GET'])
def get_goods_sku(goods_id):
    specs = request.args.get('specs', '')
    
    sku = GoodsSku.query.filter_by(goods_id=goods_id, specs=specs, status=1).first()
    
    if not sku:
        return error_response('SKU不存在', 404)
    
    result = {
        'id': sku.id,
        'goodsId': sku.goods_id,
        'name': sku.name,
        'specs': sku.specs,
        'price': sku.price,
        'originalPrice': sku.original_price,
        'stock': sku.stock,
        'image': sku.image
    }
    
    return success_response(result)

@goods_bp.route('/<int:goods_id>/allergens', methods=['GET'])
def get_goods_allergens(goods_id):
    goods = Goods.query.get(goods_id)
    
    if not goods:
        return error_response('商品不存在', 404)
    
    allergens = goods.allergens.split(',') if goods.allergens else []
    warnings = []
    
    if goods.is_expiring_soon:
        warnings.append('该商品即将过期')
    if allergens:
        warnings.append(f'该商品含有过敏原：{", ".join(allergens)}')
    
    return success_response({
        'allergens': allergens,
        'warnings': warnings
    })

@goods_bp.route('/<int:goods_id>/expire-warning', methods=['GET'])
def get_goods_expire_warning(goods_id):
    goods = Goods.query.get(goods_id)
    
    if not goods:
        return error_response('商品不存在', 404)
    
    warning_level = 'normal'
    days_remaining = 0
    
    if goods.expire_date:
        now = datetime.now()
        delta = goods.expire_date - now
        days_remaining = delta.days
        
        if days_remaining <= 3:
            warning_level = 'danger'
        elif days_remaining <= 7:
            warning_level = 'warning'
    
    return success_response({
        'isExpiringSoon': goods.is_expiring_soon,
        'expireDate': format_datetime(goods.expire_date),
        'daysRemaining': days_remaining,
        'warningLevel': warning_level
    })

@goods_bp.route('/barcode', methods=['GET'])
def get_goods_by_barcode():
    barcode = request.args.get('barcode', '')
    
    if not barcode:
        return error_response('缺少条形码', 400)
    
    goods = Goods.query.filter_by(barcode=barcode, status=1).first()
    
    if not goods:
        return success_response(None)
    
    result = {
        'id': goods.id,
        'name': goods.name,
        'image': goods.image,
        'price': goods.price,
        'originalPrice': goods.original_price,
        'stock': goods.stock,
        'sales': goods.sales,
        'unit': goods.unit,
        'categoryId': goods.category_id,
        'categoryName': goods.category_name
    }
    
    return success_response(result)

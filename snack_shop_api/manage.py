import click
from flask.cli import with_appcontext
from app import create_app, db
from app.seeds import Seeder
from app.models import User, Merchant, Store

app = create_app()

@app.cli.command('init-db')
@click.option('--force', is_flag=True, help='强制重新初始化数据库（清除现有数据）')
@with_appcontext
def init_db(force):
    """初始化数据库和种子数据"""
    click.echo('创建数据库表...')
    db.create_all()
    click.echo('✓ 数据库表创建完成')
    
    seeder = Seeder(app)
    if seeder.run(force=force):
        click.echo('✓ 数据库初始化完成！')
    else:
        click.echo('✓ 数据库已存在，跳过初始化')

@app.cli.command('seed-db')
@click.option('--force', is_flag=True, help='强制重新加载种子数据')
@with_appcontext
def seed_db(force):
    """加载种子数据"""
    seeder = Seeder(app)
    if seeder.run(force=force):
        click.echo('✓ 种子数据加载完成！')
    else:
        click.echo('✓ 数据已存在，跳过')

@app.cli.command('create-merchant')
@click.option('--username', prompt='用户名', help='管理员用户名')
@click.option('--phone', prompt='手机号', help='管理员手机号')
@click.option('--role', default='owner', type=click.Choice(['owner', 'manager', 'staff']), help='角色')
@with_appcontext
def create_merchant(username, phone, role):
    """创建商家账户"""
    user = User.query.filter_by(phone=phone).first()
    
    if not user:
        user = User(
            nickname=username,
            phone=phone,
            is_merchant=True,
            member_level=0,
            member_name='普通会员'
        )
        db.session.add(user)
        db.session.flush()
    
    merchant = Merchant.query.filter_by(user_id=user.id).first()
    
    if merchant:
        click.echo(f'✗ 商家已存在: {merchant.store_name}')
        return
    
    store = Store.query.first()
    
    merchant = Merchant(
        user_id=user.id,
        store_id=store.id if store else 1,
        store_name=store.name if store else '零食小店',
        role=role,
        permissions='["order:read", "order:update", "goods:read", "statistics:read"]',
        status='active'
    )
    
    user.is_merchant = True
    
    db.session.add(merchant)
    db.session.commit()
    
    click.echo(f'✓ 商家创建成功！')
    click.echo(f'  - 用户ID: {user.id}')
    click.echo(f'  - 用户名: {user.nickname}')
    click.echo(f'  - 手机号: {phone}')
    click.echo(f'  - 角色: {merchant.role_text}')

@app.cli.command('list-users')
@with_appcontext
def list_users():
    """列出所有用户"""
    users = User.query.all()
    
    click.echo('=' * 80)
    click.echo(f'{"ID":<6} {"用户名":<15} {"手机号":<15} {"是否商家":<8} {"积分":<8}')
    click.echo('=' * 80)
    
    for user in users:
        click.echo(
            f'{user.id:<6} '
            f'{user.nickname:<15} '
            f'{(user.phone or "-"):<15} '
            f'{("是" if user.is_merchant else "否"):<8} '
            f'{user.integral:<8}'
        )
    
    click.echo('=' * 80)
    click.echo(f'共 {len(users)} 个用户')

@app.cli.command('list-merchants')
@with_appcontext
def list_merchants():
    """列出所有商家"""
    merchants = Merchant.query.all()
    
    click.echo('=' * 80)
    click.echo(f'{"ID":<6} {"店铺":<15} {"角色":<8} {"状态":<8} {"用户ID":<8}')
    click.echo('=' * 80)
    
    for merchant in merchants:
        click.echo(
            f'{merchant.id:<6} '
            f'{merchant.store_name:<15} '
            f'{merchant.role_text:<8} '
            f'{merchant.status_text:<8} '
            f'{merchant.user_id:<8}'
        )
    
    click.echo('=' * 80)
    click.echo(f'共 {len(merchants)} 个商家')

if __name__ == '__main__':
    app.cli()

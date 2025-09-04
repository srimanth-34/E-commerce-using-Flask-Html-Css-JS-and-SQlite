from app import create_app, db
from app.models import User, Product

app = create_app()

def seed_data():
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Check if data already exists
        if User.query.first() or Product.query.first():
            print("Data already exists. Skipping seed.")
            return
        
        # Create a test user
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password_here'  # In production, use proper hashing
        )
        db.session.add(user)
        
        # Create sample products
        products = [
            Product(
                name='Casual Shirt',
                description='Comfortable cotton shirt',
                price=1299.00,
                image='images/shirt.jpg',
                stock=15,
                category='Clothing'
            ),
            Product(
                name='Denim Jeans',
                description='Classic blue jeans',
                price=1899.00,
                image='images/jeans.jpg',
                stock=12,
                category='Clothing'
            ),
            Product(
                name='Leather Jacket',
                description='Premium leather jacket',
                price=4999.00,
                image='images/jacket.jpg',
                stock=8,
                category='Clothing'
            ),
            Product(
                name='Sports Shoes',
                description='Comfortable running shoes',
                price=2499.00,
                image='images/shoes.jpg',
                stock=20,
                category='Footwear'
            )
        ]
        
        for product in products:
            db.session.add(product)
        
        # Commit all changes
        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_data()
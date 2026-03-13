import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_sales_data(num_records=500):
    np.random.seed(42)
    random.seed(42)

    # Categories and products
    categories = {
        'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smartwatch'],
        'Clothing': ['T-Shirt', 'Jeans', 'Sneakers', 'Jacket', 'Sweater'],
        'Home & Kitchen': ['Blender', 'Coffee Maker', 'Microwave', 'Toaster', 'Vacuum Cleaner'],
        'Sports & Outdoors': ['Tennis Racket', 'Yoga Mat', 'Dumbbells', 'Tent', 'Sleeping Bag']
    }
    
    products_flat = [(cat, prod) for cat, prods in categories.items() for prod in prods]
    
    regions = ['North America', 'Europe', 'Asia', 'South America', 'Australia']
    segments = ['Consumer', 'Corporate', 'Home Office']
    
    # Generate dates over the past year
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    data = []
    
    for _ in range(num_records):
        date = start_date + timedelta(days=random.randint(0, 365))
        cat, product = random.choice(products_flat)
        region = random.choice(regions)
        segment = random.choice(segments)
        
        # Base price depends on category
        base_prices = {
            'Electronics': (100, 1500),
            'Clothing': (20, 150),
            'Home & Kitchen': (40, 300),
            'Sports & Outdoors': (15, 250)
        }
        
        min_p, max_p = base_prices[cat]
        price = round(random.uniform(min_p, max_p), 2)
        quantity = random.randint(1, 10)
        revenue = round(price * quantity, 2)
        
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'product': product,
            'category': cat,
            'region': region,
            'revenue': revenue,
            'quantity': quantity,
            'customer_segment': segment
        })
        
    df = pd.DataFrame(data)
    
    # Ensure dataset directory exists
    os.makedirs('dataset', exist_ok=True)
    
    # Save to CSV
    df.to_csv('dataset/sales.csv', index=False)
    print(f"Generated {num_records} records in dataset/sales.csv")

if __name__ == "__main__":
    generate_sales_data()

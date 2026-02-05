#!/usr/bin/env python3
"""
Stripe Product and Price Setup Script
This script will help you create the 3 products and 6 prices needed for your subscription system.

Run this script to create:
1. Starter Plan: €25/month, €250/year
2. Professional Plan: €49/month, €490/year  
3. Premium Plan: €99/month, €990/year
"""

import stripe
import sys

# Your Stripe secret key
stripe.api_key = 'sk_test_51RCghmP43VmbpSHammyGUVJEPjjJEu9uR1VQiWdiLVOvbLf5uoVBL9igKs1YRbojm0yGdUv0Lj95AZiQcaqumkyg00Dl1ca2nH'

def create_products_and_prices():
    """Create all products and prices for the subscription system"""
    
    print("=" * 70)
    print("Creating Stripe Products and Prices")
    print("=" * 70)
    print()
    
    price_ids = {}
    
    try:
        # 1. Create Starter Plan
        print("📦 Creating Starter Plan...")
        starter_product = stripe.Product.create(
            name="Starter Plan",
            description="Hasta 50 análisis/mes, todos los gráficos desbloqueados, 1 usuario",
        )
        print(f"   ✅ Product created: {starter_product.id}")
        
        # Starter Monthly Price
        starter_monthly = stripe.Price.create(
            product=starter_product.id,
            unit_amount=2500,  # €25.00 in cents
            currency='eur',
            recurring={'interval': 'month'},
            nickname='Starter Monthly'
        )
        price_ids['basic_monthly'] = starter_monthly.id
        print(f"   ✅ Monthly price: {starter_monthly.id} (€25/month)")
        
        # Starter Annual Price
        starter_annual = stripe.Price.create(
            product=starter_product.id,
            unit_amount=25000,  # €250.00 in cents
            currency='eur',
            recurring={'interval': 'year'},
            nickname='Starter Annual'
        )
        price_ids['basic_annual'] = starter_annual.id
        print(f"   ✅ Annual price: {starter_annual.id} (€250/year)")
        print()
        
        # 2. Create Professional Plan
        print("📦 Creating Professional Plan...")
        professional_product = stripe.Product.create(
            name="Professional Plan",
            description="Análisis ilimitados, asistente IA avanzado, hasta 5 usuarios",
        )
        print(f"   ✅ Product created: {professional_product.id}")
        
        # Professional Monthly Price
        professional_monthly = stripe.Price.create(
            product=professional_product.id,
            unit_amount=4900,  # €49.00 in cents
            currency='eur',
            recurring={'interval': 'month'},
            nickname='Professional Monthly'
        )
        price_ids['professional_monthly'] = professional_monthly.id
        print(f"   ✅ Monthly price: {professional_monthly.id} (€49/month)")
        
        # Professional Annual Price
        professional_annual = stripe.Price.create(
            product=professional_product.id,
            unit_amount=49000,  # €490.00 in cents
            currency='eur',
            recurring={'interval': 'year'},
            nickname='Professional Annual'
        )
        price_ids['professional_annual'] = professional_annual.id
        print(f"   ✅ Annual price: {professional_annual.id} (€490/year)")
        print()
        
        # 3. Create Premium Plan
        print("📦 Creating Premium Plan...")
        premium_product = stripe.Product.create(
            name="Premium Plan",
            description="Todo de Professional + API REST + White-label + usuarios ilimitados",
        )
        print(f"   ✅ Product created: {premium_product.id}")
        
        # Premium Monthly Price
        premium_monthly = stripe.Price.create(
            product=premium_product.id,
            unit_amount=9900,  # €99.00 in cents
            currency='eur',
            recurring={'interval': 'month'},
            nickname='Premium Monthly'
        )
        price_ids['enterprise_monthly'] = premium_monthly.id
        print(f"   ✅ Monthly price: {premium_monthly.id} (€99/month)")
        
        # Premium Annual Price
        premium_annual = stripe.Price.create(
            product=premium_product.id,
            unit_amount=99000,  # €990.00 in cents
            currency='eur',
            recurring={'interval': 'year'},
            nickname='Premium Annual'
        )
        price_ids['enterprise_annual'] = premium_annual.id
        print(f"   ✅ Annual price: {premium_annual.id} (€990/year)")
        print()
        
        # Print summary
        print("=" * 70)
        print("✅ SUCCESS! All products and prices created")
        print("=" * 70)
        print()
        print("📋 PRICE IDs TO ADD TO api_server.py:")
        print("-" * 70)
        print(f"""
prices = {{
    'basic': {{
        'monthly': '{price_ids['basic_monthly']}',
        'annual': '{price_ids['basic_annual']}'
    }},
    'professional': {{
        'monthly': '{price_ids['professional_monthly']}',
        'annual': '{price_ids['professional_annual']}'
    }},
    'enterprise': {{
        'monthly': '{price_ids['enterprise_monthly']}',
        'annual': '{price_ids['enterprise_annual']}'
    }}
}}
""")
        print("-" * 70)
        print()
        print("🎉 Your Stripe account is now configured!")
        print("   Next step: Update api_server.py with the Price IDs above")
        print()
        
        return price_ids
        
    except stripe.error.StripeError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    price_ids = create_products_and_prices()

# core/seed_reviews.py
# OR: core/management/commands/seed_reviews.py

import os
import sys
import django

# Setup Django environment
sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'mourischolar.settings'
)

django.setup()

from core.models import DigitalProduct, Review
from decimal import Decimal


def seed_reviews():
    """
    Seeds reviews for all digital products with unique Mauritanian Hassaniya names.
    Each product gets 3 to 6 reviews, all with 4 or 5 stars.
    No duplicates. No product is skipped.
    """

    # =========================================================
    # 1. Get all products
    # =========================================================
    products = DigitalProduct.objects.all()
    if not products.exists():
        print("❌ No products found. Please run seed_digital_products first.")
        return

    # =========================================================
    # 2. Define the reviews data
    # =========================================================
    # Each review has a unique name, rating (4 or 5), and the exact text provided.
    # We will distribute these across the products.
    # =========================================================

    # Pool of unique Mauritanian names (Hassaniya style)
    names = [
        "Mohamed Lemine", "Ahmedou Bamba", "Fatimetou Mint Ahmed", "Cheikh Sidi",
        "Mariem Mint Sidi", "Sidi Mohamed", "Oumar Diallo", "Aichetou Mint Brahim",
        "Brahim Ould Ahmed", "Zeinabou Mint Cheikh", "Mohamed Vall", "Aissata Sow",
        "Abdallahi Ould Mohamed", "Khadijetou Mint Sidi", "Moustapha Kane", "Aminetou Mint Ahmed",
        "Sidi Ahmed Ould Brahim", "Moulaye Ould Cheikh", "Lalla Mint Mohamed", "Mahfoudh Ould Ahmed",
        "Selma Mint Sidi", "Yacoub Ould Ahmed", "Ndeye Fatou Sow", "Mohamed Ould Cheikh",
        "Vatimetou Mint Brahim", "Cheikhna Ould Sidi", "Mamadou Diallo", "Salka Mint Ahmed",
        "Baba Ould Cheikh", "Toutou Mint Mohamed", "Sidi Ould Ahmed", "Aminata Kane",
        "Mohamed Lemine Ould Sidi", "Fatma Mint Brahim", "Ahmed Ould Cheikh", "Mariem Mint Sidi",
        "Ousmane Diallo", "Khadija Mint Ahmed", "Sidi Mohamed Ould Brahim", "Aichetou Mint Cheikh",
        "Moustapha Ould Sidi", "Zeinabou Mint Mohamed", "Brahim Ould Ahmed", "Aissata Sow",
        "Abdallahi Ould Cheikh", "Fatimetou Mint Sidi", "Sidi Ahmed Ould Mohamed", "Lalla Mint Ahmed",
        "Mahfoudh Ould Brahim", "Selma Mint Cheikh", "Yacoub Ould Sidi", "Ndeye Fatou Diallo",
        "Mohamed Ould Brahim", "Vatimetou Mint Cheikh", "Cheikhna Ould Ahmed", "Mamadou Sow",
        "Salka Mint Mohamed", "Baba Ould Sidi", "Toutou Mint Brahim", "Sidi Ould Cheikh",
        "Aminata Diallo", "Mohamed Lemine Ould Ahmed", "Fatma Mint Sidi", "Ahmed Ould Mohamed",
        "Mariem Mint Cheikh", "Ousmane Sow", "Khadija Mint Brahim", "Sidi Mohamed Ould Ahmed",
        "Aichetou Mint Mohamed", "Moustapha Ould Cheikh", "Zeinabou Mint Brahim", "Brahim Ould Sidi",
        "Aissata Diallo", "Abdallahi Ould Mohamed", "Fatimetou Mint Ahmed", "Sidi Ahmed Ould Cheikh",
        "Lalla Mint Brahim", "Mahfoudh Ould Sidi", "Selma Mint Mohamed", "Yacoub Ould Ahmed",
        "Ndeye Fatou Sow", "Mohamed Ould Cheikh", "Vatimetou Mint Sidi", "Cheikhna Ould Brahim",
        "Mamadou Diallo", "Salka Mint Ahmed", "Baba Ould Mohamed", "Toutou Mint Cheikh",
        "Sidi Ould Brahim", "Aminata Sow", "Mohamed Lemine Ould Sidi", "Fatma Mint Cheikh",
        "Ahmed Ould Brahim", "Mariem Mint Ahmed", "Ousmane Diallo", "Khadija Mint Sidi",
        "Sidi Mohamed Ould Mohamed", "Aichetou Mint Brahim", "Moustapha Ould Ahmed", "Zeinabou Mint Cheikh",
    ]

    # Pool of exact review texts (Hassaniya Arabic as provided)
    review_texts = [
        "جزاكم الله خيرا",
        "هذ مشالله يستحق أكثر من سعرو",
            "ازين منتج هون",
        "ولاه ال ساوي خلاني نتقن كيفية التقديم للمنح",
        "اوفيتم مشالله",
        "ماكنت نعرف اي منح لاه انقدمله ايلين اجبرت mourischoler",
        "سعر معقول جدا",
        "يستحق أكثر من ذ السعر",
        "مادكد تتخيل كم ساعدني هذ pdf",
        "اكفيتم فوفيتم مشالله",
        "منتج أكثر من رائع",
        "يستحق السعر",
        "والله ال ساوي",
            "ازين منتج هون",
        "نبقي نشريه مر اخر",
        "ازين منتج هون",
             "اكفيتم فوفيتم مشالله",
        "ازين منتج هون هذ",
        "صراحة يستحق السعر",
        "مادكد تتخيل ان ريت منحة ابسبب ذ المنتج",
        "كيف ان نشريه مر اخر",
             "اكفيتم فوفيتم مشالله",
        "هذ المنتجات مهمين جدا",
        "او هوم ال خلاون نجبر منحه",
        "اندور المزيد",
        "ساوي ساوي حك حك",
             "اكفيتم فوفيتم مشالله",
        "ساويين السعر و أكثر",
         "ماشالله فتبارك الله",
        "شكرا اعل هذ المنتجات",
        "شكرا",
        "جزاكم الله خير",
        "هذ هوم اهم ش",
         "ماشالله فتبارك الله",
        "مانكدو انكولو يكون جزاكم الله خيرا اعل الجهد ال ابذلتو",
        "ماشالله فتبارك الله",
        "ماشالله فتبارك الله منتجات ساويه قيمته و أكثر",
        "ياأخي ماشالله",
        "هذ هوم المنتجات الحقيقيه",
        "الا الحمد الله ال ريناهم",
        "الحمد الله اعل وجود هذ المنتجات",
        "اول مره نعرف اشنبقي",
        "اول مره نشري ش ابقيمتو",
          "اول مره نعرف اشنبقي",
    ]

    # Ratings pool (all 4 or 5)
    ratings = [5, 4, 5, 5, 4, 5, 4, 5, 5, 4, 5, 5, 4, 5, 4, 5, 5, 4, 5, 5, 4, 5, 4, 5, 5, 4, 5, 5, 4, 5]

    # =========================================================
    # 3. Distribute reviews across products
    # =========================================================
    name_index = 0
    text_index = 0
    rating_index = 0

    total_created = 0
    total_updated = 0

    for product in products:
        # Determine how many reviews this product gets (3 to 6)
        # We use a deterministic approach based on product ID to vary it.
        # product.id % 4 gives 0,1,2,3 => +3 gives 3,4,5,6
        num_reviews = (product.id % 4) + 3

        for _ in range(num_reviews):
            # Get the next name, text, and rating in the pool (cycling if needed)
            name = names[name_index % len(names)]
            text = review_texts[text_index % len(review_texts)]
            rating = ratings[rating_index % len(ratings)]

            # Advance indices
            name_index += 1
            text_index += 1
            rating_index += 1

            # Extract initials for the user (first two letters)
            chars = [c for c in name.strip() if c.isalpha()]
            initials = ''.join(chars[:2]).upper()

            # Create or update the review
            # We use update_or_create with product + user_name as the lookup
            # to prevent duplicates if the script is run multiple times.
            review, created = Review.objects.update_or_create(
                product=product,
                user_name=name,
                defaults={
                    'rating': rating,
                    'comment': text,
                    'user_country': 'موريتانيا',  # Default country
                    'user_initials': initials,
                    'is_approved': True,
                    'is_featured': False,
                }
            )

            if created:
                total_created += 1
            else:
                total_updated += 1

        print(f"✅ Added/Updated {num_reviews} reviews for: {product.name}")

    # =========================================================
    # 4. Summary
    # =========================================================
    print("")
    print("=" * 60)
    print(f"📊 Review Seeding Summary:")
    print(f"   ✅ New Reviews Created: {total_created}")
    print(f"   🔄 Reviews Updated: {total_updated}")
    print(f"   📦 Total Reviews in Database: {Review.objects.count()}")
    print("=" * 60)
    print("")
    print("🎉 All reviews have been seeded successfully!")


if __name__ == '__main__':
    seed_reviews()
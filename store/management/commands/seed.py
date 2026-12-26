from django.core.management.base import BaseCommand

from store.models import Category, Product

DATA = {
    "Gadgets": [
        ("Pocket Projector", "🎬", 7999, "Turn any wall into a cinema. 1080p, built-in speaker, 4 hours of battery.", True),
        ("Glow Desk Lamp", "💡", 1799, "Touch-dimmable lamp with 16 million colours and a wireless charging base.", False),
        ("Buzz Earbuds", "🎧", 2999, "Punchy bass, 28-hour case, and a fit that stays put on a run.", True),
        ("Orbit Smartwatch", "⌚", 4499, "Heart rate, sleep tracking and a bright AMOLED screen that lasts 7 days.", False),
    ],
    "Home & Living": [
        ("Cloud Cushion Set", "🛋️", 1299, "Two oversized cushions in soft bouclé. Zip-off covers go in the wash.", False),
        ("Sunrise Mug", "☕", 449, "Hand-glazed ceramic mug that holds 350 ml and looks great in photos.", True),
        ("Mini Cactus Trio", "🌵", 599, "Three hardy cacti in painted pots. Almost impossible to kill.", False),
        ("Aroma Candle Duo", "🕯️", 799, "Soy wax candles in mango-lime and vanilla-chai, 40 hours each.", False),
    ],
    "Fashion": [
        ("Neon Runner Sneakers", "👟", 3499, "Lightweight knit sneakers with a cushioned sole and reflective trim.", True),
        ("Everyday Backpack", "🎒", 1999, "20 L, water-resistant, with a padded laptop sleeve and hidden pocket.", False),
        ("Sunset Shades", "🕶️", 899, "UV400 sunglasses with gradient lenses and a flexible frame.", False),
        ("Cozy Beanie", "🧢", 399, "Soft-stretch knit beanie in a bright, easy-to-spot colour.", False),
    ],
    "Fun & Games": [
        ("Pixel Arcade Mini", "🕹️", 2499, "Handheld console with 200 built-in retro games and a 3-inch screen.", True),
        ("Puzzle Cube Pro", "🧩", 349, "Speed cube with smooth corner cutting. Includes a beginner guide.", False),
        ("Doodle Pad", "🎨", 999, "Reusable LCD pad with a stylus. Draw, erase, repeat.", False),
        ("Rocket Kite", "🪁", 549, "Easy-launch kite with a 30 m line. Folds into a tiny pouch.", False),
    ],
}


class Command(BaseCommand):
    help = "Fill the database with sample categories and products."

    def handle(self, *args, **options):
        from django.utils.text import slugify

        for cat_name, products in DATA.items():
            category, _ = Category.objects.get_or_create(name=cat_name, slug=slugify(cat_name))
            for name, emoji, price, desc, featured in products:
                Product.objects.update_or_create(
                    slug=slugify(name),
                    defaults=dict(
                        category=category, name=name, emoji=emoji, price=price,
                        description=desc, featured=featured, stock=15,
                    ),
                )
        self.stdout.write(self.style.SUCCESS(f"Seeded {Product.objects.count()} products."))

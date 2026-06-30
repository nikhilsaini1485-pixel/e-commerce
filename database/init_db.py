# init_db.py: Database Initialization Script for TimeZone Watch Store

import os
import sqlite3
from werkzeug.security import generate_password_hash

def init_db():
    db_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(db_dir, 'database.db')
    schema_path = os.path.join(db_dir, 'schema.sql')

    print(f"Connecting to database at: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Read and execute schema
    print("Reading schema.sql...")
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    print("Executing schema...")
    cursor.executescript(schema_sql)
    conn.commit()
    print("Database tables created successfully.")

    # 1. Seed Admin User
    admin_username = 'admin'
    admin_password = 'admin123'
    admin_email = 'admin@timezone.com'
    admin_pw_hash = generate_password_hash(admin_password)

    cursor.execute(
        "INSERT INTO admin (username, password_hash, email) VALUES (?, ?, ?)",
        (admin_username, admin_pw_hash, admin_email)
    )
    print("Admin user seeded successfully (Username: admin, Password: admin123).")

    # 2. Seed Categories
    categories = [
        ("Men's", "Elegant and robust timepieces designed specifically for men."),
        ("Women's", "Sleek, beautiful, and delicate wristwatches for women."),
        ("Smart", "Next-generation smartwatches featuring fitness tracking and connectivity."),
        ("Luxury", "High-end, premium masterpiece watches from world-renowned horological houses."),
        ("Sports", "Durable, water-resistant, and feature-rich watches for active lifestyles.")
    ]
    cursor.executemany("INSERT INTO categories (name, description) VALUES (?, ?)", categories)
    print("Categories seeded.")

    # 3. Seed Brands
    brands = [
        ("Rolex", "Symbol of prestige, luxury, and performance."),
        ("Omega", "Precision and pioneering spirit, famously worn on the Moon."),
        ("Seiko", "Japanese craftsmanship, innovation, and exceptional reliability."),
        ("TAG Heuer", "Avant-garde precision and high-performance racing chronographs."),
        ("Apple", "Leading tech giant redefining smart wearable technology."),
        ("Fossil", "Creative, vintage-inspired lifestyle watches for everyday wear."),
        ("Casio", "Durable, tough, and digital excellence, home of the G-Shock."),
        ("Tissot", "Swiss heritage and quality craftsmanship accessible to all.")
    ]
    cursor.executemany("INSERT INTO brands (name, description) VALUES (?, ?)", brands)
    print("Brands seeded.")

    # Get Category & Brand mappings
    cursor.execute("SELECT id, name FROM categories")
    cat_map = {name: cid for cid, name in cursor.fetchall()}

    cursor.execute("SELECT id, name FROM brands")
    brand_map = {name: bid for bid, name in cursor.fetchall()}

    # Curated Unsplash images for watches to look extremely professional
    img_urls = {
        'luxury_gold': 'https://images.unsplash.com/photo-1547996160-81dfa63595aa?auto=format&fit=crop&w=600&q=80',
        'luxury_steel': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80',
        'sports_dark': 'https://images.unsplash.com/photo-1524805444758-089113d48a6d?auto=format&fit=crop&w=600&q=80',
        'smart_apple': 'https://images.unsplash.com/photo-1434494878577-86c23bcb06b9?auto=format&fit=crop&w=600&q=80',
        'womens_rose': 'https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?auto=format&fit=crop&w=600&q=80',
        'classic_leather': 'https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?auto=format&fit=crop&w=600&q=80',
        'minimalist_black': 'https://images.unsplash.com/photo-1539874754764-5a96559165b0?auto=format&fit=crop&w=600&q=80',
        'sports_chrono': 'https://images.unsplash.com/photo-1614162692292-7ac56d7f7f1e?auto=format&fit=crop&w=600&q=80',
        'luxury_blue': 'https://images.unsplash.com/photo-1612817288484-6f916006741a?auto=format&fit=crop&w=600&q=80',
        'casio_retro': 'https://images.unsplash.com/photo-1526045431048-f857369aba09?auto=format&fit=crop&w=600&q=80'
    }

    # 4. Define 50 watch items (name, brand, category, price, discount, rating, description, stock_qty, img_key, is_featured, is_new, is_best)
    watches_data = [
        # Luxury Category (Rolex, Omega, TAG Heuer, Tissot)
        ("Rolex Submariner Date", "Rolex", "Luxury", 850000.00, 0.0, 4.9, "The ultimate divers' watch reference. Features unidirectional rotatable bezel and solid-link Oyster bracelet.", 5, 'luxury_steel', 1, 0, 1),
        ("Rolex Cosmograph Daytona", "Rolex", "Luxury", 1250000.00, 0.0, 5.0, "Designed to meet the demands of professional racing drivers. High-precision mechanical chronograph movement.", 3, 'luxury_gold', 1, 1, 0),
        ("Rolex Datejust 41", "Rolex", "Luxury", 690000.00, 2.0, 4.8, "The archetype of the modern watch, thanks to aesthetics and functions that transcend changes in fashion.", 8, 'luxury_blue', 0, 0, 0),
        ("Omega Seamaster Diver 300M", "Omega", "Luxury", 480000.00, 5.0, 4.8, "Famous dive watch since 1993, modern collection combines ocean heritage with Omega technology.", 10, 'luxury_blue', 1, 0, 1),
        ("Omega Speedmaster Professional Moonwatch", "Omega", "Luxury", 590000.00, 3.0, 4.9, "One of the world's most iconic timepieces, having played a part in all six lunar missions.", 6, 'minimalist_black', 1, 1, 1),
        ("Omega Constellation Globemaster", "Omega", "Luxury", 620000.00, 0.0, 4.7, "The world's first Master Chronometer, setting new standards of horological quality and performance.", 4, 'classic_leather', 0, 0, 0),
        ("TAG Heuer Carrera Chronograph", "TAG Heuer", "Luxury", 380000.00, 8.0, 4.7, "A sporty, elegant watch powered by the Calibre Heuer 02 automatic movement with 80 hours power reserve.", 7, 'sports_chrono', 0, 1, 0),
        ("TAG Heuer Monaco Calibre 11", "TAG Heuer", "Luxury", 520000.00, 0.0, 4.9, "The classic square-cased blue chronograph, made legendary on the wrist of Steve McQueen in 'Le Mans'.", 3, 'luxury_steel', 0, 0, 1),
        ("Tissot Heritage 1938 Automatic", "Tissot", "Luxury", 72000.00, 5.0, 4.6, "Vintage-inspired Swiss watch commemorating classic watchmaking heritage with chronometer-certified precision.", 12, 'classic_leather', 0, 0, 0),

        # Men's Category (Seiko, Fossil, Casio, Tissot)
        ("Seiko Presage Cocktail Time", "Seiko", "Men's", 42000.00, 10.0, 4.8, "Inspired by fine Japanese cocktails. Features a textured blue sunray dial and polished steel markers.", 15, 'luxury_blue', 1, 1, 1),
        ("Seiko Alpinist Prospex", "Seiko", "Men's", 68000.00, 5.0, 4.7, "Land sports icon with internal rotating compass ring, green dial, gold markers, and premium leather strap.", 10, 'classic_leather', 0, 0, 0),
        ("Tissot PRX Powermatic 80", "Tissot", "Men's", 58000.00, 5.0, 4.9, "Slim steel watch with 70s integrated bracelet design and waffle dial. Powered by Swiss Powermatic movement.", 20, 'luxury_steel', 1, 1, 1),
        ("Tissot Le Locle Powermatic 80", "Tissot", "Men's", 54000.00, 8.0, 4.7, "Classic dress watch named after Tissot's home town in Swiss Jura mountains. Elegant Roman numerals.", 15, 'classic_leather', 0, 0, 0),
        ("Fossil Heritage Automatic Black", "Fossil", "Men's", 22000.00, 15.0, 4.3, "Showcases mechanical movement details with a see-through skeleton back case and textured dial.", 18, 'minimalist_black', 0, 0, 0),
        ("Fossil Grant Chronograph Leather", "Fossil", "Men's", 11995.00, 20.0, 4.4, "Classic design meets modern construction. Roman numerals pair with subdials for styling.", 25, 'classic_leather', 0, 0, 1),
        ("Casio Edifice Chronograph EFR", "Casio", "Men's", 14995.00, 12.0, 4.5, "Sporty design with solid stainless steel bands, stopwatch, and water resistance up to 100 meters.", 30, 'sports_chrono', 0, 0, 0),
        ("Casio Enticer Blue Dial", "Casio", "Men's", 4995.00, 10.0, 4.4, "Minimalist everyday casual watch with stainless steel strap and vibrant blue analog display.", 40, 'luxury_blue', 0, 0, 0),
        ("Seiko 5 Sports Automatic Steel", "Seiko", "Men's", 26000.00, 15.0, 4.6, "Affordable automatic legend featuring modern styling, day-date window, and 100m water resistance.", 22, 'sports_dark', 0, 1, 0),

        # Women's Category (Fossil, Casio, Seiko, Tissot, Rolex)
        ("Fossil Carlie Mini Rose Gold", "Fossil", "Women's", 9995.00, 10.0, 4.4, "Elegant design featuring a warm rose gold-plated casing and delicate white leather strap.", 25, 'womens_rose', 0, 1, 0),
        ("Fossil Jacqueline Mother of Pearl", "Fossil", "Women's", 10995.00, 15.0, 4.5, "Sophisticated watch featuring a glistening mother-of-pearl dial and crystal markers.", 20, 'womens_rose', 0, 0, 1),
        ("Casio Vintage Digital Rose Gold", "Casio", "Women's", 5995.00, 5.0, 4.7, "Retro digital chic design with LED backlight, stopwatch, daily alarm, and steel mesh bracelet.", 50, 'casio_retro', 1, 1, 1),
        ("Casio Sheen Multi-Hand Steel", "Casio", "Women's", 11995.00, 10.0, 4.3, "Premium fashion statement studded with Swarovski crystals and featuring day/date subdials.", 15, 'womens_rose', 0, 0, 0),
        ("Seiko Lukia Automatic Pearl", "Seiko", "Women's", 45000.00, 8.0, 4.6, "Feminine elegance with a textured dial, diamonds markers, and high-quality automatic caliber.", 8, 'womens_rose', 0, 0, 0),
        ("Tissot Lovely Square Gold", "Tissot", "Women's", 32000.00, 5.0, 4.8, "Gorgeous tiny square timepiece resembling jewelry. Perfect for formal evenings.", 12, 'luxury_gold', 1, 0, 0),
        ("Rolex Lady-Datejust 28", "Rolex", "Luxury", 580000.00, 0.0, 4.9, "Prestige and femininity combined. 18ct yellow gold set with diamond indices.", 2, 'luxury_gold', 0, 0, 0),
        ("Omega De Ville Prestige Dewdrop", "Omega", "Luxury", 390000.00, 0.0, 4.8, "Delicate design details with dewdrop lugs holding a mother of pearl dial and diamond markers.", 4, 'womens_rose', 0, 0, 0),
        ("Fossil Stella Chronograph Rose", "Fossil", "Women's", 12995.00, 25.0, 4.2, "Bold chunky rose gold tone chronograph with glitz topring bezel.", 18, 'womens_rose', 0, 0, 0),

        # Smart Category (Apple, Fossil)
        ("Apple Watch Ultra 2 Titanium", "Apple", "Smart", 89900.00, 2.0, 4.9, "The ultimate sports and adventure watch. Built with aerospace-grade titanium and up to 36-hour battery life.", 15, 'smart_apple', 1, 1, 1),
        ("Apple Watch Series 9 GPS", "Apple", "Smart", 41900.00, 8.0, 4.8, "Smarter, brighter, and more powerful watch. Features double tap gesture control and advanced health sensors.", 30, 'smart_apple', 1, 1, 0),
        ("Apple Watch SE 2nd Gen", "Apple", "Smart", 29900.00, 10.0, 4.6, "All the essentials. Easy ways to track activity, monitor heart health, and stay connected.", 45, 'smart_apple', 0, 0, 1),
        ("Fossil Gen 6 Smartwatch Smoke", "Fossil", "Smart", 24995.00, 20.0, 4.1, "Wear OS by Google smartwatch. Faster charging, wellness tracking, and custom watch faces.", 25, 'minimalist_black', 0, 0, 0),
        ("Fossil Gen 6 Hybrid Wellness", "Fossil", "Smart", 19995.00, 15.0, 4.2, "Combines classic analog look with smart features. Up to 2-week battery life and e-ink display.", 20, 'classic_leather', 0, 0, 0),
        ("Apple Watch Hermès Series 9", "Apple", "Smart", 139900.00, 0.0, 4.9, "Exclusive collaboration featuring premium Hermès leather straps and designer interface designs.", 5, 'classic_leather', 1, 0, 0),
        ("Casio G-Shock G-Squad Smart", "Casio", "Smart", 18995.00, 10.0, 4.5, "Rugged sports tracker with optical heart rate monitor, GPS tracker, and solar-assisted charging.", 15, 'sports_dark', 0, 1, 0),
        ("Fossil Machine Smartwatch Gen 6", "Fossil", "Smart", 22995.00, 18.0, 4.3, "Masculine knurled bezel smartwatch in dark steel styling with health metrics tracking.", 14, 'minimalist_black', 0, 0, 0),

        # Sports Category (Casio G-Shock, Seiko Prospex, TAG Heuer Aquaracer)
        ("Casio G-Shock Mudmaster Carbon", "Casio", "Sports", 34995.00, 10.0, 4.9, "Built to withstand harsh environments. Triple sensor (compass, altimeter, thermometer) and mud-resist casing.", 15, 'sports_dark', 1, 0, 1),
        ("Casio G-Shock Classic GA-2100", "Casio", "Sports", 9995.00, 5.0, 4.8, "The famous 'CasiOak' octagon bezel watch. Ultra-tough carbon core guard structure.", 60, 'minimalist_black', 1, 1, 1),
        ("Casio G-Shock Rangeman Solar", "Casio", "Sports", 27995.00, 10.0, 4.8, "Survivor watch equipped with solar power, multi-band 6 atomic timekeeping, and triple sensor.", 12, 'sports_dark', 0, 0, 0),
        ("Seiko Prospex Speedtimer Solar", "Seiko", "Sports", 55000.00, 8.0, 4.7, "Solar chronograph inspired by Seiko's rich sports timing history. Stunning panda dial.", 15, 'sports_chrono', 1, 1, 0),
        ("Seiko Prospex 'Monster' Automatic", "Seiko", "Sports", 42000.00, 12.0, 4.6, "Aggressive dive watch with professional-grade ISO certification and lumibrite indexes.", 10, 'sports_dark', 0, 0, 0),
        ("Seiko Prospex Sumo Diver", "Seiko", "Sports", 72000.00, 10.0, 4.7, "Substantial professional dive watch with automatic caliber and deep blue waffle dial.", 8, 'luxury_blue', 0, 0, 0),
        ("TAG Heuer Aquaracer Professional 300", "TAG Heuer", "Sports", 280000.00, 5.0, 4.8, "Premium luxury tool watch built to handle depths of up to 300m. Elegant black dial.", 9, 'sports_dark', 1, 0, 1),
        ("TAG Heuer Aquaracer Solargraph", "TAG Heuer", "Sports", 240000.00, 10.0, 4.7, "Solar powered adventure companion crafted in lightweight titanium for outstanding comfort.", 6, 'sports_dark', 0, 1, 0),
        ("Tissot Seastar 1000 Chronograph", "Tissot", "Sports", 52000.00, 10.0, 4.6, "Diver chronograph with screw-down crown, ceramic bezel ring, and Swiss quartz movement.", 14, 'sports_chrono', 0, 0, 0),
        ("Tissot T-Touch Connect Solar", "Tissot", "Sports", 98000.00, 5.0, 4.5, "Swiss connected watch with solar-powered tactile screen, altimeter, and activity tracker.", 7, 'sports_dark', 0, 0, 0),
        ("Casio Edifice Scuderia AlphaTauri", "Casio", "Sports", 24995.00, 15.0, 4.5, "Special F1 team edition watch with carbon fiber dial and high-speed multi-hand chronograph.", 10, 'sports_chrono', 0, 1, 0),

        # Extra entries to make sure we hit > 50 watches (Total so far: 44)
        # Let's add 7 more to make it 51 total!
        ("Rolex Explorer II", "Rolex", "Luxury", 790000.00, 0.0, 4.8, "Designed for adventurers and cave explorers. Features a distinct 24-hour orange hand and steel bezel.", 4, 'luxury_steel', 0, 0, 0),
        ("Omega Seamaster Aqua Terra", "Omega", "Luxury", 440000.00, 5.0, 4.7, "Excellent tribute to Omega’s rich maritime heritage. Features teak concept dial resembling yacht decks.", 7, 'luxury_steel', 0, 0, 0),
        ("Seiko Presage Sharp Edged", "Seiko", "Men's", 74000.00, 10.0, 4.7, "Modern style watch highlighting traditional Japanese patterns on dial with high-grade automatic movement.", 11, 'minimalist_black', 0, 1, 0),
        ("Tissot Classic Dream Quartz", "Tissot", "Men's", 24000.00, 8.0, 4.5, "An everyday classic dress watch with minimalist indicators and comfortable leather band.", 25, 'classic_leather', 0, 0, 0),
        ("Fossil Gen 6 Smartwatch Rose", "Fossil", "Smart", 24995.00, 15.0, 4.2, "Smartwatch featuring rose gold-tone stainless steel mesh bracelet and advanced fitness tracking.", 18, 'womens_rose', 0, 0, 0),
        ("Casio G-Shock Mudmaster Gold", "Casio", "Sports", 38995.00, 10.0, 4.8, "Rugged G-Shock styling with luxury gold accents on hands and dial. Super illuminator LED.", 10, 'sports_dark', 0, 0, 0),
        ("Fossil Machine Chronograph Black", "Fossil", "Men's", 13995.00, 20.0, 4.4, "Industrial-inspired watch with knurled bezel detail, black steel band, and stopwatch.", 22, 'minimalist_black', 0, 0, 0)
    ]

    watches = []
    for name, bname, cname, price, discount, rating, desc, stock, img_key, feat, new, best in watches_data:
        bid = brand_map[bname]
        cid = cat_map[cname]
        img_url = img_urls.get(img_key, img_urls['luxury_steel'])
        
        watches.append((
            name, bid, cid, price, discount, rating, desc, stock, img_url, feat, new, best
        ))

    cursor.executemany(
        """
        INSERT INTO watches (
            name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url, is_featured, is_new_arrival, is_best_seller
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        watches
    )
    print(f"Successfully seeded {len(watches)} watch products.")

    conn.commit()
    conn.close()
    print("Database connection closed. Seeding process complete.")

if __name__ == '__main__':
    init_db()

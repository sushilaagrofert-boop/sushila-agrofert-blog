#!/usr/bin/env python3
"""
Sushila Agrofert Daily SEO Blog Engine (15 Unique Posts / Day).
Publishes Google-indexable HTML articles, sitemap.xml, robots.txt, rss.xml,
and keyword tracker directly to GitHub Pages for www.sushilaagrofert.com.
"""
import argparse
import csv
import datetime
import html
import json
import os
from typing import Dict, List, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POSTS_DIR = os.path.join(BASE_DIR, "posts")
STATE_PATH = os.path.join(BASE_DIR, "blog_state.json")
TRACKER_PATH = os.path.join(BASE_DIR, "keywords_tracker.csv")
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
SITEMAP_PATH = os.path.join(BASE_DIR, "sitemap.xml")
ROBOTS_PATH = os.path.join(BASE_DIR, "robots.txt")
RSS_PATH = os.path.join(BASE_DIR, "rss.xml")

STORE_URL = "https://www.sushilaagrofert.com"
BLOG_BASE_URL = "https://sushilaagrofert-boop.github.io/sushila-agrofert-blog"
POSTS_PER_DAY = 15

os.makedirs(POSTS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Rich Botanical, Regional, Product & Problem Datasets (400+ Unique Combinations)
# ---------------------------------------------------------------------------

PLANTS: List[Dict] = [
    {"name": "Monstera Deliciosa", "type": "Indoor Aroid", "sun": "Bright indirect light", "water": "When top 2 inches feel dry", "pot": "10–14 inch aerated pot", "mix": "40% Cocopeat + 25% Coco Chips + 20% Vermicompost + 15% Perlite", "product": "Chunky Aroid Potting Mix & Coco Chips"},
    {"name": "Snake Plant (Sansevieria)", "type": "Air-Purifying Succulent", "sun": "Low to bright indirect light", "water": "Every 14–21 days", "pot": "6–10 inch terracotta pot", "mix": "40% Red Soil + 35% Perlite/Sand + 15% Vermicompost + 10% Cocopeat", "product": "Succulent & Cactus Quick-Drain Mix"},
    {"name": "Fiddle Leaf Fig (Ficus lyrata)", "type": "Architectural Indoor Tree", "sun": "4–6 hrs bright filtered morning sun", "water": "When top 2 inches dry", "pot": "12–16 inch heavy planter", "mix": "35% Red Soil + 30% Cocopeat + 20% Vermicompost + 15% Perlite", "product": "Organic Potting Soil & Vermicompost"},
    {"name": "Desi Rose (Gulab)", "type": "Flowering Shrub", "sun": "5–6 hrs direct morning sun", "water": "Alternate days in winter, daily in summer", "pot": "12–14 inch pot or grow bag", "mix": "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Bone Meal & Perlite", "product": "Pure Vermicompost & Organic Bone Meal"},
    {"name": "Hibiscus (Gudhal)", "type": "Tropical Flowering Shrub", "sun": "5+ hrs direct sunlight", "water": "Keep evenly moist without waterlogging", "pot": "12–15 inch grow bag", "mix": "40% Screened Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Perlite", "product": "Vermicompost & Biofertilizer Bloom Booster"},
    {"name": "Mogra (Arabian Jasmine)", "type": "Fragrant Climber/Shrub", "sun": "5–6 hrs bright sunlight", "water": "Deep watering when top inch dries", "pot": "12 inch earthen or fabric pot", "mix": "35% Red Soil + 35% Vermicompost + 20% Cocopeat + 10% Bone Meal", "product": "Organic Potting Mix & Bone Meal"},
    {"name": "Tulsi (Holy Basil)", "type": "Sacred Culinary Herb", "sun": "4–5 hrs gentle morning sun", "water": "Light daily watering in summer, alternate days in winter", "pot": "10–12 inch earthen pot", "mix": "40% Red Soil + 30% Cocopeat + 25% Vermicompost + 5% Perlite", "product": "100% Natural Organic Potting Mix"},
    {"name": "Curry Leaf (Kadi Patta)", "type": "Perennial Kitchen Tree", "sun": "5–6 hrs direct sun", "water": "When top 1.5 inches dry", "pot": "14–18 inch deep grow bag", "mix": "45% Red Soil + 30% Vermicompost + 15% Cocopeat + 10% Sand/Perlite", "product": "Fruiting & Kitchen Garden Soil Mix"},
    {"name": "Cherry Tomato", "type": "Fruiting Vegetable", "sun": "6+ hrs full sun", "water": "Consistent moisture at root base", "pot": "12x12 or 15x15 inch grow bag", "mix": "35% Red Soil + 35% Vermicompost + 20% Cocopeat + 10% Perlite & Bone Meal", "product": "Fruiting Plant Potting Mix"},
    {"name": "Green Chilli (Mirchi)", "type": "Kitchen Vegetable", "sun": "5–6 hrs direct sunlight", "water": "When top inch dries out", "pot": "12x12 inch fabric grow bag", "mix": "35% Red Soil + 30% Vermicompost + 25% Cocopeat + 10% Perlite", "product": "Fruiting Plant Potting Mix & Biofertilizers"},
    {"name": "Coriander (Dhania)", "type": "Winter & Balcony Herb", "sun": "3–4 hrs gentle sunlight", "water": "Mist or light pour every 1–2 days", "pot": "6–8 inch deep rectangular trough", "mix": "45% Washed Cocopeat + 35% Sieved Vermicompost + 20% Perlite", "product": "Washed Cocopeat & Pure Vermicompost"},
    {"name": "Spinach (Palak)", "type": "Leafy Winter Crop", "sun": "4 hrs direct sunlight", "water": "Keep soil evenly damp, never swampy", "pot": "18x6 inch wide grow bag", "mix": "40% Cocopeat + 35% Vermicompost + 15% Red Soil + 10% Perlite", "product": "Terrace Leafy Greens Soil Blend"},
    {"name": "Kagzi Lemon (Nimbu)", "type": "Container Citrus Tree", "sun": "6–8 hrs full sunlight", "water": "Deep watering when top 2 inches dry", "pot": "18x18 inch heavy grow bag", "mix": "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Bone Meal & Perlite", "product": "Fruiting Plant Potting Mix & Bone Meal"},
    {"name": "Phalaenopsis Orchid", "type": "Epiphytic Flowering Orchid", "sun": "Bright filtered light (no harsh noon sun)", "water": "Soak-and-drain once every 5–7 days", "pot": "Clear slotted orchid pot", "mix": "55% Chunky Coco Chips + 25% Pine Bark + 10% Garden Coal + 10% LECA", "product": "Orchid Potting Mix & Coco Chips"},
    {"name": "Jade Plant (Crassula ovata)", "type": "Lucky Indoor Succulent", "sun": "3–4 hrs morning sun", "water": "Every 10–14 days when leaves soften slightly", "pot": "6–8 inch terracotta pot", "mix": "45% Perlite/Coarse Sand + 25% Red Soil + 20% Vermicompost + 10% Cocopeat", "product": "Succulent & Cactus Potting Mix"},
    {"name": "Peace Lily (Spathiphyllum)", "type": "Shade-Tolerant Bloomer", "sun": "Low to medium indirect light", "water": "When top inch dries or leaves droop slightly", "pot": "8–10 inch well-drained pot", "mix": "45% Cocopeat + 25% Vermicompost + 20% Perlite + 10% Garden Coal", "product": "Indoor Plant Potting Mix & Garden Coal"},
    {"name": "Areca Palm", "type": "Air-Purifying Indoor Palm", "sun": "Bright filtered balcony or window light", "water": "When top 2 inches feel dry", "pot": "12–16 inch deep planter", "mix": "40% Cocopeat + 25% Red Soil + 20% Vermicompost + 15% Perlite", "product": "Organic Potting Mix & Perlite"},
    {"name": "Money Plant (Golden Pothos)", "type": "Trailing Vertical Vine", "sun": "Low to bright indirect light", "water": "Weekly or semi-hydro in LECA", "pot": "Hanging basket, wall pocket, or glass jar", "mix": "50% Cocopeat + 25% Vermicompost + 15% Perlite + 10% Coco Chips", "product": "Vertical Garden Mix & LECA Clay Balls"},
    {"name": "Aglaonema (Chinese Evergreen)", "type": "Colorful Indoor Foliage", "sun": "Medium indirect light", "water": "When top 2 inches dry", "pot": "8–10 inch pot", "mix": "45% Cocopeat + 25% Perlite + 20% Vermicompost + 10% Coco Chips", "product": "Indoor Foliage Potting Mix"},
    {"name": "Syngonium (Arrowhead Plant)", "type": "Vertical & Tabletop Plant", "sun": "Indirect bright to medium light", "water": "Every 5–7 days", "pot": "Vertical wall pocket or 8 inch pot", "mix": "50% Cocopeat + 25% Vermicompost + 15% Perlite + 10% Coco Fiber", "product": "Vertical Garden Mix"},
    {"name": "Bougainvillea", "type": "Drought-Tolerant Sun Bloomer", "sun": "6+ hrs blazing sun", "water": "Let dry slightly between waterings to trigger blooms", "pot": "12–16 inch terracotta or grow bag", "mix": "50% Red Soil + 25% Coarse Sand/Perlite + 15% Vermicompost + 10% Bone Meal", "product": "Screened Red Soil & Bone Meal"},
    {"name": "Adenium (Desert Rose)", "type": "Caudex Flowering Succulent", "sun": "6+ hrs direct sun", "water": "Sparingly once soil is completely dry", "pot": "Shallow wide bonsai/terracotta bowl", "mix": "50% Coarse Sand/Perlite + 25% Coco Chips + 15% Vermicompost + 10% Garden Coal", "product": "Succulent & Cactus Mix & Garden Coal"},
    {"name": "Marigold (Genda)", "type": "Winter & Festive Bloomer", "sun": "5–6 hrs full sun", "water": "Every 2 days in winter", "pot": "8–10 inch pot", "mix": "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Perlite", "product": "Organic Potting Mix & Vermicompost"},
    {"name": "Strawberry", "type": "Cool-Season Balcony Fruit", "sun": "5–6 hrs mild sun", "water": "Keep evenly moist, mulch with coco chips", "pot": "8–10 inch hanging basket or grow bag", "mix": "45% Cocopeat + 30% Vermicompost + 15% Perlite + 10% Peat Moss", "product": "Peat Moss, Cocopeat & Perlite"},
    {"name": "Aloe Vera", "type": "Medicinal Succulent", "sun": "4–5 hrs bright indirect or morning sun", "water": "Every 10–14 days", "pot": "8–10 inch wide terracotta pot", "mix": "45% Coarse Sand/Perlite + 35% Red Soil + 20% Vermicompost", "product": "Succulent & Cactus Potting Mix"},
]

SEASONS = [
    {"slug": "winter-care", "label": "Winter Gardening", "focus": "Prevent cold waterlogging, adjust morning watering, and boost winter flowering"},
    {"slug": "summer-heat", "label": "Summer Heatwave Protection", "focus": "Lock moisture with cocopeat and mulch to survive 40°C+ Indian afternoons"},
    {"slug": "monsoon-rot", "label": "Monsoon Drainage & Fungus Shield", "focus": "Increase aeration with perlite, coco chips, and garden coal to prevent fungal root rot"},
    {"slug": "spring-repotting", "label": "Spring Growth & Repotting", "focus": "Refresh depleted pots with nutrient-rich vermicompost and bone meal"},
]

CITIES = [
    {"city": "Mumbai", "climate": "humid coastal balconies & heavy monsoon rain", "tip": "Use extra perlite and coco chips so salt-air humidity never causes root rot."},
    {"city": "Pune", "climate": "pleasant mornings and dry summer afternoons", "tip": "Blend 35% washed cocopeat with vermicompost to keep terrace grow bags cool."},
    {"city": "Bengaluru", "climate": "year-round mild garden-friendly weather", "tip": "Combine chunky coco chips, perlite, and red loam for explosive foliage growth."},
    {"city": "Delhi NCR", "climate": "chilly winter fog and extreme 45°C summer heat", "tip": "Use breathable fabric grow bags and winter-friendly airy mixes to protect roots."},
    {"city": "Kolhapur", "climate": "rich agricultural heritage, warm summers & lush monsoons", "tip": "Amend heavy local clay with washed cocopeat, perlite, and pure vermicompost."},
    {"city": "Hyderabad", "climate": "bright sunny terraces and warm dry winds", "tip": "Top-mulch grow bags with coco husk chips to cut watering frequency in half."},
    {"city": "Chennai", "climate": "tropical coastal heat and high sunlight intensity", "tip": "Pair shade nets with moisture-buffering cocopeat and biofertilizers."},
    {"city": "Ahmedabad", "climate": "intense dry heat and mineral-heavy tap water", "tip": "Add horticultural garden coal and peat moss to buffer salt buildup in pots."},
    {"city": "Kolkata", "climate": "high humidity and prolonged monsoon showers", "tip": "Rely on fast-draining perlite and terracotta pots to keep roots oxygenated."},
    {"city": "Jaipur", "climate": "arid sunshine and cool winter nights", "tip": "Use moisture-retaining cocopeat in winter veggies and gritty sand mixes for desert blooms."},
]

COMPARISONS: List[Tuple[str, str, str, str, str]] = [
    ("Cocopeat", "Peat Moss", "Eco-friendly Indian coconut pith vs imported acidic bog moss", "Cocopeat excels in moisture retention & reuse; Peat Moss wins for acid-loving seeds & ferns.", "Washed Cocopeat & Imported Peat Moss"),
    ("Vermicompost", "Raw Cow Dung Manure", "Earthworm-digested humus vs aged farmyard manure", "Vermicompost is odorless, weed-free, and safe indoors; raw manure can burn tender roots if under-composted.", "Pure Earthworm Vermicompost"),
    ("Expanded Perlite", "River Sand", "Lightweight volcanic glass vs heavy construction sand", "Perlite keeps terrace roofs light and never compacts; sand adds heavy mineral weight.", "Expanded Perlite"),
    ("LECA Clay Balls", "Garden Pebbles", "Porous hydroton pebbles vs solid river stones", "LECA breathes air and wicks water for semi-hydroponics; solid pebbles trap stale water at pot bottoms.", "LECA Clay Balls"),
    ("Coco Chips", "Pine Bark", "Chunky coconut husk cubes vs aged softwood bark", "Coco chips resist rot longer in tropical humidity while giving orchid and Monstera roots airy grip.", "Chunky Coco Chips & Orchid Mix"),
    ("Bone Meal", "Synthetic NPK", "Slow-release organic phosphorus & calcium vs chemical salts", "Bone meal builds long-term bloom health without killing beneficial soil microbes.", "Organic Bone Meal & Biofertilizers"),
    ("Screened Red Soil", "Black Cotton Soil", "Porous iron-rich red loam vs sticky clay soil", "Red soil drains cleanly in pots when mixed with cocopeat; black soil turns into hard bricks in containers.", "Screened Red Soil & Organic Potting Mix"),
    ("Fabric Grow Bags", "Plastic Nursery Pots", "Breathable geotextile bags vs non-porous plastic", "Grow bags air-prune roots naturally and prevent heat buildup on sunny Indian terraces.", "Lightweight Terrace Potting Mix"),
]

PROBLEMS: List[Tuple[str, str, str, str]] = [
    ("Yellowing Leaves on Indoor Plants", "Overwatering & compacted, oxygen-starved soil", "Repot into an airy blend of 40% cocopeat, 25% perlite, and 20% vermicompost, and check moisture 2 inches deep before watering.", "Indoor Airy Potting Mix & Perlite"),
    ("White Mold or Fungus on Soil Surface", "Stagnant indoor air + excessive damp organic matter", "Scrape off the fuzzy top layer, mix 10% horticultural garden coal into the upper soil, and allow the top inch to dry between waterings.", "Multipurpose Garden Coal & Perlite"),
    ("Fungus Gnats Flying Around Houseplants", "Wet topsoil decomposing around plant stems", "Top-dress pots with a 1-inch dry layer of LECA clay balls or perlite and switch to bottom watering.", "LECA Clay Balls & Expanded Perlite"),
    ("Flower Drop in Lemon, Tomato & Chilli", "Phosphorus/calcium deficiency or erratic watering", "Work 2 tablespoons of bone meal and 1 cup of vermicompost into the topsoil and water consistently each morning.", "Organic Bone Meal & Vermicompost"),
    ("Hard, Crusted Soil Water Won't Soak Into", "Hydrophobic clay soil devoid of organic fiber", "Loosen the pot gently and blend in 40% pre-moistened washed cocopeat plus 20% vermicompost.", "Washed Cocopeat & Vermicompost"),
    ("Black Mushy Stems (Root Rot)", "Waterlogged pot without drainage aggregates", "Trim blackened roots cleanly, dust cuts with cinnamon or bio-fungicide, and replant in a perlite + garden coal fast-draining mix.", "Expanded Perlite & Garden Coal"),
    ("Brown Crispy Leaf Tips on Peace Lily & Palms", "Dry indoor AC air or tap-water salt accumulation", "Flush the pot with clean water monthly, add 5% garden coal to bind excess salts, and mist foliage lightly.", "Garden Coal & Cocopeat Mix"),
    ("Slow Seed Germination in Seedling Trays", "Heavy garden soil crushing fragile sprouts", "Sow seeds into sterile 70% fine cocopeat + 20% fine perlite + 10% sieved vermicompost for effortless sprouting.", "Seed-Starting Fine Cocopeat & Perlite"),
    ("Stunted Leaf Growth Despite Regular Watering", "Exhausted potting medium depleted of micro-nutrients", "Top-dress every pot with fresh pure earthworm vermicompost and drench with biofertilizer tea every 21 days.", "Pure Organic Vermicompost & Biofertilizers"),
    ("Leggy, Stretched Succulent Stems", "Low indoor sunlight combined with overly rich wet soil", "Move to a bright sunny sill (4+ hrs) and transition into a gritty 50% perlite/sand succulent mix.", "Succulent & Cactus Potting Mix"),
]

PLAYBOOKS: List[Tuple[str, str, str]] = [
    ("How to Build a Weight-Safe Terrace Garden Without Damaging Your Roof Slab", "terrace garden weight limit soil India", "Replace heavy clay soil with a 60% lighter cocopeat + perlite + vermicompost terrace mix."),
    ("10-Minute Weekend Plant Care Routine for Busy Gen-Z Plant Parents", "easy indoor plant care routine India", "Finger-check moisture, wipe leaf dust, rotate pots for even growth, and feed monthly with odorless vermicompost."),
    ("Beginner's Essential 5-Item Organic Gardening Kit for Indian Apartments", "home gardening starter kit India", "Keep washed cocopeat, pure vermicompost, expanded perlite, bone meal, and garden coal ready on hand."),
    ("How to Reuse Old Potting Soil Safely Without Spreading Root Fungus", "reuse old potting soil India", "Sun-solarize old soil for 48 hours, then recharge with 30% fresh vermicompost, 20% cocopeat, 10% perlite, and garden coal."),
    ("Pet-Safe Organic Fertilizers & Indoor Plants for Homes with Dogs and Cats", "pet safe indoor plants fertilizer India", "Avoid toxic synthetic pellets; stick to pure vermicompost, washed cocopeat, Spider Plants, and Areca Palms."),
    ("Complete Seasonal Fertilizing Calendar for Indian Terrace & Balcony Gardens", "organic fertilizer schedule India", "Adjust feeding cadence across winter blooms, pre-summer fruiting, monsoon immunity, and autumn repotting."),
]


def slugify(text: str) -> str:
    """Create a URL-safe lowercase hyphenated slug."""
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-")


def build_topic_pool() -> List[Dict]:
    """Build an interleaved pool of 430+ non-repeating SEO article blueprints."""
    plant_guides: List[Dict] = []
    regional_guides: List[Dict] = []
    comparison_guides: List[Dict] = []
    troubleshooting_guides: List[Dict] = []
    playbook_guides: List[Dict] = []

    # 1. Plant x Season combinations (25 * 4 = 100 unique posts)
    for season in SEASONS:
        for p in PLANTS:
            title = f"{p['name']} {season['label']} Guide: Soil Mix & Care Tips in India"
            slug = slugify(f"{p['name']}-{season['slug']}-india")
            plant_guides.append({
                "category": "Plant Care Guide",
                "slug": slug,
                "title": title,
                "seo_title": f"{p['name']} {season['label']} Care & Soil Mix | Sushila Agrofert",
                "meta_description": f"Grow a thriving {p['name']} during {season['label'].lower()} in India. Exact potting soil ratio, watering rhythm, and organic fertilizer tips.",
                "primary_keyword": f"{p['name'].lower()} {season['label'].lower()} India",
                "trending_keywords": [
                    f"best potting mix for {p['name'].lower()} India",
                    f"{p['name'].lower()} care in Indian homes",
                    f"{season['label'].lower()} plant tips India",
                    "organic potting soil online India",
                ],
                "lsi_keywords": [p["type"].lower(), "cocopeat", "vermicompost", "perlite drainage", "terrace and balcony garden"],
                "featured_product": f"Sushila Agrofert {p['product']}",
                "intro": f"Caring for {p['name']} ({p['type']}) during {season['label'].lower()} in India requires balancing root aeration and moisture. {season['focus']}.",
                "table_rows": [
                    ("Ideal Light", p["sun"]),
                    ("Watering Cadence", p["water"]),
                    ("Container Size", p["pot"]),
                    ("Recommended Soil Mix", p["mix"]),
                    ("Seasonal Priority", season["focus"]),
                ],
                "steps": [
                    f"Prepare a fresh, breathable substrate using: {p['mix']}.",
                    f"Choose a {p['pot']} with unobstructed drainage holes at the base.",
                    f"Position your {p['name']} where it receives {p['sun'].lower()}.",
                    f"Feed every 21–30 days with 100% organic vermicompost or biofertilizer from www.sushilaagrofert.com.",
                ],
                "faqs": [
                    (f"What is the best soil mix for {p['name']} in India?", f"Use an airy organic blend of {p['mix']} to prevent compaction and nourish roots."),
                    (f"How often should I water {p['name']} during {season['label'].lower()}?", f"Follow the moisture test: {p['water']}. Always let excess water drain freely."),
                ],
            })

    # 2. City x Plant Care combinations (10 * 25 = 250 unique posts)
    for city in CITIES:
        for p in PLANTS:
            title = f"Growing {p['name']} in {city['city']}: Best Potting Soil & Climate Care"
            slug = slugify(f"growing-{p['name']}-in-{city['city']}-potting-mix")
            regional_guides.append({
                "category": "Regional Gardening",
                "slug": slug,
                "title": title,
                "seo_title": f"{p['name']} Care in {city['city']} | Soil & Balcony Guide",
                "meta_description": f"Local balcony & terrace guide for growing {p['name']} in {city['city']}. Tailored organic potting soil ratios and climate care.",
                "primary_keyword": f"{p['name'].lower()} care {city['city'].lower()}",
                "trending_keywords": [
                    f"balcony gardening in {city['city'].lower()}",
                    f"buy potting mix online {city['city'].lower()}",
                    f"best soil for {p['name'].lower()} India",
                    "organic vermicompost delivery India",
                ],
                "lsi_keywords": [city["city"].lower(), "balcony pots", "grow bags", "organic fertilizer", "cocopeat"],
                "featured_product": f"Sushila Agrofert {p['product']}",
                "intro": f"Home gardeners in {city['city']} deal with {city['climate']}. To help {p['name']} thrive on your {city['city']} balcony or terrace, {city['tip'].lower()}",
                "table_rows": [
                    ("Local Climate Profile", city["climate"].capitalize()),
                    ("Regional Soil Adjustment", city["tip"]),
                    ("Base Potting Formula", p["mix"]),
                    ("Sunlight Needed", p["sun"]),
                    ("Container Recommendation", p["pot"]),
                ],
                "steps": [
                    f"Avoid heavy local construction soil; start with {p['mix']}.",
                    f"Apply {city['city']}-specific adjustment: {city['tip']}",
                    f"Water on schedule ({p['water']}) and avoid midday leaf scorching.",
                    f"Order clean, ready-to-use organic mixes directly at {STORE_URL}.",
                ],
                "faqs": [
                    (f"Does {p['name']} grow well in {city['city']} balconies?", f"Yes! With {p['sun'].lower()} and an aerated potting mix ({p['mix']}), {p['name']} thrives in {city['city']}."),
                    (f"Where can I buy organic potting soil in {city['city']}?", f"You can order clean cocopeat, vermicompost, perlite, and custom mixes online from www.sushilaagrofert.com with pan-India delivery."),
                ],
            })

    # 3. Product Comparisons (8 * 4 seasons = 32 unique posts)
    for season in SEASONS:
        for a, b, subtitle, verdict, prod in COMPARISONS:
            title = f"{a} vs. {b} for {season['label']} in India: Complete Comparison"
            slug = slugify(f"{a}-vs-{b}-{season['slug']}-india")
            comparison_guides.append({
                "category": "Substrate Comparison",
                "slug": slug,
                "title": title,
                "seo_title": f"{a} vs {b} ({season['label']}) | Sushila Agrofert",
                "meta_description": f"Comparing {a} vs {b} for Indian home gardens during {season['label'].lower()}. {verdict}",
                "primary_keyword": f"{a.lower()} vs {b.lower()} India",
                "trending_keywords": [
                    f"{a.lower()} for plants India",
                    f"{b.lower()} vs {a.lower()} potting mix",
                    f"best gardening soil ingredients {season['label'].lower()}",
                    "buy organic gardening supplies India",
                ],
                "lsi_keywords": [a.lower(), b.lower(), "soil aeration", "root health", "organic gardening"],
                "featured_product": f"Sushila Agrofert {prod}",
                "intro": f"Choosing between {a} and {b} ({subtitle}) becomes even more important during {season['label'].lower()}. {verdict}",
                "table_rows": [
                    ("Comparison Focus", subtitle),
                    ("Seasonal Context", f"{season['label']} — {season['focus']}"),
                    ("Expert Verdict", verdict),
                    ("Recommended Blend", f"Combine {a} smartly with pure vermicompost and perlite for balanced growth."),
                ],
                "steps": [
                    "Evaluate your plant type: desert succulents need fast drainage, while leafy herbs love steady moisture.",
                    f"Check drainage holes before filling containers with {a} or {b}.",
                    "Top-dress mature plants monthly with earthworm vermicompost for continuous microbial nutrition.",
                    f"Explore pure {prod} online at {STORE_URL}.",
                ],
                "faqs": [
                    (f"Which is better during {season['label'].lower()}: {a} or {b}?", verdict),
                    (f"Can I mix {a} and vermicompost together?", "Yes! Blending structural substrates with nutrient-rich vermicompost creates a complete living potting mix."),
                ],
            })

    # 4. Troubleshooting Guides x 3 plant groups = 30 unique posts
    groups = ["Indoor Houseplants", "Terrace Vegetable Grow Bags", "Balcony Flowering Pots"]
    for grp in groups:
        for prob, cause, fix, prod in PROBLEMS:
            title = f"How to Fix {prob} in {grp} (Organic Solution)"
            slug = slugify(f"fix-{prob}-{grp}-india")
            troubleshooting_guides.append({
                "category": "Plant Troubleshooting",
                "slug": slug,
                "title": title,
                "seo_title": f"Fix {prob} ({grp}) | Sushila Agrofert Guide",
                "meta_description": f"Learn why {prob.lower()} happens in {grp.lower()} and the exact organic soil & nutrition fix for Indian homes.",
                "primary_keyword": f"how to fix {prob.lower()} India",
                "trending_keywords": [
                    f"{prob.lower()} cause and solution",
                    f"{grp.lower()} plant care India",
                    "organic root rot treatment India",
                    "best potting soil for healthy roots",
                ],
                "lsi_keywords": ["root aeration", "organic soil fix", "vermicompost", "perlite", "garden coal"],
                "featured_product": f"Sushila Agrofert {prod}",
                "intro": f"Seeing {prob.lower()} in your {grp.lower()} is stressful, but it is almost always reversible once you fix the root zone. Primary root cause: {cause}.",
                "table_rows": [
                    ("Symptom", prob),
                    ("Root Cause", cause),
                    ("Immediate Organic Fix", fix),
                    ("Recommended Input", prod),
                ],
                "steps": [
                    "Inspect the root ball and drainage holes before adding extra water or fertilizer.",
                    fix,
                    "Pause heavy feeding for 7 days after repotting so feeder roots can recover cleanly.",
                    f"Source pure {prod} directly from {STORE_URL}.",
                ],
                "faqs": [
                    (f"What causes {prob.lower()} in {grp.lower()}?", f"Most commonly: {cause}."),
                    ("Will changing to an organic potting mix prevent this problem?", "Yes—clean, aerated substrates with cocopeat, perlite, and vermicompost eliminate 80% of container stress."),
                ],
            })

    # 5. Playbooks & Checklists x 4 seasons = 24 unique posts
    for season in SEASONS:
        for title_base, kw, summary in PLAYBOOKS:
            title = f"{title_base} ({season['label']} Edition)"
            slug = slugify(f"{title_base}-{season['slug']}")
            playbook_guides.append({
                "category": "Gardening Playbook",
                "slug": slug,
                "title": title,
                "seo_title": f"{title_base[:48]} | Sushila Agrofert",
                "meta_description": f"{summary} Actionable {season['label'].lower()} checklist for Indian home gardeners.",
                "primary_keyword": kw,
                "trending_keywords": [
                    kw,
                    f"{season['label'].lower()} balcony gardening India",
                    "organic potting mix recipes India",
                    "sushila agrofert gardening supplies",
                ],
                "lsi_keywords": ["terrace garden", "cocopeat", "vermicompost", "grow bags", "organic plant food"],
                "featured_product": "Sushila Agrofert Complete Organic Gardening Range",
                "intro": f"{summary} Tailor this practical checklist for {season['label'].lower()} across Indian balconies and terraces.",
                "table_rows": [
                    ("Core Objective", summary),
                    ("Seasonal Focus", season["focus"]),
                    ("Key Substrates", "Washed Cocopeat, Pure Vermicompost, Expanded Perlite, Bone Meal"),
                    ("Direct Store", STORE_URL),
                ],
                "steps": [
                    "Audit existing pots for drainage holes and compacted clay crust.",
                    "Stock core organic ingredients: cocopeat for lightness, vermicompost for microbes, perlite for oxygen.",
                    f"Apply seasonal adjustment: {season['focus']}.",
                    f"Visit {STORE_URL} to restock clean, chemical-free gardening inputs.",
                ],
                "faqs": [
                    ("Can beginners follow this organic gardening routine?", "Yes—every step uses safe, natural soil amendments that won't burn roots."),
                    ("Where can I order authentic organic potting blends online in India?", f"Visit {STORE_URL} for direct-from-manufacturer potting mixes, cocopeat, vermicompost, and more."),
                ],
            })

    # Interleave across all 5 categories so each daily 15-post batch has rich variety
    buckets = [plant_guides, comparison_guides, troubleshooting_guides, regional_guides, playbook_guides]
    pool: List[Dict] = []
    max_len = max(len(b) for b in buckets)
    for i in range(max_len):
        for b in buckets:
            if i < len(b):
                pool.append(b[i])
    return pool


def load_state() -> Dict:
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"next_index": 0, "posts": []}


def save_state(state: Dict) -> None:
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def render_post_html(item: Dict, date_str: str, related: List[Dict]) -> str:
    """Render an SEO-optimized HTML blog article with JSON-LD schema and internal links."""
    canonical = f"{BLOG_BASE_URL}/posts/{item['filename']}"
    all_kws = [item["primary_keyword"]] + item["trending_keywords"] + item["lsi_keywords"]
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": item["title"],
                "description": item["meta_description"],
                "datePublished": date_str,
                "dateModified": date_str,
                "mainEntityOfPage": canonical,
                "author": {"@type": "Organization", "name": "Sushila Agrofert", "url": STORE_URL},
                "publisher": {"@type": "Organization", "name": "Sushila Agrofert", "url": STORE_URL},
                "keywords": ", ".join(all_kws),
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in item["faqs"]
                ],
            },
        ],
    }

    rows_html = "\n".join(
        f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>"
        for k, v in item["table_rows"]
    )
    steps_html = "\n".join(f"<li>{html.escape(s)}</li>" for s in item["steps"])
    faqs_html = "\n".join(
        f"<div class='faq'><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>"
        for q, a in item["faqs"]
    )
    tags_html = "\n".join(
        f"<span class='tag'>{html.escape(t)}</span>"
        for t in [item["primary_keyword"]] + item["trending_keywords"]
    )
    rel_html = "\n".join(
        f"<li><a href='{html.escape(r['filename'])}'>{html.escape(r['title'])}</a></li>"
        for r in related
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(item['seo_title'])}</title>
  <meta name="description" content="{html.escape(item['meta_description'])}" />
  <meta name="keywords" content="{html.escape(', '.join(all_kws))}" />
  <link rel="canonical" href="{html.escape(canonical)}" />
  <meta property="og:title" content="{html.escape(item['seo_title'])}" />
  <meta property="og:description" content="{html.escape(item['meta_description'])}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{html.escape(canonical)}" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.72; color: #1b2a20; max-width: 800px; margin: 0 auto; padding: 28px 20px 60px; background: #fafaf6; }}
    nav a {{ color: #2b6a3b; text-decoration: none; font-weight: 600; font-size: 14px; }}
    header {{ border-bottom: 1px solid #dde5da; padding-bottom: 18px; margin: 16px 0 26px; }}
    .eyebrow {{ font-size: 12px; text-transform: uppercase; letter-spacing: 1.3px; color: #367b44; font-weight: 700; }}
    h1 {{ font-family: Georgia, serif; font-size: 31px; line-height: 1.25; margin: 8px 0 10px; color: #12261b; }}
    h2 {{ font-family: Georgia, serif; font-size: 22px; margin-top: 30px; color: #1d4c2c; }}
    h3 {{ font-size: 17px; margin: 0 0 6px; color: #12261b; }}
    .meta {{ font-size: 14px; color: #566b5c; }}
    .tags {{ display: flex; flex-wrap: wrap; gap: 7px; margin-top: 14px; }}
    .tag {{ background: #e8f3ea; color: #225831; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
    table {{ width: 100%; border-collapse: collapse; margin: 18px 0; background: #fff; border: 1px solid #dfe6dc; }}
    th, td {{ text-align: left; padding: 11px 14px; border-bottom: 1px solid #ebf0e9; font-size: 15px; }}
    th {{ width: 34%; background: #f2f7f2; color: #1d4c2c; }}
    .cta {{ background: #143722; color: #fff; padding: 24px; border-radius: 12px; margin: 30px 0; }}
    .cta a {{ display: inline-block; margin-top: 12px; background: #73b743; color: #fff; text-decoration: none; padding: 10px 18px; border-radius: 999px; font-weight: 700; }}
    .faq {{ background: #fff; border: 1px solid #e2e8df; border-radius: 10px; padding: 15px 18px; margin-bottom: 12px; }}
    .related {{ background: #f3f7f2; padding: 18px 22px; border-radius: 10px; margin-top: 28px; }}
    .related a {{ color: #1d4c2c; text-decoration: none; font-weight: 600; }}
  </style>
</head>
<body>
  <nav><a href="../index.html">&larr; All Sushila Agrofert Guides</a> &bull; <a href="{STORE_URL}" target="_blank" rel="noopener">Visit Store: www.sushilaagrofert.com</a></nav>
  <header>
    <div class="eyebrow">{html.escape(item['category'])} &bull; Sushila Agrofert Journal</div>
    <h1>{html.escape(item['title'])}</h1>
    <div class="meta">Published {html.escape(date_str)} &bull; Target Keyword: <strong>{html.escape(item['primary_keyword'])}</strong></div>
    <div class="tags">{tags_html}</div>
  </header>
  <main>
    <p>{html.escape(item['intro'])}</p>
    <h2>Quick Reference &amp; Specifications</h2>
    <table>{rows_html}</table>
    <h2>Step-by-Step Best Practices</h2>
    <ol>{steps_html}</ol>
    <div class="cta">
      <h3>Shop {html.escape(item['featured_product'])}</h3>
      <p>100% natural, chemical-free potting mixes, washed cocopeat, pure vermicompost, perlite, and plant nutrition shipped pan-India from Kolhapur.</p>
      <a href="{STORE_URL}" target="_blank" rel="noopener">Order Online at www.sushilaagrofert.com &rarr;</a>
    </div>
    <h2>Frequently Asked Questions</h2>
    {faqs_html}
    <section class="related">
      <h3>Related Gardening Guides</h3>
      <ul>{rel_html}</ul>
    </section>
  </main>
</body>
</html>
"""


def rebuild_site_files(posts: List[Dict], today_str: str) -> None:
    """Rebuild index.html, sitemap.xml, robots.txt, rss.xml, and keywords_tracker.csv."""
    # 1. CSV Keyword Tracker
    with open(TRACKER_PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Date", "Category", "Title", "Primary Keyword", "Trending Keywords", "Public URL"])
        for p in posts:
            w.writerow([
                p["date"], p["category"], p["title"], p["primary_keyword"],
                " | ".join(p["trending_keywords"]), f"{BLOG_BASE_URL}/posts/{p['filename']}"
            ])

    # 2. sitemap.xml
    urls_xml = [
        f"  <url><loc>{BLOG_BASE_URL}/</loc><lastmod>{today_str}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>"
    ]
    for p in reversed(posts):
        urls_xml.append(
            f"  <url><loc>{BLOG_BASE_URL}/posts/{html.escape(p['filename'])}</loc>"
            f"<lastmod>{p['date']}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>"
        )
    with open(SITEMAP_PATH, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.write("\n".join(urls_xml))
        f.write("\n</urlset>\n")

    # 3. robots.txt
    with open(ROBOTS_PATH, "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BLOG_BASE_URL}/sitemap.xml\n")

    # 4. rss.xml (latest 30 posts)
    rss_items = []
    for p in reversed(posts[-30:]):
        link = f"{BLOG_BASE_URL}/posts/{html.escape(p['filename'])}"
        rss_items.append(
            f"  <item><title>{html.escape(p['title'])}</title><link>{link}</link>"
            f"<guid>{link}</guid><pubDate>{p['date']}</pubDate>"
            f"<description>{html.escape(p['meta_description'])}</description></item>"
        )
    with open(RSS_PATH, "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>\n'
                f'  <title>Sushila Agrofert Gardening &amp; Soil SEO Blog</title>\n'
                f'  <link>{BLOG_BASE_URL}/</link>\n'
                f'  <description>Daily organic gardening, potting soil, cocopeat &amp; vermicompost guides by Sushila Agrofert.</description>\n')
        f.write("\n".join(rss_items))
        f.write("\n</channel></rss>\n")

    # 5. index.html
    cards = []
    for p in reversed(posts):
        cards.append(
            f"<article class='card'>"
            f"<div class='meta'>{html.escape(p['date'])} &bull; {html.escape(p['category'])}</div>"
            f"<h2><a href='posts/{html.escape(p['filename'])}'>{html.escape(p['title'])}</a></h2>"
            f"<p>{html.escape(p['meta_description'])}</p>"
            f"<div class='kw'>Keyword: <strong>{html.escape(p['primary_keyword'])}</strong></div>"
            f"</article>"
        )
    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sushila Agrofert Gardening &amp; Potting Soil Journal</title>
  <meta name="description" content="Daily guides on organic potting mix, cocopeat, vermicompost, perlite, and Indian terrace &amp; indoor gardening from Sushila Agrofert." />
  <link rel="alternate" type="application/rss+xml" title="Sushila Agrofert Blog RSS" href="rss.xml" />
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 900px; margin: 0 auto; padding: 32px 20px; background: #fafaf6; color: #1b2a20; }}
    header {{ background: #143722; color: #fff; padding: 28px; border-radius: 14px; margin-bottom: 28px; }}
    header h1 {{ font-family: Georgia, serif; margin: 0 0 8px; font-size: 30px; }}
    header a {{ color: #9ae06c; font-weight: 700; text-decoration: none; }}
    .stats {{ font-size: 14px; color: #cce3cf; margin-top: 10px; }}
    .card {{ background: #fff; border: 1px solid #e1e8de; border-radius: 12px; padding: 18px 22px; margin-bottom: 14px; }}
    .meta {{ font-size: 12px; text-transform: uppercase; letter-spacing: 1px; color: #367b44; font-weight: 700; }}
    .card h2 {{ margin: 6px 0 8px; font-size: 20px; font-family: Georgia, serif; }}
    .card a {{ color: #143722; text-decoration: none; }}
    .kw {{ font-size: 13px; color: #4f6456; }}
  </style>
</head>
<body>
  <header>
    <h1>Sushila Agrofert — Botanical &amp; Soil SEO Journal</h1>
    <p>Daily gardening guides, potting mix recipes, and plant care solutions crafted for Indian home gardens. Shop at <a href="{STORE_URL}" target="_blank" rel="noopener">www.sushilaagrofert.com</a></p>
    <div class="stats">Total Published Guides: {len(posts)} &bull; <a href="sitemap.xml">Sitemap</a> &bull; <a href="rss.xml">RSS Feed</a></div>
  </header>
  {''.join(cards)}
</body>
</html>
"""
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(index_html)


def generate_batch(count: int = POSTS_PER_DAY) -> None:
    pool = build_topic_pool()
    state = load_state()
    idx = state.get("next_index", 0)
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")

    existing_slugs = {p["slug"] for p in state.get("posts", [])}
    batch: List[Dict] = []
    checked = 0

    while len(batch) < count and checked < len(pool):
        candidate = pool[idx % len(pool)]
        idx += 1
        checked += 1
        if candidate["slug"] in existing_slugs:
            continue
        filename = f"{today_str}_{candidate['slug']}.html"
        entry = {
            **candidate,
            "date": today_str,
            "filename": filename,
        }
        batch.append(entry)
        existing_slugs.add(candidate["slug"])

    all_posts = state.get("posts", []) + [
        {
            "date": b["date"],
            "category": b["category"],
            "slug": b["slug"],
            "title": b["title"],
            "meta_description": b["meta_description"],
            "primary_keyword": b["primary_keyword"],
            "trending_keywords": b["trending_keywords"],
            "filename": b["filename"],
        }
        for b in batch
    ]

    for i, item in enumerate(batch):
        related = [r for j, r in enumerate(batch) if j != i][:4]
        out_path = os.path.join(POSTS_DIR, item["filename"])
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(render_post_html(item, today_str, related))

    state["next_index"] = idx % len(pool)
    state["last_run"] = today_str
    state["posts"] = all_posts
    save_state(state)

    rebuild_site_files(all_posts, today_str)
    print(f"Generated & published {len(batch)} unique SEO blog posts for {today_str}. Total posts: {len(all_posts)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate daily SEO blog posts for Sushila Agrofert.")
    parser.add_argument("--count", type=int, default=POSTS_PER_DAY, help="Number of posts to generate per run")
    args = parser.parse_args()
    generate_batch(count=args.count)

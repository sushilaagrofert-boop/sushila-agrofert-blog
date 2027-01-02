#!/usr/bin/env python3
"""
Sushila Agrofert 2-Hourly SEO Blog Engine.
Publishes one unique, Google-indexable HTML article per run (12 posts/day by default),
along with sitemap.xml, robots.txt, rss.xml, and keyword tracker directly to
GitHub Pages for www.sushilaagrofert.com.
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
BLOG_BASE_URL = "https://blog.sushilaagrofert.com"
POSTS_PER_RUN = 1

os.makedirs(POSTS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Rich Botanical, Regional, Product & Problem Datasets (1,300+ Unique Combinations)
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
    {"name": "Anthurium (Flamingo Flower)", "type": "Indoor Blooming Aroid", "sun": "Bright indirect light", "water": "When top 2 inches feel dry", "pot": "8–12 inch aerated pot", "mix": "40% Cocopeat + 25% Coco Chips + 20% Vermicompost + 15% Perlite", "product": "Chunky Aroid Potting Mix & Coco Chips"},
    {"name": "ZZ Plant (Zamioculcas zamiifolia)", "type": "Low-Light Indoor Foliage", "sun": "Low to bright indirect light", "water": "Every 14–21 days when fully dry", "pot": "8–10 inch pot with drainage holes", "mix": "35% Cocopeat + 25% Perlite + 20% Vermicompost + 20% Red Soil", "product": "Indoor Airy Potting Mix & Perlite"},
    {"name": "Rubber Plant (Ficus elastica)", "type": "Bold Indoor Foliage Tree", "sun": "4–5 hrs bright filtered light", "water": "When top 2 inches are dry", "pot": "10–14 inch heavy planter", "mix": "35% Red Soil + 30% Cocopeat + 20% Vermicompost + 15% Perlite", "product": "Organic Potting Soil & Vermicompost"},
    {"name": "Spider Plant (Chlorophytum comosum)", "type": "Pet-Safe Hanging Foliage", "sun": "Bright indirect light", "water": "When top inch feels dry", "pot": "8–10 inch hanging basket", "mix": "45% Cocopeat + 25% Vermicompost + 20% Perlite + 10% Coco Chips", "product": "Indoor Foliage Potting Mix & Perlite"},
    {"name": "Christmas Cactus (Schlumbergera)", "type": "Winter Blooming Succulent", "sun": "Bright indirect light with short winter days", "water": "When top half of soil is dry", "pot": "6–8 inch shallow pot", "mix": "40% Coco Chips + 25% Perlite + 20% Vermicompost + 15% Red Soil", "product": "Succulent & Cactus Potting Mix"},
    {"name": "Chrysanthemum (Guldaudi)", "type": "Winter Flowering Pot Plant", "sun": "5–6 hrs direct morning sun", "water": "Keep evenly moist during bud formation", "pot": "8–10 inch pot", "mix": "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Perlite", "product": "Pure Vermicompost & Organic Bone Meal"},
    {"name": "Dahlia", "type": "Winter & Spring Bloomer", "sun": "5–6 hrs bright sun", "water": "Deep watering when top 2 inches dry", "pot": "12–14 inch pot or grow bag", "mix": "35% Red Soil + 30% Vermicompost + 20% Cocopeat + 15% Perlite", "product": "Organic Potting Mix & Bone Meal"},
    {"name": "Gerbera Daisy", "type": "Winter Balcony Bloomer", "sun": "4–5 hrs morning sun", "water": "Keep soil lightly moist, avoid crown wetness", "pot": "8–10 inch pot with raised drainage", "mix": "40% Cocopeat + 30% Vermicompost + 20% Perlite + 10% Garden Coal", "product": "Organic Potting Mix & Perlite"},
    {"name": "Petunia", "type": "Winter Flowering Balcony Trailer", "sun": "5+ hrs direct sun", "water": "Twice daily in dry weather, lightly in winter", "pot": "10–12 inch hanging basket", "mix": "45% Cocopeat + 30% Vermicompost + 15% Perlite + 10% Garden Coal", "product": "Washed Cocopeat & Vermicompost"},
    {"name": "Dwarf Guava", "type": "Terrace Fruit Tree", "sun": "6+ hrs direct sunlight", "water": "Deep watering when top 2 inches dry", "pot": "18–20 inch heavy grow bag", "mix": "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Perlite & Bone Meal", "product": "Fruiting Plant Potting Mix & Bone Meal"},
    {"name": "Dwarf Pomegranate", "type": "Container Fruit Tree", "sun": "6+ hrs direct sun", "water": "Let top 2 inches dry between deep waterings", "pot": "16–18 inch pot", "mix": "45% Red Soil + 25% Vermicompost + 20% Cocopeat + 10% Perlite", "product": "Screened Red Soil & Organic Potting Mix"},
    {"name": "Philodendron Birkin", "type": "Variegated Indoor Foliage", "sun": "Medium to bright indirect light", "water": "When top 2 inches dry", "pot": "8–10 inch aerated pot", "mix": "40% Cocopeat + 25% Coco Chips + 20% Vermicompost + 15% Perlite", "product": "Chunky Aroid Potting Mix & Coco Chips"},
    {"name": "Brinjal (Baingan)", "type": "Kitchen Garden Fruiting Vegetable", "sun": "6+ hrs direct sun", "water": "Even moisture at root zone", "pot": "14–15 inch grow bag", "mix": "35% Red Soil + 35% Vermicompost + 20% Cocopeat + 10% Perlite", "product": "Fruiting Plant Potting Mix & Vermicompost"},
    {"name": "Fenugreek (Methi)", "type": "Winter Leafy Herb", "sun": "3–4 hrs gentle sun", "water": "Light daily moisture", "pot": "8–10 inch shallow trough", "mix": "45% Washed Cocopeat + 35% Vermicompost + 20% Perlite", "product": "Washed Cocopeat & Pure Vermicompost"},
    {"name": "Kalanchoe", "type": "Winter Flowering Succulent", "sun": "4–5 hrs bright morning sun", "water": "Every 10–14 days when soil is dry", "pot": "6–8 inch terracotta pot", "mix": "50% Perlite/Coarse Sand + 25% Cocopeat + 15% Vermicompost + 10% Garden Coal", "product": "Succulent & Cactus Potting Mix"},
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
    {"city": "Lucknow", "climate": "warm plains with chilly winter mornings and hot dry summers", "tip": "Amend clay-heavy local soil with 35% washed cocopeat, 20% vermicompost, and 10% perlite for airy balcony pots."},
    {"city": "Chandigarh", "climate": "clear seasons with cold winter nights and bright summer sun", "tip": "Use moisture-buffering cocopeat in winter and top-mulch with coco chips before the summer heat."},
    {"city": "Indore", "climate": "mild winters, bright sunshine, and dry summer winds", "tip": "Blend washed cocopeat with perlite and vermicompost so terrace grow bags stay light and cool."},
    {"city": "Surat", "climate": "humid coastal weather with heavy monsoon showers", "tip": "Add extra perlite and coco chips so humid air never leaves roots sitting in stagnant water."},
    {"city": "Nagpur", "climate": "hot, dry summers and cool, clear winters", "tip": "Use coco chips as a top mulch and choose breathable fabric grow bags for terrace plants."},
    {"city": "Patna", "climate": "humid summers, monsoon rains, and foggy winter mornings", "tip": "Mix washed cocopeat and coarse perlite to keep winter watering safe and roots aerated."},
    {"city": "Bhopal", "climate": "pleasant winters, dry heat, and windy terrace afternoons", "tip": "Buffer moisture with cocopeat and vermicompost, and shield pots from hot afternoon wind."},
    {"city": "Kochi", "climate": "tropical humidity and frequent heavy rainfall", "tip": "Rely on fast-draining perlite, coco chips, and raised pot feet so roots never stay waterlogged."},
    {"city": "Coimbatore", "climate": "warm tropical days and breezy dry spells", "tip": "Combine cocopeat for moisture retention with coarse perlite for quick drainage in grow bags."},
    {"city": "Guwahati", "climate": "high humidity, long monsoon showers, and mild winters", "tip": "Keep roots oxygenated with chunky coco chips, perlite, and clean garden coal in every pot."},
    {"city": "Ludhiana", "climate": "cold winter mornings, bright summers, and dry winds", "tip": "Mix sieved red soil with cocopeat and vermicompost to stop winter pots from crusting."},
    {"city": "Visakhapatnam", "climate": "humid coastal heat and strong sea breezes", "tip": "Use extra perlite, garden coal, and terracotta pots to flush salts and keep roots breathing."},
    {"city": "Nashik", "climate": "pleasant winters, warm days, and cool nights", "tip": "Blend cocopeat and vermicompost for balanced moisture on sunny terraces and balcony railings."},
    {"city": "Dehradun", "climate": "cool winters, misty mornings, and mild summers", "tip": "Avoid overwatering in winter fog by adding perlite and placing pots where morning sun reaches them."},
    {"city": "Ranchi", "climate": "mild winters, moderate monsoon, and clear sunny days", "tip": "Combine cocopeat, vermicompost, and coarse sand or perlite for steady growth across seasons."},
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
    ("Coco Chips", "LECA Clay Balls", "Chunky coconut husk cubes vs porous expanded clay pebbles", "Coco chips hold gentle moisture around orchid and aroid roots; LECA excels for semi-hydro and drainage layers.", "Chunky Coco Chips & LECA Clay Balls"),
    ("Vermiculite", "Perlite", "Moisture-retaining mica mineral vs airy volcanic glass", "Perlite is better for Indian balcony mixes that need drainage; vermiculite suits seed-starting and moisture-loving cuttings.", "Expanded Perlite & Seed-Starting Mix"),
    ("Cocopeat", "Coco Chips", "Fine coconut pith vs chunky coconut husk cubes", "Cocopeat holds water and buffers young roots; coco chips create air pockets for orchids, aroids, and succulents.", "Washed Cocopeat & Chunky Coco Chips"),
    ("Organic Vermicompost", "Chemical NPK Fertilizer", "Microbe-rich earthworm castings vs fast-acting synthetic salts", "Vermicompost feeds soil life gently without salt burn; synthetic NPK gives a quick dose but does not improve soil structure.", "Pure Earthworm Vermicompost & Biofertilizers"),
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
    ("Orchid Bud Drop or Bud Blast", "Sudden temperature swings, dry air, or ethylene near ripening fruit", "Keep the orchid in stable bright indirect light, away from fruit bowls and AC vents, and water only when the chunky mix nears dryness.", "Orchid Mix & Coco Chips"),
    ("Sunburn White or Brown Patches on Leaves", "Sudden exposure to harsh afternoon sun after shade or indoor growth", "Move the pot to filtered morning sun, trim only fully dead tissue, and keep roots evenly hydrated with a cocopeat-perlite mix.", "Indoor Airy Potting Mix & Perlite"),
    ("Soil Pulling Away from Pot Sides", "Peat or cocopeat shrinking after drying out completely", "Rehydrate slowly from the bottom, then repot into fresh cocopeat, vermicompost, and perlite that holds moisture evenly.", "Washed Cocopeat & Vermicompost"),
]

PLAYBOOKS: List[Tuple[str, str, str]] = [
    ("How to Build a Weight-Safe Terrace Garden Without Damaging Your Roof Slab", "terrace garden weight limit soil India", "Replace heavy clay soil with a 60% lighter cocopeat + perlite + vermicompost terrace mix."),
    ("10-Minute Weekend Plant Care Routine for Busy Gen-Z Plant Parents", "easy indoor plant care routine India", "Finger-check moisture, wipe leaf dust, rotate pots for even growth, and feed monthly with odorless vermicompost."),
    ("Beginner's Essential 5-Item Organic Gardening Kit for Indian Apartments", "home gardening starter kit India", "Keep washed cocopeat, pure vermicompost, expanded perlite, bone meal, and garden coal ready on hand."),
    ("How to Reuse Old Potting Soil Safely Without Spreading Root Fungus", "reuse old potting soil India", "Sun-solarize old soil for 48 hours, then recharge with 30% fresh vermicompost, 20% cocopeat, 10% perlite, and garden coal."),
    ("Pet-Safe Organic Fertilizers & Indoor Plants for Homes with Dogs and Cats", "pet safe indoor plants fertilizer India", "Avoid toxic synthetic pellets; stick to pure vermicompost, washed cocopeat, Spider Plants, and Areca Palms."),
    ("Complete Seasonal Fertilizing Calendar for Indian Terrace & Balcony Gardens", "organic fertilizer schedule India", "Adjust feeding cadence across winter blooms, pre-summer fruiting, monsoon immunity, and autumn repotting."),
    ("Monsoon-to-Winter Soil Transition Checklist for Indian Balconies", "monsoon to winter plant care India", "Reduce watering, refresh tired potting mix, and add perlite plus vermicompost before winter root growth begins."),
    ("How to Save Water in Summer Terrace Gardens with Cocopeat Mulch", "water saving terrace garden India", "Use washed cocopeat in the mix and a coco chip top mulch to cut watering frequency during peak heat."),
    ("Orchid Repotting Checklist for Indian Homes", "orchid repotting checklist India", "Check root health, pre-soak chunky orchid mix, and repot after flowering into a slotted pot with coco chips and charcoal."),
    ("Balcony Kitchen Garden Setup Under ₹2,000", "budget balcony kitchen garden India", "Start with three grow bags, washed cocopeat, vermicompost, perlite, and easy winter crops like methi, coriander, and chilli."),
    ("How to Choose Between Grow Bags and Terracotta Pots", "grow bags vs terracotta pots India", "Match the container to your plant: grow bags for fruiting terrace crops, terracotta for succulents and sun-loving roots."),
    ("Festive Plant Gifting Guide: Soil & Care Cards", "plant gifting guide India", "Pair a healthy indoor plant with a ready-to-use potting mix and a simple care card for a useful, low-cost gift."),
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


def build_product_spotlights() -> List[Dict]:
    """High-intent, product-specific guides targeting trending Google gardening queries."""

    def guide(
        slug: str,
        title: str,
        seo_title: str,
        meta_description: str,
        primary_keyword: str,
        trending_keywords: List[str],
        lsi_keywords: List[str],
        featured_product: str,
        intro: str,
        table_rows: List[Tuple[str, str]],
        steps: List[str],
        faqs: List[Tuple[str, str]],
        product_url: str = STORE_URL,
    ) -> Dict:
        return {
            "category": "Product Spotlight",
            "slug": slug,
            "title": title,
            "seo_title": seo_title,
            "meta_description": meta_description,
            "primary_keyword": primary_keyword,
            "trending_keywords": trending_keywords,
            "lsi_keywords": lsi_keywords,
            "featured_product": featured_product,
            "product_url": product_url,
            "intro": intro,
            "table_rows": table_rows,
            "steps": steps,
            "faqs": faqs,
        }

    return [
        guide(
            slug="orchid-potting-mix-india-repotting-guide",
            title="Orchid Potting Mix in India: 2027 Repotting Guide to Revive Phalaenopsis Roots & Rebloom",
            seo_title="Orchid Potting Mix India: 2027 Repotting & Rebloom Guide",
            meta_description="Repot Phalaenopsis orchids in India with the right chunky orchid potting mix, coco chips, charcoal and bark. Root rot fix, mix ratio and rebloom tips.",
            primary_keyword="orchid potting mix india",
            trending_keywords=["orchid potting mix india", "how to repot orchid", "orchid root rot", "coco chips for orchids", "best fertilizer for orchids to bloom"],
            lsi_keywords=["orchid care india", "phalaenopsis orchid care india", "orchid bark", "chunky mix", "drainage and aeration"],
            featured_product="Sushila Agrofert Orchid Mix 3 kg (Chunky Orchid Potting Mix)",
            intro="Indoor orchids are one of the fastest-growing houseplant categories in 2027, and healthy roots are the secret to repeat blooms. A chunky orchid potting mix built from bark, coco chips, and charcoal gives Indian orchid roots the air and drainage they need.",
            table_rows=[
                ("Best For", "Phalaenopsis, Dendrobium, Oncidium and other epiphytic orchids"),
                ("Sushila Orchid Mix 3 kg", "Coarse bark, activated charcoal and coco chips for maximum root aeration"),
                ("When to Repot", "After flowering, or whenever bark breaks down or roots turn mushy"),
                ("Typical Price", "₹522 for the 3 kg pack (M.R.P. ₹699) on www.sushilaagrofert.com"),
            ],
            steps=[
                "Water the orchid lightly the day before repotting so roots are pliable.",
                "Trim mushy, hollow or black roots with sterilised scissors and dust cuts with cinnamon.",
                "Pre-soak Sushila Agrofert Orchid Mix 3 kg for 10 minutes, drain, and fill a clear slotted pot.",
                "Backfill chunks between roots, keep the leaf crown above the mix, and wait 2–3 days before watering.",
            ],
            faqs=[
                ("What is the best orchid potting mix in India?", "Use a chunky, fast-draining mix such as Sushila Agrofert Orchid Mix 3 kg made from coarse bark, activated charcoal, and coco chips. Never use dense garden soil for epiphytic orchids."),
                ("How do I fix orchid root rot?", "Remove the pot, cut away mushy brown roots, dust cuts with cinnamon, and repot into a fresh chunky orchid mix in a slotted pot. Wait 2–3 days before the first soak-and-drain watering."),
            ],
            product_url="https://www.sushilaagrofert.com/product/0041f05e-8600-42e5-a99d-154a8186d649",
        ),
        guide(
            slug="coco-chips-vs-orchid-bark-orchids-india",
            title="Coco Chips vs Orchid Bark for Orchids in India: Which Is Better?",
            seo_title="Coco Chips vs Orchid Bark for Orchids | Sushila Agrofert",
            meta_description="Coco chips vs orchid bark for Indian orchids: compare moisture, aeration, longevity and cost. Learn the best chunky mix for Phalaenopsis and Dendrobium roots.",
            primary_keyword="coco chips for orchids",
            trending_keywords=["coco chips for orchids", "coco chips vs orchid bark", "orchid bark substitute", "orchid potting mix ingredients", "coco husk chips for orchids"],
            lsi_keywords=["chunky orchid mix", "root aeration", "epiphytic orchids", "moisture retention", "Indian humidity"],
            featured_product="Sushila Agrofert Chunky Coco Chips & Orchid Mix",
            intro="Coco chips and orchid bark both create the air pockets orchid roots crave, but they behave differently in Indian humidity. Coco chips hold moisture evenly and resist rot; bark gives sturdy structure and a familiar look for traditional orchid growers.",
            table_rows=[
                ("Moisture Balance", "Coco chips release water slowly; bark dries faster on the surface"),
                ("Aeration", "Both create air pockets when used in chunky grades"),
                ("Longevity", "Coco chips resist rot longer in warm, humid climates"),
                ("Best Approach", "Use a ready chunky blend of coco chips, bark, and charcoal"),
            ],
            steps=[
                "Inspect the ingredient list: look for bark, charcoal, and coco chips rather than fine compost or soil.",
                "Use coco chips as the main structure in humid cities such as Mumbai, Chennai, and Kolkata.",
                "Add bark and charcoal for extra airflow and fungal resistance in monsoon-prone balconies.",
                "Repot every 18–24 months before chunks break down into water-holding fines.",
            ],
            faqs=[
                ("Can I use only coco chips for orchids?", "Yes, in a pinch, but a blend with bark and charcoal drains faster and lasts longer. Mix in a little perlite or LECA if your balcony stays humid."),
                ("Are coco chips better than orchid bark?", "For Indian humidity, coco chips often last longer and resist rot. Bark is easier to find and works well in a blended chunky mix."),
            ],
        ),
        guide(
            slug="best-potting-mix-for-monstera-india",
            title="Best Potting Mix for Monstera in India: Chunky Aroid Recipe",
            seo_title="Best Potting Mix for Monstera in India | Sushila Agrofert",
            meta_description="Build the best potting mix for Monstera deliciosa in India with cocopeat, coco chips, perlite and vermicompost. Prevent root rot and get bigger fenestrated leaves.",
            primary_keyword="best potting mix for monstera india",
            trending_keywords=["best potting mix for monstera india", "monstera care in Indian homes", "aroid potting mix recipe", "coco chips for monstera", "why monstera leaves not splitting"],
            lsi_keywords=["aroid mix", "chunky soil", "root rot prevention", "indoor foliage", "fenestration"],
            featured_product="Sushila Agrofert Chunky Aroid Potting Mix & Coco Chips",
            intro="Monstera roots need both moisture and oxygen. In Indian apartments, heavy soil quickly turns compacted and suffocates roots; a chunky aroid mix with cocopeat, coco chips, perlite, and vermicompost keeps roots airy and supports bigger split leaves.",
            table_rows=[
                ("Aroid Formula", "40% Cocopeat + 25% Coco Chips + 20% Vermicompost + 15% Perlite"),
                ("Moisture Test", "Water when the top 2 inches feel dry"),
                ("Pot Choice", "10–14 inch pot with side and base drainage holes"),
                ("Feeding", "Top-dress with vermicompost every 30–45 days"),
            ],
            steps=[
                "Choose a pot only 1–2 inches wider than the current root ball so excess soil does not stay wet.",
                "Mix washed cocopeat, chunky coco chips, expanded perlite, and pure vermicompost evenly.",
                "Plant the node at the same depth and add a coco chip top mulch to keep humidity steady.",
                "Wipe leaves monthly and give bright indirect light for strong fenestration.",
            ],
            faqs=[
                ("Why do Monstera leaves stay small and unsplit?", "Mostly because of low light or dense soil. Move the plant to bright indirect light and repot into a chunky aroid mix with coco chips and perlite."),
                ("Can I use normal garden soil for Monstera?", "Avoid it indoors; garden soil compacts in pots and suffocates aroid roots. Use a light, chunky mix that drains within seconds."),
            ],
        ),
        guide(
            slug="vermicompost-for-indoor-plants-india",
            title="How to Use Vermicompost for Indoor Plants in India: Dosage & Schedule",
            seo_title="Vermicompost for Indoor Plants in India | Sushila Agrofert",
            meta_description="Use pure vermicompost for indoor plants in India safely. Exact dosage, monthly feeding schedule, and how to avoid pests, odor and fertilizer burn in pots.",
            primary_keyword="vermicompost for indoor plants india",
            trending_keywords=["vermicompost for indoor plants india", "how much vermicompost per pot", "organic fertilizer for indoor plants", "vermicompost dosage", "best organic plant food"],
            lsi_keywords=["earthworm compost", "soil microbes", "organic feeding", "potting mix", "slow release nutrition"],
            featured_product="Sushila Agrofert Pure Earthworm Vermicompost",
            intro="Vermicompost is the safest everyday fertilizer for indoor plants because it feeds soil microbes instead of dumping harsh salts on roots. The key is using a measured dose and keeping it buried under a thin layer of potting mix so balconies stay clean and odor-free.",
            table_rows=[
                ("Typical Dose", "1 handful (about 50–75 g) per 8–10 inch pot"),
                ("Frequency", "Every 30–45 days during active growth"),
                ("How to Apply", "Mix into the top 1–2 inches or top-dress and cover with cocopeat"),
                ("Best Paired With", "Washed cocopeat and perlite for airy, microbe-friendly soil"),
            ],
            steps=[
                "Loosen the topsoil gently with a fork without disturbing surface roots.",
                "Mix 1 part vermicompost with 2 parts old potting mix and spread a 1-inch layer.",
                "Cover with a little cocopeat to keep moisture and prevent fungus gnats.",
                "Water lightly and skip chemical fertilizer for at least 10–14 days.",
            ],
            faqs=[
                ("Can I use vermicompost every month?", "Yes, a small handful every 30–45 days is plenty for most indoor plants. Overfeeding can attract gnats and leave excess moisture in the pot."),
                ("Does vermicompost smell bad indoors?", "Fresh, properly cured vermicompost smells earthy, not foul. Keep the surface covered with cocopeat and never leave it waterlogged."),
            ],
        ),
        guide(
            slug="perlite-vs-sand-for-potting-mix-india",
            title="Perlite vs Sand for Potting Mix in India: Which Drains Better?",
            seo_title="Perlite vs Sand for Potting Mix India | Sushila Agrofert",
            meta_description="Perlite vs river sand for Indian potting mixes. Compare weight, drainage, aeration and root health for terrace and balcony containers before you mix soil.",
            primary_keyword="perlite vs sand potting mix india",
            trending_keywords=["perlite vs sand potting mix india", "perlite for plants India", "expanded perlite uses", "river sand in potting soil", "terrace garden lightweight soil"],
            lsi_keywords=["drainage", "aeration", "roof load", "root rot", "potting mix ingredients"],
            featured_product="Sushila Agrofert Expanded Perlite",
            intro="Perlite and river sand both help water drain, but they do very different jobs in a pot. Perlite is lightweight, porous, and stays airy; sand is heavy and mostly fills space. For terrace gardens and indoor pots, perlite usually wins on root health and roof weight.",
            table_rows=[
                ("Weight", "Perlite is very light; river sand is heavy in large pots"),
                ("Aeration", "Perlite creates air pores; sand can settle and compact"),
                ("Drainage", "Both improve flow, but perlite resists waterlogging better"),
                ("Best Use", "10–20% perlite in most balcony and terrace mixes"),
            ],
            steps=[
                "Measure perlite as 10–20% of your total potting mix volume.",
                "Use coarse river sand only if your mix already contains plenty of organic fiber and chunky material.",
                "For roof terraces, replace heavy sand with perlite to reduce container weight.",
                "Moisten the mix before potting so perlite does not float or blow away.",
            ],
            faqs=[
                ("Can I replace perlite with sand?", "For succulents and cacti, coarse sand can work partly, but perlite is lighter and keeps more air in the root zone. Do not use fine construction sand."),
                ("How much perlite should I add to potting soil?", "About 10–20% by volume for general plants and up to 30–40% for succulents and orchids."),
            ],
        ),
        guide(
            slug="leca-clay-balls-money-plant-india",
            title="LECA Clay Balls for Money Plant: Semi-Hydroponics Guide for India",
            seo_title="LECA Clay Balls for Money Plant | Semi-Hydro India Guide",
            meta_description="Grow money plant in LECA clay balls with this simple semi-hydroponics guide for Indian homes. Learn water levels, nutrients, root care and transition tips.",
            primary_keyword="leca clay balls for money plant",
            trending_keywords=["leca clay balls for money plant", "semi hydroponics india", "money plant in water", "leca for plants", "hydroponic money plant care"],
            lsi_keywords=["expanded clay pebbles", "hydroponics", "root rot", "indoor vine", "balcony gardening"],
            featured_product="Sushila Agrofert LECA Clay Balls",
            intro="LECA clay balls make semi-hydroponics simple for money plant: the pebbles hold moisture and air while excess water drains to a shallow reservoir. It is a clean, low-mess way to grow pothos indoors, as long as you keep the water level below the root crown.",
            table_rows=[
                ("Container", "Glass jar or pot with no drainage hole and an inner cup"),
                ("Water Level", "Keep only the bottom 1–2 cm touching the LECA"),
                ("Transition", "Move from soil after roots are 2–3 inches long, or take healthy cuttings"),
                ("Feeding", "Diluted organic or seaweed feed once every 3–4 weeks"),
            ],
            steps=[
                "Rinse LECA clay balls well and soak them for 2–4 hours before planting.",
                "Remove soil from roots gently, or root a money plant cutting directly in LECA and water.",
                "Fill the jar so roots sit among the pebbles and only the lower pebbles touch the reservoir.",
                "Top up water weekly, empty and rinse the jar monthly, and keep the plant in bright indirect light.",
            ],
            faqs=[
                ("Can money plant grow in LECA permanently?", "Yes. With occasional diluted nutrients and monthly rinsing, money plant grows well in LECA for years."),
                ("Why are roots turning brown in LECA?", "Usually because water touches the root crown or the jar is not rinsed. Lower the water level and flush the pebbles monthly."),
            ],
        ),
        guide(
            slug="succulent-cactus-potting-mix-ratio-india",
            title="Succulent & Cactus Potting Mix Ratio for Indian Balconies",
            seo_title="Succulent & Cactus Potting Mix India | Sushila Agrofert",
            meta_description="Get the right succulent and cactus potting mix ratio for Indian balconies. Learn drainage, grit, and watering rules to stop stem rot and yellow leaves.",
            primary_keyword="succulent cactus potting mix india",
            trending_keywords=["succulent cactus potting mix india", "best soil for succulents", "succulent root rot", "cactus potting mix ratio", "perlite for succulents"],
            lsi_keywords=["gritty mix", "fast drainage", "terracotta pot", "terrace garden", "low water plants"],
            featured_product="Sushila Agrofert Succulent & Cactus Quick-Drain Mix",
            intro="Succulents rarely die from thirst; they die from soil that stays wet. In humid Indian cities, a gritty mix with coarse sand or perlite, a little cocopeat, and clean garden coal keeps roots dry and oxygenated between waterings.",
            table_rows=[
                ("Gritty Formula", "45% Perlite/Coarse Sand + 25% Red Soil + 20% Vermicompost + 10% Cocopeat"),
                ("Pot Type", "Terracotta or unglazed ceramic with a drainage hole"),
                ("Watering", "Every 10–14 days only after the soil is fully dry"),
                ("Light", "3–4 hrs direct morning sun for most succulents"),
            ],
            steps=[
                "Mix the gritty ingredients until the blend runs freely through your fingers.",
                "Use a shallow pot that fits the root ball with a 1-inch rim of space.",
                "Water thoroughly, then let the pot dry completely before watering again.",
                "Keep pots under a balcony roof during monsoon to prevent continuous rain soaking.",
            ],
            faqs=[
                ("Why are my succulent leaves yellow and mushy?", "That is almost always overwatering or dense soil. Repot in a gritty succulent mix, trim mushy roots, and wait before watering again."),
                ("Can I use garden soil for succulents?", "Only a small part. Succulents need at least 45–50% grit such as perlite or coarse sand for fast drainage."),
            ],
        ),
        guide(
            slug="best-soil-for-rose-in-pot-india",
            title="Best Soil for Rose Plant in Pot India: Mix Ratio & Feeding Plan",
            seo_title="Best Soil for Rose in Pot India | Sushila Agrofert",
            meta_description="Make the best soil mix for rose plants in pots in India using red soil, vermicompost, cocopeat, perlite and bone meal. Get more blooms and healthy roots.",
            primary_keyword="best soil for rose plant in pot india",
            trending_keywords=["best soil for rose plant in pot india", "desi gulab care", "rose fertilizer schedule", "rose potting mix", "winter rose flowering"],
            lsi_keywords=["bone meal", "vermicompost", "sunlight", "pruning", "flowering shrub"],
            featured_product="Sushila Agrofert Organic Potting Mix, Vermicompost & Bone Meal",
            intro="Roses are heavy feeders, but they still need air around their roots. A balanced pot mix of red soil, vermicompost, cocopeat, perlite, and bone meal gives strong anchorage, steady nutrition, and the drainage that Indian monsoon pots demand.",
            table_rows=[
                ("Rose Pot Mix", "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Bone Meal & Perlite"),
                ("Sunlight", "5–6 hrs direct morning sun"),
                ("Feeding", "Vermicompost monthly; bone meal at repotting and before bud flush"),
                ("Pruning", "Cut dead blooms and weak stems to trigger new flowering shoots"),
            ],
            steps=[
                "Choose a 12–14 inch pot or grow bag with wide drainage holes.",
                "Mix screened red soil, pure vermicompost, washed cocopeat, perlite, and a handful of bone meal.",
                "Plant the rose at the same depth as before and water gently to settle the soil.",
                "Feed monthly with vermicompost and water deeply when the top 2 inches feel dry.",
            ],
            faqs=[
                ("How often should I fertilize rose plants in pots?", "Use vermicompost every 30 days and bone meal every 45–60 days. Avoid overfeeding with chemical fertilizer during winter dormancy."),
                ("Why is my rose plant not flowering?", "Usually lack of direct sun, old wood, or exhausted soil. Prune dead stems, move to 5–6 hours of morning sun, and refresh the topsoil with vermicompost."),
            ],
        ),
        guide(
            slug="winter-flowering-plants-india-potting-mix",
            title="Winter Flowering Plants in India: Best Potting Mix & Care for Pots",
            seo_title="Winter Flowering Plants in India: Soil & Care Guide",
            meta_description="Grow winter flowering plants in India with the right potting mix for pots. Care for petunia, dahlia, chrysanthemum, gerbera, marigold and kalanchoe in winter.",
            primary_keyword="winter flowering plants in india for pots",
            trending_keywords=["winter flowering plants in india for pots", "winter flowers in india", "winter gardening tips", "best flowers to grow in winter", "dahlia care in pots"],
            lsi_keywords=["winter sun", "flowering pot plants", "vermicompost", "bone meal", "balcony garden"],
            featured_product="Sushila Agrofert Organic Potting Mix & Bloom Booster",
            intro="North and central Indian winters trigger lush blooms in annuals and cool-season flowers, while southern balconies enjoy mild, sunny days. The right potting mix and gentle feeding plan can keep petunia, dahlia, chrysanthemum, gerbera, marigold, and kalanchoe flowering for weeks.",
            table_rows=[
                ("Winter Pot Mix", "40% Cocopeat + 30% Vermicompost + 20% Red Soil + 10% Perlite"),
                ("Sunlight", "4–6 hrs of mild morning sun"),
                ("Watering", "Morning watering when the top 1–2 inches feel dry"),
                ("Feeding", "Vermicompost every 30 days plus bone meal before bud flush"),
            ],
            steps=[
                "Choose a pot that suits the plant: shallow pots for petunia and kalanchoe, 12–14 inch pots for dahlia.",
                "Plant in a light mix that holds moisture without staying soggy through foggy mornings.",
                "Feed with vermicompost after three weeks and add bone meal when buds start forming.",
                "Deadhead spent flowers every few days to keep new blooms coming.",
            ],
            faqs=[
                ("Which flowers bloom best in Indian winter pots?", "Petunia, dahlia, chrysanthemum, gerbera, marigold, kalanchoe, and calendula all grow well with 4–6 hours of winter sun."),
                ("How do I protect winter flowers from cold nights?", "Water in the morning, avoid wet leaves after sunset, and move pots close to a wall or under a balcony roof during cold waves."),
            ],
        ),
        guide(
            slug="garden-coal-for-plants-benefits-dosage",
            title="Garden Coal for Plants: Benefits, Dosage & Mistakes to Avoid",
            seo_title="Garden Coal for Plants: Benefits & Dosage | Sushila Agrofert",
            meta_description="What does garden coal do for plants? Learn benefits, safe dosage, and how to add activated charcoal or coal chips to potting mix for orchids, succulents and houseplants.",
            primary_keyword="garden coal for plants",
            trending_keywords=["garden coal for plants", "activated charcoal for plants", "charcoal in potting mix", "garden coal chips", "benefits of charcoal for plants"],
            lsi_keywords=["soil amendment", "fungal prevention", "drainage", "aeration", "potting mix ingredient"],
            featured_product="Sushila Agrofert Multipurpose Garden Coal",
            intro="A small amount of clean garden coal can make a big difference in pots: it adds air pockets, helps bind odors, and reduces fungal pressure in damp soil. The key is using a modest, measured amount and never mixing in fine soot or ash.",
            table_rows=[
                ("Typical Dose", "5–10% of total potting mix volume"),
                ("Best Plants", "Orchids, succulents, aroids, seedlings and indoor foliage"),
                ("Key Benefits", "Aeration, moisture control, odor reduction, antifungal support"),
                ("Avoid", "Fine coal ash, barbecue ash, and unwashed industrial coal"),
            ],
            steps=[
                "Rinse clean garden coal chunks to remove loose dust before use.",
                "Mix 5–10% charcoal chunks into a chunky orchid or aroid potting mix.",
                "Use a thin charcoal layer at the base of decorative pots with poor airflow.",
                "Do not exceed 10–15% of total mix volume, as charcoal is not a fertilizer.",
            ],
            faqs=[
                ("Is garden coal good for all plants?", "In small amounts, clean charcoal suits most plants. Avoid adding it to heavy clay or alkaline-loving plants in large quantities."),
                ("Does charcoal prevent root rot?", "It improves aeration and reduces fungal pressure, but root rot still requires fast-draining mix and proper watering."),
            ],
        ),
        guide(
            slug="bone-meal-for-flowering-plants-india",
            title="Bone Meal for Flowering Plants: How Much & How Often in India",
            seo_title="Bone Meal for Flowering Plants India | Sushila Agrofert",
            meta_description="Use bone meal for flowering plants in India with the right dosage and schedule. Boost rose, hibiscus, lemon, tomato and mogra blooms organically with slow-release phosphorus.",
            primary_keyword="bone meal for flowering plants india",
            trending_keywords=["bone meal for flowering plants india", "how much bone meal per pot", "bone meal dosage", "organic phosphorus fertilizer", "bone meal for roses"],
            lsi_keywords=["slow release", "phosphorus", "calcium", "bloom booster", "flowering shrubs"],
            featured_product="Sushila Agrofert Organic Bone Meal",
            intro="Bone meal is a slow-release organic source of phosphorus and calcium that supports strong root growth and heavier blooms. It works best mixed into the soil at repotting or applied as a light top-dressing before the flowering season begins.",
            table_rows=[
                ("Typical Dose", "1–2 tablespoons per 10-inch pot; 2–3 tablespoons for large pots"),
                ("Frequency", "At repotting and again every 45–60 days before bloom season"),
                ("Best For", "Roses, hibiscus, mogra, lemon, tomato, chilli and bulbs"),
                ("Release Speed", "Slow: microbes must break it down over 4–8 weeks"),
            ],
            steps=[
                "Measure 1–2 tablespoons of bone meal for a 10-inch pot.",
                "Mix it evenly into the potting mix at the root zone, not directly against the main stem.",
                "For established plants, loosen the topsoil, apply, and cover with vermicompost or cocopeat.",
                "Water lightly after application and follow with vermicompost every 30 days.",
            ],
            faqs=[
                ("How long does bone meal take to work?", "It is slow-release and depends on soil microbes. Apply 4–8 weeks before you expect heavy flowering for best results."),
                ("Can I use bone meal for indoor plants?", "Yes, in small amounts for flowering indoor plants such as anthurium and peace lily, but avoid using it on pure indoor foliage if gnats are a problem."),
            ],
        ),
        guide(
            slug="cocopeat-for-terrace-gardening-india",
            title="Cocopeat for Terrace Gardening in India: Wash, Buffer & Mix Guide",
            seo_title="Cocopeat for Terrace Gardening India | Sushila Agrofert",
            meta_description="Use cocopeat for terrace gardening in India safely. Learn how to wash and buffer cocopeat, exact mix ratios for grow bags, and how it cuts roof weight and watering.",
            primary_keyword="cocopeat for terrace gardening india",
            trending_keywords=["cocopeat for terrace gardening india", "washed cocopeat", "cocopeat for plants", "cocopeat potting mix ratio", "terrace garden soil mix"],
            lsi_keywords=["coco pith", "water retention", "lightweight soil", "grow bags", "roof garden"],
            featured_product="Sushila Agrofert Washed Cocopeat",
            intro="Cocopeat is the backbone of a lightweight terrace garden: it holds water for hours, keeps grow bags cool, and saves roof weight compared with heavy clay soil. Wash and buffer it properly, then blend with vermicompost and perlite for a balanced growing medium.",
            table_rows=[
                ("Terrace Mix", "40% Washed Cocopeat + 35% Vermicompost + 15% Red Soil + 10% Perlite"),
                ("Why Use It", "Lightweight, moisture-retentive, and easy to rehydrate"),
                ("Washing", "Rinse 2–3 times and soak in dilute calcium-magnesium water if possible"),
                ("Weight Saving", "Replacing half your clay soil with cocopeat cuts pot weight sharply"),
            ],
            steps=[
                "Break the compressed cocopeat block and soak it in clean water until it fully expands.",
                "Rinse 2–3 times to remove excess salts, then squeeze out excess water.",
                "Mix with pure vermicompost, red soil, and perlite for terrace vegetables and flowers.",
                "Top-mulch with coco chips to reduce evaporation on hot afternoons.",
            ],
            faqs=[
                ("Can I use only cocopeat for terrace plants?", "No. Cocopeat holds water but lacks enough nutrients and structure. Blend it with vermicompost and a little red soil or compost for healthy growth."),
                ("How much does cocopeat reduce pot weight?", "It is far lighter than wet clay or sand, so replacing half the soil volume can noticeably reduce grow bag and roof load."),
            ],
        ),
        guide(
            slug="grow-bags-vs-plastic-pots-india",
            title="Grow Bags vs Plastic Pots for Terrace Gardening in India",
            seo_title="Grow Bags vs Plastic Pots India | Sushila Agrofert",
            meta_description="Grow bags vs plastic pots for Indian terrace gardens: compare root aeration, heat, durability, cost and watering. Find the right container for vegetables and flowers.",
            primary_keyword="grow bags vs plastic pots",
            trending_keywords=["grow bags vs plastic pots", "best grow bags for terrace garden", "fabric grow bags India", "terrace vegetable gardening", "plastic pots for balcony"],
            lsi_keywords=["root pruning", "aeration", "terrace garden", "container gardening", "heat"],
            featured_product="Sushila Agrofert Fabric Grow Bags & Lightweight Terrace Mix",
            intro="Fabric grow bags win on root air-pruning and heat control, while plastic pots hold water longer and last many seasons. The right choice depends on whether you grow fruiting vegetables on a sunny terrace or low-water ornamentals on a shady balcony.",
            table_rows=[
                ("Root Health", "Grow bags air-prune roots; plastic pots can circle roots"),
                ("Watering", "Grow bags dry faster; plastic pots hold moisture longer"),
                ("Heat", "Breathable fabric stays cooler in Indian summer"),
                ("Durability", "UV-stabilised plastic pots usually last longer than fabric bags"),
            ],
            steps=[
                "Use fabric grow bags for tomatoes, chillies, brinjal, and other terrace vegetables.",
                "Choose plastic or terracotta pots for ferns, succulents, and low-water indoor plants.",
                "Use a light, well-draining mix in grow bags because they dry faster.",
                "Place all containers on pot feet or bricks so drainage holes never sit in standing water.",
            ],
            faqs=[
                ("Do grow bags dry out too fast in summer?", "They can dry faster than plastic. Use a cocopeat-rich mix and a coco chip top mulch, and water early morning or evening."),
                ("How long do fabric grow bags last?", "A good UV-treated grow bag lasts 3–5 years on a covered terrace; direct sun shortens its life."),
            ],
        ),
        guide(
            slug="best-potting-mix-for-money-plant-india",
            title="Best Potting Mix for Money Plant in India (Golden Pothos Soil Guide)",
            seo_title="Best Potting Mix for Money Plant in India | Sushila Agrofert",
            meta_description="Make the best potting mix for money plant (golden pothos) in India with cocopeat, vermicompost, perlite and coco chips. Stop yellow leaves and root rot.",
            primary_keyword="best potting mix for money plant",
            trending_keywords=["best potting mix for money plant", "money plant care in India", "golden pothos soil", "money plant yellow leaves", "money plant root rot"],
            lsi_keywords=["epipremnum aureum", "trailing vine", "indoor plant", "air-purifying", "cocopeat mix"],
            featured_product="Sushila Agrofert Indoor Airy Potting Mix & Coco Chips",
            intro="Money plant is forgiving, but it still hates sitting in compacted, waterlogged soil. A light mix of cocopeat, vermicompost, perlite, and coco chips keeps roots oxygenated and prevents the yellowing leaves that plague overwatered indoor pothos.",
            table_rows=[
                ("Money Plant Mix", "50% Cocopeat + 25% Vermicompost + 15% Perlite + 10% Coco Chips"),
                ("Light", "Low to bright indirect light; avoid harsh afternoon sun"),
                ("Watering", "When the top 1–2 inches feel dry"),
                ("Pot Size", "8–10 inch pot or hanging basket with drainage"),
            ],
            steps=[
                "Mix cocopeat, vermicompost, perlite, and coco chips until the blend feels airy.",
                "Take healthy stem cuttings with 2–3 nodes or repot an existing root-bound plant.",
                "Water thoroughly, then let the top inch dry before watering again.",
                "Trim long vines regularly and feed with vermicompost every 30–45 days.",
            ],
            faqs=[
                ("Why are money plant leaves turning yellow?", "Usually overwatering, poor drainage, or cold draft. Check moisture 2 inches deep and repot into an airy mix if the soil stays soggy."),
                ("Can money plant grow in water and soil?", "Yes, it grows in both. Soil-grown plants should be moved to a light, airy potting mix rather than heavy clay."),
            ],
        ),
        guide(
            slug="peat-moss-vs-cocopeat-seed-starting-india",
            title="Peat Moss vs Cocopeat for Seed Starting in India",
            seo_title="Peat Moss vs Cocopeat for Seed Starting | Sushila Agrofert",
            meta_description="Peat moss vs cocopeat for seed starting in India: compare water retention, aeration, sustainability and cost for winter seedlings and kitchen garden seeds.",
            primary_keyword="peat moss vs cocopeat",
            trending_keywords=["peat moss vs cocopeat", "seed starting mix India", "cocopeat for seedlings", "best soil for seed germination", "winter seed sowing"],
            lsi_keywords=["seedling tray", "germination", "fine cocopeat", "peat moss", "organic gardening"],
            featured_product="Sushila Agrofert Washed Cocopeat & Peat Moss",
            intro="Peat moss is acidic and holds water well, while cocopeat is renewable, locally abundant in India, and easier on the wallet. For most home gardeners, washed fine cocopeat blended with vermicompost and perlite gives excellent seed germination without importing a bog-harvested input.",
            table_rows=[
                ("Seedling Mix", "70% Fine Washed Cocopeat + 20% Vermicompost + 10% Perlite"),
                ("pH", "Cocopeat is near neutral; peat moss is naturally acidic"),
                ("Sustainability", "Cocopeat is a renewable coconut by-product made in India"),
                ("Best For", "Coriander, tomato, chilli, marigold, petunia and most kitchen seeds"),
            ],
            steps=[
                "Soak fine washed cocopeat, squeeze out excess water, and mix with sieved vermicompost and perlite.",
                "Fill seedling trays or small cups and sow seeds at the depth recommended on the packet.",
                "Mist gently to keep the surface moist without flooding the tray.",
                "Transplant seedlings when they have 3–4 true leaves into a light potting mix.",
            ],
            faqs=[
                ("Is cocopeat better than peat moss for seeds?", "For most Indian home gardens, yes: cocopeat is renewable, affordable, and works well when blended with vermicompost and perlite."),
                ("Should I wash cocopeat before starting seeds?", "Washed cocopeat is safer because it removes excess salts that can inhibit germination. Rinse twice and squeeze before mixing."),
            ],
        ),
        guide(
            slug="best-soil-for-hibiscus-in-pot-india",
            title="Best Soil for Hibiscus in Pot India: Mix, Fertilizer & Bloom Tips",
            seo_title="Best Soil for Hibiscus in Pot India | Sushila Agrofert",
            meta_description="Make the best soil mix for hibiscus (gudhal) in pots in India. Learn the right ratio, watering, organic fertilizer and sunlight for heavy blooms.",
            primary_keyword="best soil for hibiscus in pot india",
            trending_keywords=["best soil for hibiscus in pot india", "hibiscus care in India", "gudhal plant fertilizer", "hibiscus not flowering", "hibiscus potting mix"],
            lsi_keywords=["gudhal", "flowering shrub", "vermicompost", "bone meal", "sunlight"],
            featured_product="Sushila Agrofert Vermicompost & Organic Bloom Booster",
            intro="Hibiscus blooms best when roots stay evenly moist but never waterlogged, and when it gets at least five hours of direct sun. A pot mix with screened red soil, vermicompost, cocopeat, and perlite gives gudhal the drainage and nutrition it needs for repeat flowering.",
            table_rows=[
                ("Hibiscus Pot Mix", "40% Red Soil + 30% Vermicompost + 20% Cocopeat + 10% Perlite"),
                ("Sunlight", "5+ hrs direct sunlight"),
                ("Watering", "Keep soil evenly moist; reduce watering in winter"),
                ("Feeding", "Vermicompost every 30 days; bone meal before bud formation"),
            ],
            steps=[
                "Use a 12–15 inch grow bag or pot with good drainage holes.",
                "Mix screened red soil, vermicompost, cocopeat, and perlite, then plant at the same depth.",
                "Water deeply when the top inch dries and never let the pot sit in a saucer of water.",
                "Prune leggy stems after flowering and feed monthly with vermicompost.",
            ],
            faqs=[
                ("Why is my hibiscus not blooming?", "Most often too little sun, low phosphorus, or old woody growth. Move it to 5+ hours of sun, prune lightly, and feed with vermicompost and bone meal."),
                ("Can I grow hibiscus in a grow bag?", "Yes, a 12–15 inch fabric grow bag works well as long as the mix drains freely and the bag receives full sun."),
            ],
        ),
    ]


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
    groups = [
        "Indoor Houseplants", "Terrace Vegetable Grow Bags", "Balcony Flowering Pots",
        "Orchids & Anthuriums", "Succulents & Cacti", "Kitchen Garden Herbs & Greens",
        "Fruit Trees & Citrus Pots", "Roses & Winter Flowering Plants",
    ]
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

    # 6. High-intent product spotlights (16 unique posts)
    product_guides = build_product_spotlights()

    # Interleave across all 6 categories so each 2-hourly post stream has rich variety
    buckets = [plant_guides, comparison_guides, troubleshooting_guides, product_guides, regional_guides, playbook_guides]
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
    cover = item.get("cover_image", "")
    cover_url = f"{BLOG_BASE_URL}/{cover.lstrip('/')}" if cover else ""
    product_url = item.get("product_url") or STORE_URL
    article_schema = {
        "@type": "Article",
        "headline": item["title"],
        "description": item["meta_description"],
        "datePublished": date_str,
        "dateModified": date_str,
        "mainEntityOfPage": canonical,
        "author": {"@type": "Organization", "name": "Sushila Agrofert", "url": STORE_URL},
        "publisher": {"@type": "Organization", "name": "Sushila Agrofert", "url": STORE_URL},
        "keywords": ", ".join(all_kws),
    }
    if cover_url:
        article_schema["image"] = [cover_url]
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            article_schema,
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in item["faqs"]
                ],
            },
        ],
    }
    cover_meta = ""
    cover_html = ""
    if cover_url:
        cover_alt = html.escape(item.get("cover_alt") or item["title"])
        cover_meta = (
            f'\n  <meta property="og:image" content="{html.escape(cover_url)}" />'
            f'\n  <meta property="og:image:width" content="1200" />'
            f'\n  <meta property="og:image:height" content="630" />'
            f'\n  <meta property="og:image:alt" content="{cover_alt}" />'
            f'\n  <meta name="twitter:card" content="summary_large_image" />'
            f'\n  <meta name="twitter:image" content="{html.escape(cover_url)}" />'
        )
        cover_html = (
            f'\n    <img class="cover" src="../{html.escape(cover)}" '
            f'alt="{cover_alt}" width="1200" height="630" loading="eager" />'
        )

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
  <meta property="og:url" content="{html.escape(canonical)}" />{cover_meta}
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
    .cover {{ width: 100%; height: auto; border-radius: 12px; display: block; margin: 0 0 22px; }}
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
  <main>{cover_html}
    <p>{html.escape(item['intro'])}</p>
    <h2>Quick Reference &amp; Specifications</h2>
    <table>{rows_html}</table>
    <h2>Step-by-Step Best Practices</h2>
    <ol>{steps_html}</ol>
    <div class="cta">
      <h3>Shop {html.escape(item['featured_product'])}</h3>
      <p>100% natural, chemical-free potting mixes, washed cocopeat, pure vermicompost, perlite, and plant nutrition shipped pan-India from Kolhapur.</p>
      <a href="{html.escape(product_url)}" target="_blank" rel="noopener">Order Online at www.sushilaagrofert.com &rarr;</a>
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
                f'  <description>Fresh organic gardening, potting soil, cocopeat &amp; vermicompost guides published every 2 hours by Sushila Agrofert.</description>\n')
        f.write("\n".join(rss_items))
        f.write("\n</channel></rss>\n")

    # 5. index.html
    cards = []
    for p in reversed(posts):
        card_cover = ""
        if p.get("cover_image"):
            card_cover = (
                f"<a href='posts/{html.escape(p['filename'])}'>"
                f"<img class='cover' src='{html.escape(p['cover_image'])}' "
                f"alt='{html.escape(p.get('cover_alt') or p['title'])}' loading='lazy' width='1200' height='630'></a>"
            )
        cards.append(
            f"<article class='card'>{card_cover}"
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
  <meta name="description" content="Fresh guides every 2 hours on organic potting mix, cocopeat, vermicompost, perlite, and Indian terrace &amp; indoor gardening from Sushila Agrofert." />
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
    .card .cover {{ width: 100%; height: auto; border-radius: 10px; margin-bottom: 12px; display: block; }}
    .kw {{ font-size: 13px; color: #4f6456; }}
  </style>
</head>
<body>
  <header>
    <h1>Sushila Agrofert — Botanical &amp; Soil SEO Journal</h1>
    <p>Fresh gardening guides published every 2 hours, plus potting mix recipes and plant care solutions crafted for Indian home gardens. Shop at <a href="{STORE_URL}" target="_blank" rel="noopener">www.sushilaagrofert.com</a></p>
    <div class="stats">Total Published Guides: {len(posts)} &bull; <a href="sitemap.xml">Sitemap</a> &bull; <a href="rss.xml">RSS Feed</a></div>
  </header>
  {''.join(cards)}
</body>
</html>
"""
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(index_html)


def generate_batch(count: int = POSTS_PER_RUN) -> None:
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

    if not batch:
        print("No new unique topics left in the pool; nothing to publish.")
        return

    history = state.get("posts", [])
    new_entries = []
    for b in batch:
        entry = {
            "date": b["date"],
            "category": b["category"],
            "slug": b["slug"],
            "title": b["title"],
            "meta_description": b["meta_description"],
            "primary_keyword": b["primary_keyword"],
            "trending_keywords": b["trending_keywords"],
            "filename": b["filename"],
        }
        for extra in ("product_url", "cover_image", "cover_alt"):
            if b.get(extra):
                entry[extra] = b[extra]
        new_entries.append(entry)
    all_posts = history + new_entries

    for i, item in enumerate(batch):
        candidates = [r for r in reversed(history + batch) if r["slug"] != item["slug"]]
        same_category = [r for r in candidates if r.get("category") == item["category"]]
        other_category = [r for r in candidates if r.get("category") != item["category"]]
        related = (same_category + other_category)[:4]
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
    parser = argparse.ArgumentParser(description="Generate 2-hourly SEO blog posts for Sushila Agrofert.")
    parser.add_argument("--count", type=int, default=POSTS_PER_RUN, help="Number of posts to generate per run")
    args = parser.parse_args()
    generate_batch(count=args.count)

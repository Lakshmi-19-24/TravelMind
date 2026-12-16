"""Curated destination data (INR). name, tags, cost/person, hours, indoor?, blurb"""
CITIES = {
 "goa": {"name": "Goa", "lat": 15.50, "lon": 73.83, "attr": [
  ("Baga & Calangute Beach", "beach,nightlife", 0, 3, False, "Water sports, shacks and the classic Goa beach strip"),
  ("Fort Aguada", "heritage", 0, 2, False, "17th-century Portuguese fort with sunset sea views"),
  ("Basilica of Bom Jesus", "heritage,culture", 0, 2, True, "UNESCO church in Old Goa"),
  ("Dudhsagar Falls Trip", "nature,adventure", 1200, 5, False, "Jeep safari to a four-tier waterfall"),
  ("Fontainhas Latin Quarter Walk", "culture,food", 300, 2, False, "Colourful Portuguese-era lanes and cafes"),
  ("Anjuna Flea Market", "shopping,culture", 0, 3, False, "Weekly market for crafts and street food"),
  ("Sunset Mandovi River Cruise", "relax,nightlife", 500, 2, False, "Evening cruise with live music"),
  ("Palolem Beach", "beach,relax", 0, 3, False, "Calm crescent beach in South Goa")]},
 "jaipur": {"name": "Jaipur", "lat": 26.91, "lon": 75.79, "attr": [
  ("Amber Fort", "heritage,culture", 500, 3, False, "Hilltop palace-fort with mirror work"),
  ("City Palace", "heritage,culture", 700, 2, True, "Royal residence and museum"),
  ("Hawa Mahal", "heritage", 200, 1, False, "The iconic Palace of Winds facade"),
  ("Jantar Mantar", "heritage,culture", 200, 1, False, "UNESCO astronomical observatory"),
  ("Johari Bazaar Shopping", "shopping,food", 0, 3, False, "Jewellery, textiles and street snacks"),
  ("Chokhi Dhani Dinner", "food,culture", 1100, 3, False, "Rajasthani village-style dinner and folk shows"),
  ("Nahargarh Fort Sunset", "nature,relax", 200, 2, False, "City skyline view at dusk"),
  ("Albert Hall Museum", "culture", 150, 2, True, "Indo-Saracenic museum")]},
 "manali": {"name": "Manali", "lat": 32.24, "lon": 77.19, "attr": [
  ("Solang Valley Adventure", "adventure,nature", 1500, 4, False, "Paragliding, zorbing and snow activities"),
  ("Hadimba Temple", "culture,heritage", 0, 1, False, "Cedar-forest wooden temple"),
  ("Old Manali Cafe Walk", "food,relax", 400, 3, False, "Riverside cafes and bakeries"),
  ("Rohtang Pass Excursion", "adventure,nature", 2500, 7, False, "High-altitude pass, permit required"),
  ("Jogini Waterfall Trek", "nature,adventure", 0, 3, False, "Easy forest trail to a waterfall"),
  ("Vashisht Hot Springs", "relax,culture", 50, 2, False, "Natural sulphur springs and temple"),
  ("Mall Road Shopping", "shopping,food", 0, 2, False, "Woollens, handicrafts and food stalls")]},
 "munnar": {"name": "Munnar", "lat": 10.09, "lon": 77.06, "attr": [
  ("Tea Gardens & Factory Visit", "nature,culture", 150, 2, True, "Walk the estates and see tea processing"),
  ("Eravikulam National Park", "nature,adventure", 400, 4, False, "Nilgiri tahr and rolling grasslands"),
  ("Mattupetty Dam Boating", "relax,nature", 350, 2, False, "Lake boating amid hills"),
  ("Top Station Viewpoint", "nature", 0, 2, False, "Sweeping Western Ghats views"),
  ("Kathakali & Kalaripayattu Show", "culture", 450, 2, True, "Evening Kerala arts performance"),
  ("Spice Plantation Tour", "food,nature", 300, 2, False, "Cardamom, pepper and cinnamon walk"),
  ("Attukad Waterfalls Trek", "adventure,nature", 0, 3, False, "Scenic cascade trail")]},
 "mysuru": {"name": "Mysuru", "lat": 12.30, "lon": 76.64, "attr": [
  ("Mysore Palace", "heritage,culture", 100, 3, True, "Indo-Saracenic royal palace"),
  ("Chamundi Hill", "culture,nature", 0, 2, False, "Hilltop temple with city views"),
  ("Brindavan Gardens Musical Fountain", "relax,nightlife", 100, 2, False, "Evening illuminated fountain show"),
  ("Devaraja Market", "shopping,food", 0, 2, False, "Flowers, spices and sandalwood"),
  ("St. Philomena's Church", "heritage", 0, 1, True, "Neo-Gothic cathedral"),
  ("Mysore Zoo", "nature", 100, 3, False, "One of India's oldest zoos"),
  ("Mylari Dosa & Local Food Trail", "food", 300, 2, True, "Classic Mysuru breakfast spots")]},
}
ORIGINS = {"bengaluru": (12.97, 77.59), "delhi": (28.61, 77.21), "mumbai": (19.08, 72.88),
           "chennai": (13.08, 80.27), "hyderabad": (17.39, 78.49), "kolkata": (22.57, 88.36), "pune": (18.52, 73.86)}
HOTEL = {"budget": 1400, "standard": 3200, "luxury": 7500}   # per room per night
FOOD = {"budget": 500, "standard": 900, "luxury": 1800}      # per person per day
TIERS = ["budget", "standard", "luxury"]

CITIES["goa"]["attr"] += [("Chapora Fort", "heritage,nature", 0, 1, False, "Hilltop fort with wide coastline views"), ("Cabo de Rama Fort", "heritage,nature", 0, 2, False, "Quiet cliffside fort in South Goa"),
 ("Se Cathedral", "heritage,culture", 0, 1, True, "One of Asia's largest churches"), ("Butterfly Beach Boat Trip", "beach,adventure", 800, 3, False, "Boat ride to a secluded cove, dolphin spotting"),
 ("Spice Plantation Tour, Ponda", "nature,food", 600, 3, False, "Guided walk with a traditional Goan lunch"), ("Reis Magos Fort", "heritage", 50, 1, False, "Restored fort above the Mandovi river"),
 ("Vagator Beach", "beach,nightlife", 0, 2, False, "Red-cliff beach with sunset cafes")]
CITIES["jaipur"]["attr"] += [("Jaigarh Fort", "heritage", 200, 2, False, "Fort holding one of the world's largest cannons on wheels"), ("Jal Mahal Photo Stop", "relax,heritage", 0, 1, False, "Palace floating in Man Sagar Lake"),
 ("Birla Mandir", "culture", 0, 1, True, "White marble temple, lit up in the evening"), ("Panna Meena Ka Kund", "heritage", 0, 1, False, "Geometric stepwell near Amber"),
 ("Lassi & Kachori Food Trail", "food", 250, 2, True, "Old-city breakfast and sweets stops"), ("Bapu Bazaar Shopping", "shopping", 0, 2, False, "Juttis, block-print fabrics and lac bangles")]
CITIES["manali"]["attr"] += [("Tirthan Valley & GHNP", "nature,adventure", 300, 5, False, "Day trip to a UNESCO Himalayan national park"), ("Naggar Castle", "heritage,culture", 100, 2, True, "500-year-old castle with Himalayan views"),
 ("Beas River Rafting, Kullu", "adventure", 1000, 3, False, "Grade II-III white-water rafting"), ("Atal Tunnel & Sissu", "nature,adventure", 0, 4, False, "World's longest high-altitude tunnel and Lahaul valley"),
 ("Manu Temple", "culture,heritage", 0, 1, False, "Ancient temple in Old Manali"), ("Tibetan Monastery & Market", "culture,shopping", 0, 2, True, "Gadhan Thekchhokling monastery and craft stalls")]
CITIES["munnar"]["attr"] += [("Lockhart Gap Viewpoint", "nature", 0, 1, False, "Misty valley views on the Bodimettu road"), ("Echo Point", "nature,relax", 0, 1, False, "Scenic lakeside stop where your voice echoes"),
 ("Kolukkumalai Sunrise Jeep Trip", "adventure,nature", 1800, 4, False, "Jeep ride to the world's highest tea estate"), ("Tata Tea Museum", "culture", 150, 1, True, "History of Munnar's tea industry"),
 ("Pothamedu Viewpoint", "nature,relax", 0, 1, False, "Tea, coffee and cardamom hill panorama"), ("Anamudi Shola National Park", "nature", 300, 3, False, "Shola forest and wildlife")]
CITIES["mysuru"]["attr"] += [("Jaganmohan Palace & Art Gallery", "heritage,culture", 50, 2, True, "Paintings, instruments and royal artefacts"), ("Karanji Lake & Butterfly Park", "nature,relax", 100, 2, False, "Walkway, aviary and butterfly garden"),
 ("Railway Museum Mysuru", "culture", 50, 1, True, "Vintage locomotives and rail history"), ("Srirangapatna Tipu Sultan Trail", "heritage", 200, 4, False, "Fort, Summer Palace and Daria Daulat Bagh"),
 ("Lalitha Mahal Palace Cafe", "relax,food", 600, 2, True, "High tea in a palace hotel"), ("KRS Dam & Balmuri Falls", "nature", 100, 3, False, "Dam view and riverside walk"),
 ("Sand Sculpture Museum", "culture", 100, 1, True, "Quirky sand art exhibits")]
EAT = {"goa": ["Fisherman's Wharf", "Gunpowder (Assagao)", "Britto's (Baga)", "Vinayak Family Restaurant", "Ritz Classic (Goan fish thali)"],
 "jaipur": ["Laxmi Misthan Bhandar (LMB)", "Rawat Mishthan Bhandar", "Handi Restaurant", "Suvarna Mahal"],
 "manali": ["Johnson's Cafe", "Cafe 1947", "Casa Bella Vita", "Chopsticks"],
 "munnar": ["Saravana Bhavan", "Rapsy Restaurant", "Copper Castle", "Sree Mahaveer"],
 "mysuru": ["Mylari Hotel", "RRR Restaurant", "Gufha Restaurant", "Vinayaka Mylari"]}


def _add(key, name, lat, lon, rows, eat):
    CITIES[key] = {"name": name, "lat": lat, "lon": lon, "attr": [(a, b, int(c), int(d), e == "I", f) for a, b, c, d, e, f in (r.split("|") for r in rows)]}
    EAT[key] = eat
_add("delhi", "Delhi", 28.61, 77.21, ["Red Fort|heritage,culture|50|2|O|Mughal fort and Sound & Light show", "India Gate|heritage,relax|0|1|O|War memorial and evening lawns", "Humayun's Tomb|heritage|100|2|O|Garden tomb that inspired the Taj", "Qutub Minar|heritage|100|2|O|13th-century victory tower",
 "Chandni Chowk Food Walk|food,shopping|300|3|O|Parathas, jalebi and old-Delhi lanes", "Akshardham Temple|culture,relax|0|3|O|Carved temple complex", "National Museum|culture|20|2|I|India's art and history"], ["Karim's", "Paranthe Wali Gali", "Indian Accent", "Bukhara"])
_add("agra", "Agra", 27.18, 78.01, ["Taj Mahal|heritage,culture|1100|3|O|The marble monument of love", "Agra Fort|heritage|600|2|O|Red sandstone Mughal fort", "Mehtab Bagh Sunset|relax,nature|300|1|O|Taj view across the Yamuna", "Fatehpur Sikri|heritage|600|3|O|Abandoned Mughal capital",
 "Itimad-ud-Daulah|heritage|300|1|O|The Baby Taj", "Kinari Bazaar & Petha|shopping,food|0|2|O|Agra sweets and marble crafts"], ["Pinch of Spice", "Joney's Place", "Dasaprakash", "Panchhi Petha"])
_add("udaipur", "Udaipur", 24.58, 73.68, ["City Palace Udaipur|heritage,culture|500|2|I|Palace complex above Lake Pichola", "Lake Pichola Boat Ride|relax|400|1|O|Cruise past Jag Mandir", "Saheliyon Ki Bari|relax,nature|100|1|O|Fountain garden", "Sajjangarh Monsoon Palace|nature,heritage|300|2|O|Hilltop palace with sunset views",
 "Jagdish Temple|culture|0|1|O|Indo-Aryan temple", "Bagore Ki Haveli Dance Show|culture|150|2|I|Evening folk dance"], ["Ambrai", "Natraj Dining Hall", "Upre by 1559 AD", "Millets of Mewar"])
_add("varanasi", "Varanasi", 25.32, 82.97, ["Ganga Aarti, Dashashwamedh Ghat|culture|0|2|O|Evening fire ritual on the river", "Sunrise Boat Ride|relax,culture|400|2|O|Ghats at dawn", "Kashi Vishwanath Temple|culture|0|2|O|One of the 12 Jyotirlingas", "Sarnath|heritage,culture|100|3|O|Where Buddha gave his first sermon",
 "Assi Ghat Walk|relax|0|1|O|Morning yoga and chai", "Banarasi Food & Silk Trail|food,shopping|300|2|O|Kachori, lassi and silk sarees"], ["Kashi Chat Bhandar", "Blue Lassi", "Deena Chaat", "Pizzeria Vaatika"])
_add("rishikesh", "Rishikesh", 30.09, 78.27, ["Laxman Jhula & Ram Jhula|culture|0|1|O|Iconic suspension bridges", "Ganga River Rafting|adventure|1200|3|O|Grade III-IV rapids", "Triveni Ghat Aarti|culture|0|2|O|Evening prayer by the Ganges", "Beatles Ashram|culture,nature|150|2|O|Forest ruins and street art",
 "Neer Garh Waterfall Trek|nature,adventure|50|3|O|Short jungle trail", "Bungee Jumping|adventure|3500|2|O|India's highest fixed platform jump", "Yoga Class|relax|500|2|I|Drop-in morning session"], ["Little Buddha Cafe", "Chotiwala", "Ganga Beach Cafe", "The 4 Seasons"])
_add("ooty", "Ooty", 11.41, 76.70, ["Government Botanical Garden|nature,relax|50|2|O|Terraced gardens", "Ooty Lake Boating|relax|300|2|O|Pedal and row boats", "Nilgiri Mountain Railway|adventure,culture|300|3|O|UNESCO toy train", "Doddabetta Peak|nature|0|2|O|Highest point in the Nilgiris",
 "Tea Factory & Museum|culture,nature|50|1|I|Tea processing tour", "Rose Garden|nature,relax|30|1|O|Thousands of rose varieties", "Pykara Falls|nature|50|2|O|Scenic cascades and boat house"], ["Earl's Secret", "Nahar Sidewalk Cafe", "Hotel Sri Lakshmi Meals", "Savoy Restaurant"])
_add("kochi", "Kochi", 9.93, 76.27, ["Chinese Fishing Nets, Fort Kochi|culture|0|1|O|Cantilever nets at sunset", "Mattancherry Palace|heritage,culture|20|1|I|Portuguese palace with murals", "Jew Town & Synagogue|heritage,shopping|30|2|O|Spice and antique lanes", "Kathakali Show|culture|300|2|I|Evening dance-drama",
 "Backwater Cruise|relax,nature|1500|4|O|Houseboat-style canal cruise", "Marine Drive Walk|relax|0|1|O|Seafront promenade", "Fort Kochi Seafood Dinner|food|600|2|I|Fresh catch of the day"], ["Kayees Biriyani", "Dhe Puttu", "Fort House Restaurant", "Kashi Art Cafe"])
_add("darjeeling", "Darjeeling", 27.04, 88.27, ["Tiger Hill Sunrise|nature|500|2|O|Kanchenjunga at dawn", "Toy Train Joy Ride|heritage,adventure|1500|2|O|Darjeeling Himalayan Railway", "Batasia Loop & War Memorial|heritage,nature|50|1|O|Spiral rail loop with views", "Happy Valley Tea Estate|nature,culture|100|2|O|Tea garden tour",
 "Peace Pagoda|culture,relax|0|1|O|Serene hilltop stupa", "Himalayan Zoo & Mountaineering Institute|nature,adventure|100|2|O|Snow leopards and Everest history", "Mall Road & Chowrasta|shopping,food|0|2|O|Cafes and local crafts"], ["Glenary's", "Kunga Restaurant", "Keventer's", "Sonam's Kitchen"])

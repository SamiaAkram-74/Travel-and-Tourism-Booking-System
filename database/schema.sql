PRAGMA foreign_keys = ON;

-- =====================================================
-- 1. USERS TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    role TEXT NOT NULL DEFAULT 'customer'
        CHECK(role IN ('customer','admin'))
);

-- =====================================================
-- 2. TOURS TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS tours (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    location TEXT NOT NULL,
    duration TEXT NOT NULL,
    description TEXT NOT NULL,
    price INTEGER NOT NULL CHECK(price > 0),
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    theme TEXT NOT NULL,
    itinerary TEXT NOT NULL DEFAULT 'Guided sightseeing'
);

-- =====================================================
-- 3. HOTELS TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS hotels (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    location TEXT NOT NULL,
    stars INTEGER NOT NULL CHECK(stars BETWEEN 1 AND 5),
    description TEXT NOT NULL,
    amenities TEXT NOT NULL,
    price INTEGER NOT NULL CHECK(price > 0),
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    theme TEXT NOT NULL,
    deluxe_price INTEGER NOT NULL DEFAULT 1 
        CHECK(deluxe_price > 0)
);

-- =====================================================
-- 4. FLIGHTS TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS flights (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    flight_code TEXT NOT NULL UNIQUE,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    arrival_time TEXT NOT NULL,
    duration TEXT NOT NULL,
    price INTEGER NOT NULL CHECK(price > 0),
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    business_price INTEGER NOT NULL DEFAULT 1
        CHECK(business_price > 0)
);

-- =====================================================
-- 5. BOOKINGS TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL REFERENCES users(id),

    service_type TEXT NOT NULL 
        CHECK(service_type IN ('tour','hotel','flight')),

    tour_id INTEGER REFERENCES tours(id),
    hotel_id INTEGER REFERENCES hotels(id),
    flight_id INTEGER REFERENCES flights(id),

    item_title TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL CHECK(end_date > start_date),

    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price INTEGER NOT NULL CHECK(unit_price > 0),
    total_price INTEGER NOT NULL CHECK(total_price > 0),

    booking_option TEXT NOT NULL DEFAULT 'Standard',
    subtotal INTEGER NOT NULL DEFAULT 0 CHECK(subtotal >= 0),
    discount INTEGER NOT NULL DEFAULT 0 CHECK(discount >= 0),
    promo_code TEXT NOT NULL DEFAULT '',

    status TEXT NOT NULL DEFAULT 'Confirmed'
        CHECK(status IN ('Confirmed','Cancelled')),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        (service_type = 'tour'
            AND tour_id IS NOT NULL
            AND hotel_id IS NULL
            AND flight_id IS NULL)

        OR

        (service_type = 'hotel'
            AND hotel_id IS NOT NULL
            AND tour_id IS NULL
            AND flight_id IS NULL)

        OR

        (service_type = 'flight'
            AND flight_id IS NOT NULL
            AND tour_id IS NULL
            AND hotel_id IS NULL)
    )
);

-- =====================================================
-- DATABASE INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_bookings_user
ON bookings(user_id);

CREATE INDEX IF NOT EXISTS idx_bookings_tour
ON bookings(tour_id, start_date, end_date, status);

CREATE INDEX IF NOT EXISTS idx_bookings_hotel
ON bookings(hotel_id, start_date, end_date, status);

CREATE INDEX IF NOT EXISTS idx_bookings_flight
ON bookings(flight_id, start_date, end_date, status);

-- =====================================================
-- TOUR PACKAGES (18 RECORDS)
-- All prices are in PKR.
-- Educational demonstration inventory.
-- =====================================================

INSERT OR IGNORE INTO tours
(id, title, location, duration, description, price, capacity, theme, itinerary)
VALUES

(1, 'Hunza Valley Escape', 'Gilgit-Baltistan',
'5 days / 4 nights',
'Discover mountain villages, scenic roads, lakes and the grandeur of the Karakoram. A guided sightseeing package with transport and accommodation.',
24000, 18, 'mountain',
'Arrival and transfer|Village sightseeing|Lake excursion|Scenic valley tour|Departure'),

(2, 'Swat & Kalam Adventure', 'Khyber Pakhtunkhwa',
'3 days / 2 nights',
'Explore pine forests, rivers and alpine valleys with a guided small-group tour.',
16500, 20, 'forest',
'Arrival in Swat|Kalam forest and river excursion|Return journey'),

(3, 'Lahore Heritage Walk', 'Punjab',
'1 day',
'Discover historic architecture, bustling bazaars and local cuisine with an experienced guide.',
4500, 24, 'heritage',
'Morning heritage monuments|Afternoon bazaars and local lunch|Evening return'),

(4, 'Skardu Lakes Expedition', 'Gilgit-Baltistan',
'6 days / 5 nights',
'Enjoy turquoise lakes, rugged mountains and quiet evenings in the highlands.',
32000, 15, 'lake',
'Arrival|Kachura Lake|Historic fort|Valley excursion|Local markets|Departure'),

(5, 'Murree & Galiyat Retreat', 'Punjab',
'2 days / 1 night',
'Take a refreshing break in the forested hills with viewpoints and walking trails.',
9500, 20, 'forest',
'Arrival and hilltop viewpoints|Guided forest walk and return'),

(6, 'Karachi Coastal Discovery', 'Sindh',
'2 days / 1 night',
'Explore coastal landmarks, lively markets and seaside views.',
11000, 20, 'coast',
'Coastal landmarks and city walk|Seaside excursion and departure'),

(7, 'Naran & Kaghan Adventure', 'Khyber Pakhtunkhwa',
'4 days / 3 nights',
'Explore beautiful valleys, mountain roads and the famous Saif-ul-Malook Lake.',
22000, 20, 'mountain',
'Arrival in Naran|Saif-ul-Malook Lake|Kaghan Valley sightseeing|Departure'),

(8, 'Fairy Meadows Expedition', 'Gilgit-Baltistan',
'5 days / 4 nights',
'Experience breathtaking views of Nanga Parbat, mountain trails and peaceful meadows.',
35000, 12, 'mountain',
'Arrival|Jeep transfer|Meadows trek|Mountain sightseeing|Return'),

(9, 'Kumrat Valley Escape', 'Khyber Pakhtunkhwa',
'4 days / 3 nights',
'Discover lush forests, waterfalls, rivers and peaceful camping locations.',
19500, 18, 'forest',
'Arrival|Forest exploration|Waterfall excursion|Departure'),

(10, 'Islamabad City Discovery', 'Islamabad',
'1 day',
'Visit Faisal Mosque, scenic viewpoints, museums and popular city attractions.',
5500, 25, 'heritage',
'Faisal Mosque|Pakistan Monument|Daman-e-Koh|Return'),

(11, 'Multan Cultural Journey', 'Punjab',
'2 days / 1 night',
'Discover historical shrines, traditional bazaars and local handicrafts.',
9500, 22, 'heritage',
'Historical sightseeing|Local markets and return'),

(12, 'Bahawalpur Desert Safari', 'Punjab',
'3 days / 2 nights',
'Explore Derawar Fort, historic palaces and the beautiful Cholistan Desert.',
18500, 18, 'heritage',
'Arrival|Palace and fort sightseeing|Desert excursion and return'),

(13, 'Ziarat Forest Retreat', 'Balochistan',
'3 days / 2 nights',
'Relax among scenic mountains, ancient juniper forests and peaceful landscapes.',
17500, 16, 'forest',
'Arrival|Forest and heritage sightseeing|Departure'),

(14, 'Gwadar Coastal Escape', 'Balochistan',
'4 days / 3 nights',
'Experience beautiful beaches, coastal highways and stunning ocean sunsets.',
26000, 18, 'coast',
'Arrival|Beach sightseeing|Coastal excursion|Departure'),

(15, 'Ratti Gali Lake Adventure', 'Azad Kashmir',
'4 days / 3 nights',
'Explore alpine landscapes, scenic mountain trails and a beautiful glacial lake.',
24500, 15, 'lake',
'Arrival|Jeep excursion|Lake trek|Return'),

(16, 'Neelum Valley Explorer', 'Azad Kashmir',
'5 days / 4 nights',
'Discover rivers, traditional villages, forests and breathtaking mountain scenery.',
28000, 20, 'forest',
'Arrival|Keran sightseeing|Sharda excursion|Kel exploration|Departure'),

(17, 'Chitral & Kalash Cultural Tour', 'Khyber Pakhtunkhwa',
'5 days / 4 nights',
'Explore mountain valleys, traditional settlements and the unique culture of Chitral.',
29500, 16, 'mountain',
'Arrival|Chitral sightseeing|Kalash Valley|Cultural exploration|Departure'),

(18, 'Khanpur Lake Weekend', 'Khyber Pakhtunkhwa',
'2 days / 1 night',
'Enjoy lakeside relaxation, scenic photography and outdoor recreational activities.',
8500, 24, 'lake',
'Arrival and lake activities|Sightseeing and return');

-- =====================================================
-- HOTELS (18 RECORDS)
-- Standard and Deluxe room prices in PKR per night.
-- Fictional demonstration hotels.
-- =====================================================

INSERT OR IGNORE INTO hotels
(id, title, location, stars, description, amenities, price, capacity, theme, deluxe_price)
VALUES

(1, 'Summit View Lodge', 'Hunza', 4,
'A peaceful mountain lodge with scenic views and comfortable rooms.',
'Breakfast, Wi-Fi, Parking, Mountain view',
8900, 12, 'mountain', 13350),

(2, 'Pine Valley Resort', 'Swat', 4,
'A forest-side retreat with spacious rooms and outdoor seating.',
'Breakfast, Wi-Fi, Parking, Restaurant',
7400, 15, 'forest', 11100),

(3, 'Old City Boutique Hotel', 'Lahore', 4,
'An intimate city hotel close to cultural landmarks and dining.',
'Wi-Fi, Air conditioning, Breakfast, Reception',
6300, 18, 'heritage', 9450),

(4, 'Lakeside Comfort Inn', 'Skardu', 3,
'Relax in comfortable rooms after a day of mountain adventures.',
'Wi-Fi, Breakfast, Parking, Lake view',
5800, 10, 'lake', 8700),

(5, 'Sea Breeze Suites', 'Karachi', 5,
'A contemporary coastal hotel with generous rooms and relaxed dining.',
'Pool, Wi-Fi, Gym, Restaurant',
12500, 8, 'coast', 18750),

(6, 'Hilltop Guesthouse', 'Murree', 3,
'A friendly hillside guesthouse with quiet rooms and fresh air.',
'Wi-Fi, Parking, Heating, Breakfast',
4900, 12, 'forest', 7350),

(7, 'Kaghan Mountain Resort', 'Naran', 4,
'A comfortable mountain resort surrounded by beautiful valley views.',
'Wi-Fi, Breakfast, Parking, Mountain view',
8500, 18, 'mountain', 12750),

(8, 'Alpine Meadows Lodge', 'Fairy Meadows', 3,
'A peaceful lodge offering comfortable accommodation near mountain trails.',
'Breakfast, Heating, Mountain view',
6500, 10, 'mountain', 9750),

(9, 'Riverwood Retreat', 'Kumrat', 4,
'A relaxing forest retreat located near scenic rivers and walking trails.',
'Breakfast, Parking, Restaurant, River view',
7800, 14, 'forest', 11700),

(10, 'Capital Grand Hotel', 'Islamabad', 5,
'A modern city hotel with elegant rooms and premium facilities.',
'Wi-Fi, Pool, Gym, Restaurant, Parking',
14500, 25, 'heritage', 21750),

(11, 'Royal Heritage Suites', 'Multan', 4,
'A comfortable hotel inspired by traditional architecture and hospitality.',
'Wi-Fi, Breakfast, Air conditioning, Restaurant',
7200, 20, 'heritage', 10800),

(12, 'Desert Palace Inn', 'Bahawalpur', 4,
'A stylish hotel offering comfortable rooms near historical attractions.',
'Wi-Fi, Parking, Breakfast, Restaurant',
6800, 16, 'heritage', 10200),

(13, 'Juniper Hill Lodge', 'Ziarat', 3,
'A peaceful hillside lodge surrounded by natural beauty.',
'Heating, Parking, Breakfast, Mountain view',
5500, 12, 'forest', 8250),

(14, 'Ocean Pearl Resort', 'Gwadar', 5,
'A premium coastal resort with spacious rooms and ocean views.',
'Pool, Wi-Fi, Restaurant, Sea view, Parking',
15500, 18, 'coast', 23250),

(15, 'Glacier Lake Guesthouse', 'Ratti Gali', 3,
'A simple and comfortable guesthouse for mountain explorers.',
'Breakfast, Heating, Lake view',
4800, 10, 'lake', 7200),

(16, 'Neelum Riverside Hotel', 'Neelum Valley', 4,
'A riverside hotel offering beautiful views and comfortable rooms.',
'Wi-Fi, Breakfast, Parking, River view',
8200, 20, 'forest', 12300),

(17, 'Chitral Highland Resort', 'Chitral', 4,
'A welcoming resort with mountain views and traditional hospitality.',
'Wi-Fi, Breakfast, Restaurant, Heating',
7900, 15, 'mountain', 11850),

(18, 'Khanpur Lake Resort', 'Khanpur', 4,
'A relaxing lakeside resort suitable for families and weekend visitors.',
'Wi-Fi, Parking, Restaurant, Lake view',
9500, 22, 'lake', 14250);

-- =====================================================
-- FLIGHTS (18 RECORDS)
-- Economy and Business class prices in PKR.
-- Fictional airlines and daily flight schedules.
-- =====================================================

INSERT OR IGNORE INTO flights
(id, title, flight_code, origin, destination, departure_time,
arrival_time, duration, price, capacity, business_price)
VALUES

(1, 'Northern Air', 'NA101',
'Lahore', 'Islamabad', '08:10', '09:10',
'1 hr', 11500, 60, 17250),

(2, 'Skyway Express', 'SX202',
'Karachi', 'Lahore', '10:30', '12:20',
'1 hr 50 min', 18500, 60, 27750),

(3, 'Northern Air', 'NA303',
'Islamabad', 'Skardu', '09:00', '10:00',
'1 hr', 17500, 40, 26250),

(4, 'Skyway Express', 'SX404',
'Lahore', 'Karachi', '17:00', '18:50',
'1 hr 50 min', 19000, 60, 28500),

(5, 'Summit Aviation', 'SA505',
'Islamabad', 'Gilgit', '07:30', '08:30',
'1 hr', 16500, 30, 24750),

(6, 'Summit Aviation', 'SA606',
'Karachi', 'Islamabad', '13:00', '15:00',
'2 hr', 20500, 60, 30750),

(7, 'Northern Air', 'NA707',
'Islamabad', 'Lahore', '14:00', '15:00',
'1 hr', 12000, 60, 18000),

(8, 'Skyway Express', 'SX808',
'Lahore', 'Quetta', '07:30', '09:00',
'1 hr 30 min', 16500, 50, 24750),

(9, 'Summit Aviation', 'SA909',
'Skardu', 'Islamabad', '12:00', '13:00',
'1 hr', 18000, 40, 27000),

(10, 'Horizon Airways', 'HA110',
'Karachi', 'Quetta', '09:15', '10:35',
'1 hr 20 min', 15000, 55, 22500),

(11, 'Horizon Airways', 'HA220',
'Islamabad', 'Karachi', '16:00', '18:00',
'2 hr', 19800, 80, 29700),

(12, 'Northern Air', 'NA330',
'Gilgit', 'Islamabad', '10:30', '11:30',
'1 hr', 17000, 30, 25500),

(13, 'Skyway Express', 'SX440',
'Multan', 'Karachi', '11:00', '12:20',
'1 hr 20 min', 14500, 60, 21750),

(14, 'Horizon Airways', 'HA550',
'Karachi', 'Gwadar', '08:00', '09:20',
'1 hr 20 min', 16000, 45, 24000),

(15, 'Summit Aviation', 'SA660',
'Islamabad', 'Chitral', '09:30', '10:30',
'1 hr', 15500, 35, 23250),

(16, 'Horizon Airways', 'HA770',
'Quetta', 'Islamabad', '13:00', '14:30',
'1 hr 30 min', 17500, 55, 26250),

(17, 'Horizon Airways', 'HA880',
'Peshawar', 'Karachi', '15:00', '17:00',
'2 hr', 19500, 70, 29250),

(18, 'Northern Air', 'NA990',
'Karachi', 'Multan', '17:30', '18:50',
'1 hr 20 min', 15500, 60, 23250);

-- =====================================================
-- UPDATE DEFAULT ITINERARIES IN EXISTING DATABASES
-- =====================================================

UPDATE tours
SET itinerary = 'Arrival and transfer|Village sightseeing|Lake excursion|Scenic valley tour|Departure'
WHERE id = 1 AND itinerary = 'Guided sightseeing';

UPDATE tours
SET itinerary = 'Arrival in Swat|Kalam forest and river excursion|Return journey'
WHERE id = 2 AND itinerary = 'Guided sightseeing';

UPDATE tours
SET itinerary = 'Morning heritage monuments|Afternoon bazaars and local lunch|Evening return'
WHERE id = 3 AND itinerary = 'Guided sightseeing';

UPDATE tours
SET itinerary = 'Arrival|Kachura Lake|Historic fort|Valley excursion|Local markets|Departure'
WHERE id = 4 AND itinerary = 'Guided sightseeing';

UPDATE tours
SET itinerary = 'Arrival and hilltop viewpoints|Guided forest walk and return'
WHERE id = 5 AND itinerary = 'Guided sightseeing';

UPDATE tours
SET itinerary = 'Coastal landmarks and city walk|Seaside excursion and departure'
WHERE id = 6 AND itinerary = 'Guided sightseeing';
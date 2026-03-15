#  content/db_bq_tables.sql

CREATE TABLE tourist_bot.country (
  country_id INT64 NOT NULL,
  country_name STRING NOT NULL,
  currency_code STRING NOT NULL,
  PRIMARY KEY (country_id) NOT ENFORCED
);

CREATE TABLE tourist_bot.city (
  city_id INT64 NOT NULL,
  city_name STRING NOT NULL,
  country_id INT64 NOT NULL,
  population INT64,
  PRIMARY KEY (city_id) NOT ENFORCED
);

CREATE TABLE tourist_bot.category (
  category_id INT64 NOT NULL,
  category_name STRING NOT NULL,
  PRIMARY KEY (category_id) NOT ENFORCED
);

CREATE TABLE tourist_bot.attraction (
  attraction_id INT64 NOT NULL,
  attraction_name STRING NOT NULL,
  city_id INT64 NOT NULL,
  description STRING,
  rating FLOAT64,
  PRIMARY KEY (attraction_id) NOT ENFORCED
);

CREATE TABLE tourist_bot.attraction_category (
  attraction_id INT64 NOT NULL,
  category_id INT64 NOT NULL,
  PRIMARY KEY (attraction_id, category_id) NOT ENFORCED
);

CREATE TABLE tourist_bot.ticket_price (
  price_id INT64 NOT NULL,
  attraction_id INT64 NOT NULL,
  ticket_type STRING NOT NULL,
  price_eur FLOAT64 NOT NULL,
  PRIMARY KEY (price_id) NOT ENFORCED
);

INSERT INTO tourist_bot.country VALUES
(1, 'France', 'EUR'),
(2, 'Italy', 'EUR'),
(3, 'Spain', 'EUR'),
(4, 'Germany', 'EUR');

INSERT INTO tourist_bot.city VALUES
(1, 'Paris', 1, 2100000),
(2, 'Rome', 2, 2800000),
(3, 'Barcelona', 3, 1600000),
(4, 'Berlin', 4, 3700000);

INSERT INTO tourist_bot.category VALUES
(1, 'Museum'),
(2, 'Historical Site'),
(3, 'Park'),
(4, 'Landmark');

INSERT INTO tourist_bot.attraction VALUES
(1, 'Louvre Museum', 1, 'Famous art museum', 4.8),
(2, 'Colosseum', 2, 'Ancient Roman amphitheater', 4.7),
(3, 'Park Güell', 3, 'Public park with architecture', 4.6),
(4, 'Brandenburg Gate', 4, '18th-century monument', 4.5);

INSERT INTO tourist_bot.attraction_category VALUES
(1, 1),
(1, 4),
(2, 2),
(2, 4),
(3, 3),
(4, 4);

INSERT INTO tourist_bot.ticket_price VALUES
(1, 1, 'Adult', 17.0),
(2, 1, 'Child', 0.0),
(3, 2, 'Adult', 18.0),
(4, 3, 'Adult', 10.0),
(5, 4, 'Adult', 0.0);

# New table for AI Agent to store synthetic reviews and vibe tags for attractions, enhancing the chatbot's ability 
# to provide personalized recommendations based on user preferences and sentiment analysis.

CREATE TABLE IF NOT EXISTS tourist_bot.attraction_reviews (
    review_id STRING,
    attraction_id INT64,
    attraction_name STRING,
    detailed_description STRING, -- For general semantic search
    vibe_tags ARRAY<STRING>,     -- e.g., ["romantic", "quiet", "historic"]
    user_reviews ARRAY<STRING>,  -- List of synthetic reviews
    generated_at TIMESTAMP
);


CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    min_lat DOUBLE PRECISION NOT NULL,
    max_lat DOUBLE PRECISION NOT NULL,
    min_lon DOUBLE PRECISION NOT NULL,
    max_lon DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS aeroplanes (
    icao24 VARCHAR(8) PRIMARY KEY,
    callsign VARCHAR(20) NOT NULL,
    origin_country VARCHAR(255),
    time_position DOUBLE PRECISION,
    last_contact DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    baro_altitude DOUBLE PRECISION,
    velocity DOUBLE PRECISION,
    true_track DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,
    country_id INT REFERENCES countries(id)
);
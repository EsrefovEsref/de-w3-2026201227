CREATE TABLE dim_date (
    date_key   INTEGER PRIMARY KEY,
    full_date  DATE NOT NULL,
    year INT NOT NULL, month INT NOT NULL, day INT NOT NULL
);

CREATE TABLE dim_person (
    person_key  INTEGER PRIMARY KEY,
    person_id   VARCHAR NOT NULL,
    name        VARCHAR NOT NULL,
    branch      VARCHAR NOT NULL,
    valid_from  DATE NOT NULL,
    valid_to    DATE NOT NULL,
    is_current  BOOLEAN NOT NULL,
    CHECK (valid_from < valid_to)
);

CREATE TABLE dim_item (
    item_key INTEGER PRIMARY KEY,
    item_id  VARCHAR NOT NULL,
    name     VARCHAR NOT NULL
);

CREATE TABLE fact_events (
    event_id   INTEGER PRIMARY KEY,
    person_key INTEGER NOT NULL REFERENCES dim_person(person_key),
    item_key   INTEGER NOT NULL REFERENCES dim_item(item_key),
    date_key   INTEGER NOT NULL REFERENCES dim_date(date_key),
    amount     DECIMAL(10,2) NOT NULL CHECK (amount >= 0)
);
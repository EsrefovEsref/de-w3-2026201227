CREATE TABLE dim_date (
    date_key  INTEGER PRIMARY KEY,   -- 20261004
    full_date DATE    NOT NULL,
    year      INTEGER NOT NULL,
    month     INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    day       INTEGER NOT NULL
);

CREATE TABLE dim_branch (
    branch_key INTEGER PRIMARY KEY,
    branch     VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_item (
    item_key INTEGER PRIMARY KEY,
    item_id  INTEGER NOT NULL UNIQUE,
    title    VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    price    DECIMAL(10,2) NOT NULL CHECK (price >= 0)
);

CREATE TABLE dim_person (               -- SCD tip 2
    person_key INTEGER PRIMARY KEY,     -- surroqat açar
    person_id  INTEGER NOT NULL,        -- təbii (biznes) açar
    name       VARCHAR NOT NULL,
    branch     VARCHAR NOT NULL,
    plan       VARCHAR NOT NULL,
    valid_from DATE    NOT NULL,
    valid_to   DATE    NOT NULL,        -- cari versiya: 9999-12-31
    is_current BOOLEAN NOT NULL,
    CHECK (valid_from < valid_to)
);

CREATE TABLE fact_events (
    event_id   INTEGER PRIMARY KEY,
    person_key INTEGER NOT NULL REFERENCES dim_person(person_key),
    item_key   INTEGER NOT NULL REFERENCES dim_item(item_key),
    branch_key INTEGER NOT NULL REFERENCES dim_branch(branch_key),
    date_key   INTEGER NOT NULL REFERENCES dim_date(date_key),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    amount     DECIMAL(12,2) NOT NULL CHECK (amount >= 0)
);
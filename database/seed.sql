PRAGMA foreign_keys = ON;

INSERT INTO restaurants (
    restaurant_id,
    restaurant_name,
    business_type
)
VALUES (
    1,
    'Perma Cafe',
    'Cafe'
);

INSERT INTO branches (
    branch_id,
    restaurant_id,
    branch_name,
    city,
    country,
    working_hours
)
VALUES (
    1,
    1,
    'Abu Dhabi Main Branch',
    'Abu Dhabi',
    'UAE',
    '06:00-22:00'
);
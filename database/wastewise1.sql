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
INSERT INTO menu_items (
    item_id,
    branch_id,
    item_name,
    category,
    selling_price,
    preparation_cost,
    is_active
)
VALUES
    (1, 1, 'Cappuccino', 'Coffee', 18.00, 5.00, TRUE),
    (2, 1, 'Latte', 'Coffee', 20.00, 6.00, TRUE),
    (3, 1, 'Cold Brew', 'Coffee', 22.00, 7.00, TRUE),
    (4, 1, 'Blueberry Muffin', 'Bakery', 14.00, 4.50, TRUE),
    (5, 1, 'Chicken Sandwich', 'Food', 24.00, 10.00, TRUE);
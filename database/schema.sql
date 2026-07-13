create table restaurents (
    restaurent_id integer primary key,
    restaurent_name varchar(100) not null,
    business_type varchar(50) not null,
    created_at timestamp not null default current_timestamp
);

create table branches (
    branch_id integer primary key,
    restaurent_id integer not null,
    branch_name varchar(100) not null,
    city  varchar(100) not null,
    country varchar(100) not null,
    working_hours varchar(100) not null,
    created_at timestamp not null default current_timestamp,
    foreign key (restaurent_id)
         references restaurents(restaurent_id)
);

CREATE TABLE menu_items (
    item_id INTEGER PRIMARY KEY,
    branch_id INTEGER NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    selling_price DECIMAL(10, 2) NOT NULL CHECK (selling_price >= 0),
    preparation_cost DECIMAL(10, 2) NOT NULL CHECK (preparation_cost >= 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id)
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    branch_id INTEGER NOT NULL,
    order_datetime TIMESTAMP NOT NULL,
    payment_method VARCHAR(30),
    total_amount DECIMAL(10, 2) NOT NULL CHECK (total_amount >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id)
);


CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    selling_price DECIMAL(10, 2) NOT NULL CHECK (selling_price >= 0),
    subtotal DECIMAL(10, 2) NOT NULL CHECK (subtotal >= 0),

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    FOREIGN KEY (item_id)
        REFERENCES menu_items(item_id)
);

CREATE TABLE inventory_items (
    inventory_item_id INTEGER PRIMARY KEY,
    branch_id INTEGER NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    minimum_stock_level DECIMAL(10,2) NOT NULL,
    current_stock DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id)
);

CREATE TABLE inventory_purchases (
    purchase_id INTEGER PRIMARY KEY,
    inventory_item_id INTEGER NOT NULL,
    supplier_name VARCHAR(100),
    purchase_date DATE NOT NULL,
    quantity_purchased DECIMAL(10,2) NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL,
    expiry_date DATE,

    FOREIGN KEY (inventory_item_id)
        REFERENCES inventory_items(inventory_item_id)
);

CREATE TABLE inventory_usage (
    usage_id INTEGER PRIMARY KEY,
    inventory_item_id INTEGER NOT NULL,
    production_id INTEGER NOT NULL,
    quantity_used DECIMAL(10,2) NOT NULL,
    usage_date DATE NOT NULL,

    FOREIGN KEY (inventory_item_id)
        REFERENCES inventory_items(inventory_item_id),
        
        FOREIGN KEY (production_id)
    REFERENCES production(production_id)
);

CREATE TABLE production (
    production_id INTEGER PRIMARY KEY,
    branch_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    production_date DATE NOT NULL,
    quantity_produced INTEGER NOT NULL CHECK (quantity_produced >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id),

    FOREIGN KEY (item_id)
        REFERENCES menu_items(item_id)
);

CREATE TABLE recipe_ingredients (
    recipe_ingredient_id INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL,
    inventory_item_id INTEGER NOT NULL,
    quantity_required DECIMAL(10,2) NOT NULL CHECK (quantity_required > 0),
    unit VARCHAR(20) NOT NULL,

    FOREIGN KEY (item_id)
        REFERENCES menu_items(item_id),

    FOREIGN KEY (inventory_item_id)
        REFERENCES inventory_items(inventory_item_id)
);

CREATE TABLE ai_recommendations (
    recommendation_id INTEGER PRIMARY KEY,
    branch_id INTEGER NOT NULL,
    recommendation_date DATE NOT NULL,
    recommendation_type VARCHAR(50) NOT NULL,
    recommendation_text TEXT NOT NULL,
    priority VARCHAR(20),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id)
);

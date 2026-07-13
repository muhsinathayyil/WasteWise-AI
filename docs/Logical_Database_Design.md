# Logical Database Design

## Restaurant

### Purpose

Stores information about each business using WasteWise AI.

### Columns

restaurent_id 
restaurent_name
business_type
created_at

## Branch

### Purpose

Stores information about each physical branch of a restaurant.

### Columns

branch_id
restaurent_id
branch_name
city
country
Working_hours
created_at

## Menu Item

### Purpose
Stores the master information for every menu item sold by a restaurant

### Columns

- item_id
- restaurant_id
- item_name
- category
- selling_price
- preparation_cost
- preparation_cost
- is_active

## Production
### Purpose
Stores how many units of each menu item were prepared on a specific day.
### Columns
production_id
branch_id
item_id
production_date
quantity_produced
created_at

## Orders
### Purpose
Stores each customer order placed through the POS system.
### Columns
order_id
branch_id
order_datetime
payment_method
total_amount
created_at

## Order_Items
### Purpose
Stores every menu item inside a customer order.
### Columns
order_item_id
order_id
item_id
quantity
selling_price
subtotal

## Inventory_Item
### Purpose
Stores all raw ingredients used by the restaurant.
### Columns
inventory_item_id
branch_id
item_name
unit
minimum_stock_level
current_stock
created_at

## Inventory_Purchase
### Purpose
Stores inventory purchases from suppliers.
### Columns
purchase_id
inventory_item_id
supplier_name
purchase_date
quantity_purchased
unit_cost
expiry_date

## Inventory_Usage
### Purpose
Stores how much inventory was consumed during food preparation.
### Columns
usage_id
inventory_item_id
production_id
quantity_used
usage_date

## Recipe_Ingredients
### Purpose
Defines which ingredients are required to prepare each menu item.
### Columns
recipe_id
item_id
inventory_item_id
quantity_required
unit

## AI_Recommendation
### Purpose
Stores AI-generated operational recommendations for restaurant managers.

### Columns
recommendation_id
branch_id
recommendation_date
recommendation_type
recommendation_text
priority
created_at






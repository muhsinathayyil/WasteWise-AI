# Database Design

## Purpose

## Business Questions This Database Must Answer

## Core Entities

### Restaurant
The business using WasteWise AI.
Stores restaurant-level information.

Fields:
- restaurant_id
- restaurant_name
- business_type
- city
- country

### Branch
A physical location of a restaurant or food-service business.
Stores branch/location-level information.

Fields:
- branch_id
- restaurant_id
- branch_name
- location
- opening_hours

### Menu Item
A sellable food item such as croissant, biryani, sandwich, salad, or coffee.
Stores menu items sold by the restaurant.

Fields:
- item_id
- restaurant_id
- item_name
- category
- selling_price
- preparation_cost

### Inventory Item
An ingredient or raw material used to prepare menu items.
Stores ingredients or raw materials.

Fields:
- inventory_item_id
- restaurant_id
- item_name
- unit
- cost_per_unit


### Daily Production
The quantity of each menu item prepared on a specific date.
Stores how much food was prepared each day.

Fields:
- production_id
- branch_id
- item_id
- production_date
- quantity_produced

### Daily Sales
The quantity of each menu item sold on a specific date.
Stores how much food was sold each day.

Fields:
- sales_id
- branch_id
- item_id
- sales_date
- quantity_sold
- revenue

### Waste Record
Food or ingredient waste recorded for a specific date, branch, and item.
Stores food or ingredient waste.

Fields:
- waste_id
- branch_id
- item_id
- inventory_item_id
- waste_date
- quantity_wasted
- waste_reason
- estimated_loss

### AI Recommendation
AI-generated operational advice based on sales, production, waste, and inventory patterns.
Stores AI-generated recommendations.

Fields:
- recommendation_id
- branch_id
- recommendation_date
- recommendation_type
- recommendation_text
- priority_level

## Relationships

- One restaurant can have many branches.
- One branch belongs to one restaurant.

- One restaurant can have many menu items.
- One menu item belongs to one restaurant.

- One branch can record many daily production entries.
- One daily production entry belongs to one branch and one menu item.

- One branch can record many daily sales entries.
- One daily sales entry belongs to one branch and one menu item.

- One branch can record many waste records.
- One waste record belongs to one branch and may be linked to one menu item or one inventory item.

- One restaurant can have many inventory items.
- One inventory item belongs to one restaurant.

- One branch can receive many AI recommendations.
- One AI recommendation belongs to one branch.

## Initial Tables

## Transaction Tables
### Orders
Stores one customer purchase.
- order_id
- branch_id
- order_datetime
- payment_method
- total_amount

### Order_Items
Stores every menu item inside one order.
- order_item_id
- order_id
- item_id
- quantity
- selling_price

## Inventory Brainstorm

A café owner may need to know:

- What inventory items are currently available.
- Current stock quantity.
- Unit of measurement, such as litres, kg, grams, or pieces.
- Supplier or producer.
- Purchase cost.
- Expiry date.
- Items close to expiry.
- Minimum stock level.
- Whether an item is overstocked or running low.

## Inventory Model Decision

The inventory design will be separated into three concepts:

### inventory_items

Stores the master list of ingredients or raw materials used by the business.

Examples:
- Milk
- Coffee Beans
- Flour
- Sugar
- Chicken

### inventory_purchases

Stores inventory purchase records, including supplier, purchase date, expiry date, quantity purchased, and cost.

This is needed because the same item can be purchased multiple times with different expiry dates, suppliers, and prices.

### inventory_usage

Stores inventory consumption records, including how much of an item was used on a specific date.

This is needed to understand how inventory is being consumed and to support waste, stockout, and cost analysis.

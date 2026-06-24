# SKU // Inventory Management System

A full-stack, lightweight web application for managing shop inventory, tracking sales, and analyzing warehouse performance. Built with **Python**, **Flask**, and **SQLite**, styled with **Tailwind CSS**.

## Features
- **Relational DB Architecture:** Designed with `products`, `categories`, and `sales` tables enforcing Foreign Key constraints.
- **Transactional Consistency:** Stock reduction and sales logging are executed within safe SQL transactions (`commit`/`rollback`).
- **Advanced SQL Analytics:** Real-time generation of operational insights using complex queries (`JOIN`, `GROUP BY`, `SUM`, `LIMIT`).
- **Modern Minimalist UI:** High-contrast dark mode dashboard built for clean data visualization.

## Technical Stack
- **Backend:** Python 3, Flask
- **Database:** SQLite3
- **Frontend:** HTML5, Tailwind CSS

## Getting Started

1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR-USERNAME/inventory-management-system.git](https://github.com/eevg11/Inventory-Management-System.git)
   cd inventory-management-system   
2. Install dependencies:
    ```bash
    pip install flask
3. Run the application:
    ```bash
    python app.py
4. Open http://127.0.0.1:5000/ in your web browser. The database (shop_inventory.db) will be automatically created on the first launch.
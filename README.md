# 🐍 Relational Restaurant Server & SQL Data Store

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?style=flat-round&logo=python&logoColor=white)](https://www.python.org)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57.svg?style=flat-round&logo=sqlite&logoColor=white)](https://www.sqlite.org)
[![PyInstaller](https://img.shields.io/badge/PyInstaller-Bundle-blue.svg?style=flat-round)](https://pyinstaller.org)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-round)](https://opensource.org/licenses/MIT)

A lightweight, high-performance local restaurant backend server and SQL database manager. Engineered with Python, this system acts as the central local hub for processing point-of-sale transactions, updating inventories, and maintaining reliable SQLite relational transaction logs on physical terminal devices.

![Food Restaurant Portfolio Banner](assets/food_restaurant_banner.png)

---

## 🌟 System Overview & Capabilities

The **Food Restaurant Backend** is designed for offline-first local merchant terminals, offering near-zero latency operations by avoiding slow cloud network queries:

### 🐍 1. High-Performance SQL Engine
- **Relational Data Schema:** Operates two robust relational SQLite datastores (`adk_database.db` and `restaurant.db`) tracking menu configurations, staff records, active tables, and sales archives.
- **Auto-Seeding Actions:** Relational tables initialize themselves automatically on first load with core mock menus and staff profiles.

### 🚀 2. Local Python Server Hub
- **Core Processing (`main.py`):** An asynchronous Python engine coordinating incoming connection requests, terminal order checks, and billing commands.
- **Static Assets Pipeline:** Interfaces with local CSS and styling layouts (`static/`) to render control panel dashboards locally.

### 📦 3. Standalone Bundling (PyInstaller)
- **Binary compilation (`ADKPos_Server.spec`):** Pre-configured PyInstaller instructions compilation script packaging the entire environment into a single, lightweight Windows executable (`.exe`) file, allowing merchants to deploy the server with a single click.

---

## 🏗️ Architecture & SQLite Schema Flow

```mermaid
graph TD
    %% Nodes
    A[🖥️ Cashier GUI Terminal] -->|TCP Connection| B[🐍 Python main.py Server]
    B -->|Dynamic SQL Queries| C{🗄️ SQLite Engine}
    C -->|Relational Write| D[(restaurant.db)]
    C -->|Configuration Write| E[(adk_database.db)]

    %% Operations
    subgraph Local Database Tables
        D -->|Query/Update| F[📊 active_orders]
        D -->|Query/Update| G[🍕 menu_items]
        E -->|Query/Update| H[👥 staff_accounts]
    end

    %% Styles
    classDef highlight fill:#FF5722,stroke:#E64A19,stroke-width:2px,color:#fff;
    classDef database fill:#003B57,stroke:#002b40,stroke-width:2px,color:#fff;
    classDef logic fill:#4CAF50,stroke:#388E3C,stroke-width:2px,color:#fff;
    class B highlight;
    class D,E database;
    class F,G,H logic;
```

---

## 📂 Project Directory Mapping

```text
Food Restaurant/ (Project Root)
├── assets/                     # Branding banner & visual assets
├── static/                     # Styling layouts & dashboard assets
├── main.py                     # Asynchronous backend script & server logic
├── ADKPos_Server.spec          # PyInstaller bundle compilation script
├── .gitignore                  # Security pattern ignores (DBs, logs, caches)
├── adk_database.db             # Local configuration relational DB (Ignored from git)
└── restaurant.db               # Transaction relational database (Ignored from git)
```

---

## ⚡ Getting Started

### Prerequisites
- [Python 3.10 or higher](https://www.python.org/downloads/)
- [SQLite3 Command Line Shell](https://www.sqlite.org/download.html) (Optional, for database inspection)

### 🐍 Development Server Startup

1. **Clone & Navigate:**
   ```bash
   cd "Food Restaurant"
   ```

2. **Set Up a Virtual Environment (Optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch Python Backend Server:**
   ```bash
   python main.py
   ```
   *The backend relational database tables will automatically compile and seed themselves on first launch.*

---

### 📦 Compilation & Packaging

To compile this server script into a standalone Windows executable (`.exe`):

1. **Install PyInstaller:**
   ```bash
   pip install pyinstaller
   ```

2. **Trigger Compilation Build:**
   ```bash
   pyinstaller ADKPos_Server.spec
   ```
   *Outputs are generated under the `dist/` directory as a lightweight, zero-dependency server package ready for distribution.*

---

## 🛡️ License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

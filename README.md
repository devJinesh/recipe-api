# Recipe Data Collection and API Development

This project provides a simple API for recipe data, built with **FastAPI** and **SQLite**.

---

## Setup

### Prerequisites

- Python 3.11

### Installation

Install the required Python packages using pip:

```bash
pip install "fastapi[all]" sqlalchemy
```

### Data File

Create a `recipes.json` file in the root of the project folder.  
This file must contain an array of recipe objects that will be loaded into the database.

---

## Running the Application

### Initialize the Database

The first time you run the project (or whenever you update `recipes.json`), you need to populate the database.  
Run the following command:

```bash
python main.py
```

This will create a `recipes.db` file and load the data into it.

### Start the API Server

To start the web server, use the following command:

```bash
uvicorn main:app --reload
```

The application will be available at [http://127.0.0.1:8000](http://127.0.0.1:8000).

---

## API Endpoints

- `GET /`  
    A simple HTML frontend to view and interact with the recipes.

- `GET /api/recipes`  
    Retrieves a paginated list of all recipes.

- `GET /api/recipes/search`  
    Searches recipes based on query parameters.

- `GET /docs`  
    Interactive API documentation (Swagger UI).
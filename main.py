import json
from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import create_engine, Column, Integer, String, Float, Text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base

DATABASE_URL = "sqlite:///./recipes.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Recipe(Base):
    __tablename__ = "recipes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    cuisine = Column(String)
    rating = Column(Float)
    prep_time = Column(Integer)
    cook_time = Column(Integer)
    total_time = Column(Integer)
    description = Column(Text)
    nutrients = Column(Text)
    serves = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# API endpoints
@app.get("/api/recipes")
def get_recipes(db: Session = Depends(get_db)):
    recipes = db.query(Recipe).all()
    return {"data": recipes}

@app.get("/api/recipes/search")
def search_recipes(request: Request, db: Session = Depends(get_db)):
    params = request.query_params
    query = db.query(Recipe)

    if "title" in params:
        query = query.filter(Recipe.title.contains(params["title"]))
    # other filters skipped / incomplete

    return query.all()

html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Recipe Book</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;700&display=swap');

        body {
            font-family: 'Roboto', sans-serif;
            background-color: #f4f7f6;
            color: #333;
            margin: 0;
            padding: 20px;
        }
        .container {
            max-width: 900px;
            margin: 20px auto;
            padding: 20px;
            background-color: #ffffff;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            font-weight: 700;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #e0e0e0;
        }
        thead tr {
            background-color: #4a6fa5;
            color: #ffffff;
            font-weight: 400;
        }
        tbody tr {
            transition: background-color 0.2s ease-in-out;
        }
        tbody tr:hover {
            background-color: #f9f9f9;
            cursor: pointer;
        }
        #details-container {
            margin-top: 30px;
            padding: 20px;
            background-color: #2c3e50;
            color: #fff;
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        #details-container h2 {
            margin-top: 0;
            border-bottom: 1px solid #556a7f;
            padding-bottom: 10px;
            font-weight: 400;
        }
        #details {
            white-space: pre-wrap;
            word-wrap: break-word;
            font-family: 'Courier New', Courier, monospace;
            background-color: #1f2a36;
            padding: 15px;
            border-radius: 4px;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Recipe Book</h1>
        <table id="recipes-table">
            <thead>
                <tr>
                    <th>Title</th>
                    <th>Cuisine</th>
                    <th>Rating</th>
                </tr>
            </thead>
            <tbody>
                <!-- Rows will be injected by JavaScript -->
            </tbody>
        </table>
        
        <div id="details-container" style="display:none;">
            <h2>Recipe:</h2>
            <pre id="details"></pre>
        </div>
    </div>

    <script>
        document.addEventListener('DOMContentLoaded', function() {
            fetch('/api/recipes?page=1&limit=10')
                .then(response => response.json())
                .then(data => {
                    const tableBody = document.querySelector("#recipes-table tbody");
                    if (!data.data || data.data.length === 0) {
                        const row = document.createElement('tr');
                        const cell = document.createElement('td');
                        cell.colSpan = 3;
                        cell.textContent = "No recipes found.";
                        cell.style.textAlign = "center";
                        row.appendChild(cell);
                        tableBody.appendChild(row);
                        return;
                    }
                    
                    data.data.forEach(recipe => {
                        const row = document.createElement('tr');
                        
                        const titleCell = document.createElement('td');
                        titleCell.textContent = recipe.title || 'N/A';
                        
                        const cuisineCell = document.createElement('td');
                        cuisineCell.textContent = recipe.cuisine || 'N/A';
                        
                        const ratingCell = document.createElement('td');
                        ratingCell.textContent = recipe.rating !== null ? recipe.rating : 'N/A';
                        
                        row.appendChild(titleCell);
                        row.appendChild(cuisineCell);
                        row.appendChild(ratingCell);
                        
                        row.addEventListener('click', () => {
                            document.getElementById('details').textContent = JSON.stringify(recipe, null, 2);
                            document.getElementById('details-container').style.display = 'block';
                        });
                        tableBody.appendChild(row);
                    });
                })
                .catch(error => {
                    console.error("Failed to fetch recipes:", error);
                    const tableBody = document.querySelector("#recipes-table tbody");
                    const row = document.createElement('tr');
                    const cell = document.createElement('td');
                    cell.colSpan = 3;
                    cell.textContent = "Error loading data.";
                    cell.style.textAlign = "center";
                    row.appendChild(cell);
                    tableBody.appendChild(row);
                });
        });
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def home():
    return html_content

def setup_database():
    db = SessionLocal()
    try:
        with open("recipes.json") as f:
            data = json.load(f)
            for item in data:
                r = Recipe(
                    title=item.get("title"),
                    cuisine=item.get("cuisine"),
                    rating=item.get("rating"),
                    prep_time=item.get("prep_time"),
                    cook_time=item.get("cook_time"),
                    total_time=item.get("total_time"),
                    description=item.get("description"),
                    nutrients=str(item.get("nutrients")),  # sloppy storage
                    serves=item.get("serves")
                )
                db.add(r)
            db.commit()
    except:
        print("recipes.json missing or invalid")
    db.close()

if __name__ == "__main__":
    setup_database()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

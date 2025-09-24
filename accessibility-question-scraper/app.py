from fastapi import FastAPI
from main_scraper import main
import uvicorn

app = FastAPI()

@app.get("/scrape")
def scrape():
    results = main(return_results=True)
    return results if results else []  # always return array

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

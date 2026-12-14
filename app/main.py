from fastapi import FastAPI

app = FastAPI(
    title="Smart Delivery Management System",
    version="1.0.0")

@app.get("/")
def health_check():
    return {"status": "running"}
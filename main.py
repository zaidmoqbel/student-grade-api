from fastapi import FastAPI

app = FastAPI(title="Student Course & Grade Manager API")

@app.get("/")
def read_root():
    return {"message": "Student Grade API is running 🚀"}

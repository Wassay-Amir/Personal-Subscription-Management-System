from fastapi import FastAPI

app = FastAPI(
    title="Personal Subscription Management System",
    description="Manage subscriptions and track upcoming renewals.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Personal Subscription Management System API is running!"
    }
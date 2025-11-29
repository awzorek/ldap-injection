from flask import Flask
from routes import create_routes

app = Flask(__name__)
app.secret_key = "baiim_lab"

create_routes(app)

if __name__ == "__main__":
    app.run()
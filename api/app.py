
from flask import Flask

app = Flask(__name__)


@app.route('/')
def home():
    return "Welcome to Healthcare Interoperability API"


@app.route('/hello')
def hello():
    return "Hello! Flask is working."


if __name__ == '__main__':
    app.run(debug=True)
    
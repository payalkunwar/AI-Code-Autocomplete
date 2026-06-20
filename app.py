from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from datetime import datetime
from transformers import pipeline

app = Flask(__name__)
client = MongoClient("mongodb://localhost:27017/")

db = client["autocomplete_db"]

logs_collection = db["autocomplete_logs"]
print("Loading CodeParrot model...")

generator = pipeline(
    "text-generation",
    model="codeparrot/codeparrot-small"
)

print("CodeParrot loaded successfully!")


def autocomplete_engine(code):

    code = code.strip().lower()

    patterns = {

        # Python

        "for i in":
        "range(10):\n    print(i)",

        "if age >= 18":
        "print('Adult')",

        "try:":
        """
    pass
except Exception as e:
    print(e)
""",

        "def factorial":
        """
    if n == 0:
        return 1
    return n * factorial(n - 1)
""",

        "def calculate_sum":
        """
    return a + b
""",

        # Java

        "public class student":
        """
{
    private String name;

    public Student(String name) {
        this.name = name;
    }
}
""",

        "public static void main":
        """
{
    System.out.println("Hello World");
}
""",

        # C++

        "#include":
        """
using namespace std;

int main()
{
    return 0;
}
""",

        # JavaScript

        "async function fetchusers":
        """
{
    const response = await fetch('/api/users');
    return response.json();
}
""",

        # SQL

        "select * from users where":
        "id = 1;"

    }

    for key, value in patterns.items():

        if key in code:
            return value

    return None

@app.route("/server")
def server():
    return jsonify({"server": "Backend-1"})


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json()

    code = data.get("code", "")

    suggestion = autocomplete_engine(code)

    if suggestion:

        return jsonify({
            "suggestion": suggestion
        })

    try:

        prompt = f"""
# Complete this code

{code}
"""

        result = generator(
            prompt,
            max_new_tokens=30,
            temperature=0.1,
            do_sample=False,
            truncation=True
        )

        generated_text = result[0]["generated_text"]

        suggestion = generated_text.replace(
            prompt,
            ""
        ).strip()

        if not suggestion:
            suggestion = "No suggestion generated."

        return jsonify({
            "suggestion": suggestion
        })

    except Exception as e:

        return jsonify({
            "suggestion": f"AI Error: {str(e)}"
        })

@app.route("/history")
def history():

    records = logs_collection.find().sort("_id", -1).limit(20)

    data = []

    for record in records:

        data.append({
            "input_code": record["input_code"],
            "suggestion": record["suggestion"],
            "timestamp": str(record["timestamp"])
        })

    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
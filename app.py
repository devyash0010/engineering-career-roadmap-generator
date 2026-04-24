
"""
Engineering Career Roadmap Generator
------------------------------------
Flask web app that generates a career learning roadmap
for engineering students based on their current skills.
"""

from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), "skills_data.json")

def get_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def parse_user_skills(skill_string):
    if not skill_string:
        return []
    return [s.strip() for s in skill_string.split(",") if s.strip()]

def check_skill_gap(user_skills, required):
    matched = []
    missing = []
    user_lower = [s.lower() for s in user_skills]

    for skill in required:
        if skill.lower() in user_lower:
            matched.append(skill)
        else:
            missing.append(skill)

    return matched, missing

def calculate_score(matched, total):
    if len(total) == 0:
        return 0
    return int((len(matched) / len(total)) * 100)

def generate_roadmap(name, skills, goal, data):

    path = data["career_paths"][goal]
    required = path["core_skills"] + path["advanced_skills"]

    core_match, core_missing = check_skill_gap(skills, path["core_skills"])
    adv_match, adv_missing = check_skill_gap(skills, path["advanced_skills"])

    matched_all = core_match + adv_match
    readiness = calculate_score(matched_all, required)

    return {
        "student_name": name,
        "career_goal": goal,
        "icon": path["icon"],
        "description": path["description"],
        "matched_skills": matched_all,
        "missing_core": core_missing,
        "missing_advanced": adv_missing,
        "projects": path["suggested_projects"],
        "resources": path["resources"],
        "milestones": path["milestones"],
        "readiness_score": readiness
    }

@app.route("/")
def home():
    data = get_data()
    goals = list(data["career_paths"].keys())
    return render_template("index.html", goals=goals)

@app.route("/generate", methods=["POST"])
def generate():
    info = request.get_json()
    name = info.get("name")
    skills = info.get("skills")
    goal = info.get("goal")

    if not name or not skills or not goal:
        return jsonify({"success": False})

    data = get_data()
    skill_list = parse_user_skills(skills)
    roadmap = generate_roadmap(name, skill_list, goal, data)

    return jsonify({
        "success": True,
        "roadmap": roadmap
    })

if __name__ == "__main__":
    print("Server running at http://127.0.0.1:5000")
    app.run(debug=True)

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal import PortalController, StudentNotFoundError, CourseNotFoundError, EnrollmentError

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)


portal = PortalController()


@app.route("/")
def index():
    return send_from_directory("templates", "index.html")


@app.route("/api/students", methods=["GET"])
def get_students():
    return jsonify(portal.all_students_summary())

@app.route("/api/students", methods=["POST"])
def register_student():
    data = request.json
    try:
        student = portal.register_student(
            data["name"], data["department"],
            data["email"], data["phone"], data["address"]
        )
        return jsonify({"success": True, "student_id": student.student_id,
                        "message": f"Student {student.name} registered successfully!"}), 201
    except KeyError as e:
        return jsonify({"success": False, "error": f"Missing field: {e}"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route("/api/students/<student_id>", methods=["GET"])
def get_student(student_id):
    try:
        return jsonify(portal.get_student_summary(student_id))
    except StudentNotFoundError as e:
        return jsonify({"error": str(e)}), 404


@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify(portal.all_courses_list())


@app.route("/api/enroll", methods=["POST"])
def enroll():
    data = request.json
    try:
        portal.enroll_student(
            data["student_id"], data["course_code"],
            data["semester"], int(data["year"])
        )
        return jsonify({"success": True, "message": "Enrolled successfully!"})
    except (StudentNotFoundError, CourseNotFoundError) as e:
        return jsonify({"success": False, "error": str(e)}), 404
    except (EnrollmentError, ValueError) as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/grades", methods=["POST"])
def assign_grade():
    data = request.json
    try:
        grade = portal.assign_grade(
            data["student_id"], data["course_code"],
            data["semester"], int(data["year"]), float(data["marks"])
        )
        return jsonify({"success": True,
                        "grade": grade.letter,
                        "grade_points": grade.points,
                        "message": f"Grade {grade.letter} assigned!"})
    except (StudentNotFoundError, EnrollmentError) as e:
        return jsonify({"success": False, "error": str(e)}), 404
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/transcript/<student_id>", methods=["GET"])
def get_transcript(student_id):
    fmt = request.args.get("format", "text")
    try:
        transcript = portal.generate_transcript(student_id, fmt)
        return jsonify({"transcript": transcript, "format": fmt})
    except StudentNotFoundError as e:
        return jsonify({"error": str(e)}), 404

if __name__ == "__main__":
    print("=" * 50)
    print("  University Student Portal Server")
    print("  Visit: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)

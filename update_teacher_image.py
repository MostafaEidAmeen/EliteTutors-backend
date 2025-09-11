from src.main import app, db
from src.models.teacher import Teacher

with app.app_context():
    teacher = Teacher.query.filter_by(email="mostafa.eid.ameen@example.com").first()
    if teacher:
        teacher.profile_picture = "/static/images/teachers/mostafa_eid_ameen.jpg"
        db.session.commit()
        print("Teacher profile updated with image path.")
    else:
        print("Teacher not found.")



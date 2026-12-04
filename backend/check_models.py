from sqlalchemy.orm import configure_mappers

# Import all models
from app.models.academic_risk import AcademicRiskModel
from app.models.academic_year import AcademicYearModel
from app.models.achievement import AchievementModel
from app.models.character import CharacterModel
from app.models.college import CollegeModel
from app.models.course_prerequisite import CoursePrerequistsModel
from app.models.course import CourseModel
from app.models.course_offering import CourseOfferingModel
from app.models.deadline import DeadlineModel
from app.models.enrollment import EnrollmentModel
from app.models.faq import FAQModel
from app.models.faq_category import FAQCategoryModel
from app.models.grade import GradeModel
from app.models.notification import NotificationModel
from app.models.program import ProgramModel
from app.models.program_course import ProgramCourseModel
from app.models.semester import SemesterModel
from app.models.student import StudentModel
from app.models.student_character import StudentCharacterModel
from app.models.student_progress import StudentProgressModel
from app.models.study_plan import StudyPlanModel
from app.models.student_achievement import StudentAchievementModel
from app.models.study_plan_item import StudyPlanItemModel
from app.models.task import TaskModel
from app.models.university import UniversityModel

configure_mappers()

print("All relationships are configured successfully!")

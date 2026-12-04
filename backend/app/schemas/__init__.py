from app.schemas.university import UniversityCreate, UniversityRead, UniversityUpdate
from app.schemas.college import CollegeCreate, CollegeRead, CollegeUpdate
from app.schemas.program import ProgramCreate, ProgramRead, ProgramUpdate
from app.schemas.program_course import ProgramCourseCreate, ProgramCourseRead, ProgramCourseUpdate
from app.schemas.course import CourseCreate, CourseRead, CourseUpdate
from app.schemas.course_prerequisite import CoursePrerequisiteCreate, CoursePrerequisiteRead
from app.schemas.academic_year import AcademicYearCreate, AcademicYearRead, AcademicYearUpdate
from app.schemas.semester import SemesterCreate, SemesterRead, SemesterUpdate
from app.schemas.course_offering import CourseOfferingCreate, CourseOfferingRead, CourseOfferingUpdate
from app.schemas.student import StudentCreate, StudentRead, StudentUpdate, StudentLogin
from app.schemas.enrollment import EnrollmentCreate, EnrollmentRead, EnrollmentUpdate
from app.schemas.grade import GradeCreate, GradeRead, GradeUpdate
from app.schemas.deadline import DeadlineCreate, DeadlineRead, DeadlineUpdate
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.schemas.study_plan import StudyPlanCreate, StudyPlanRead, StudyPlanUpdate
from app.schemas.study_plan_item import StudyPlanItemCreate, StudyPlanItemRead, StudyPlanItemUpdate
from app.schemas.academic_risk import AcademicRiskCreate, AcademicRiskRead, AcademicRiskUpdate
from app.schemas.achievement import AchievementCreate, AchievementRead, AchievementUpdate
from app.schemas.student_achievement import StudentAchievementRead
from app.schemas.character import CharacterCreate, CharacterRead, CharacterUpdate
from app.schemas.student_character import StudentCharacterRead, StudentCharacterUpdate
from app.schemas.student_progress import StudentProgressRead, StudentProgressUpdate
from app.schemas.notification import NotificationCreate, NotificationRead, NotificationUpdate
from app.schemas.faq_category import FaqCategoryCreate, FaqCategoryRead, FaqCategoryUpdate
from app.schemas.faq import FaqCreate, FaqRead, FaqUpdate

__all__ = [
    "UniversityCreate", "UniversityRead", "UniversityUpdate",
    "CollegeCreate", "CollegeRead", "CollegeUpdate",
    "ProgramCreate", "ProgramRead", "ProgramUpdate",
    "ProgramCourseCreate", "ProgramCourseRead", "ProgramCourseUpdate",
    "CourseCreate", "CourseRead", "CourseUpdate",
    "CoursePrerequisiteCreate", "CoursePrerequisiteRead",
    "AcademicYearCreate", "AcademicYearRead", "AcademicYearUpdate",
    "SemesterCreate", "SemesterRead", "SemesterUpdate",
    "CourseOfferingCreate", "CourseOfferingRead", "CourseOfferingUpdate",
    "StudentCreate", "StudentRead", "StudentUpdate", "StudentLogin",
    "EnrollmentCreate", "EnrollmentRead", "EnrollmentUpdate",
    "GradeCreate", "GradeRead", "GradeUpdate",
    "DeadlineCreate", "DeadlineRead", "DeadlineUpdate",
    "TaskCreate", "TaskRead", "TaskUpdate",
    "StudyPlanCreate", "StudyPlanRead", "StudyPlanUpdate",
    "StudyPlanItemCreate", "StudyPlanItemRead", "StudyPlanItemUpdate",
    "AcademicRiskCreate", "AcademicRiskRead", "AcademicRiskUpdate",
    "AchievementCreate", "AchievementRead", "AchievementUpdate",
    "StudentAchievementRead",
    "CharacterCreate", "CharacterRead", "CharacterUpdate",
    "StudentCharacterRead", "StudentCharacterUpdate",
    "StudentProgressRead", "StudentProgressUpdate",
    "NotificationCreate", "NotificationRead", "NotificationUpdate",
    "FaqCategoryCreate", "FaqCategoryRead", "FaqCategoryUpdate",
    "FaqCreate", "FaqRead", "FaqUpdate",
]
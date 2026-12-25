"""Protagonist personal profile shared across HUD, phone apps, forms, kiosk, and AI prompts."""
from .strings import tr
from dataclasses import dataclass


@dataclass(frozen=True)
class StudentProfile:
    name: str = tr('profile.name_01')
    gender: str = tr('profile.gender_01')
    student_id: str = tr('profile.student_id_01')
    id_code: str = tr('profile.id_code_01')  # Last digits of the ID card; made up like the rest.
    birthday_code: str = tr('profile.birthday_code_01')  # ROC calendar, YYYMMDD.
    department: str = tr('profile.department_01')
    department_full: str = tr('profile.department_full_01')
    grade: str = tr('profile.grade_01')
    email: str = tr('profile.email_01')
    school_name: str = tr('profile.school_name_01')
    school_address: str = tr('profile.school_address_01')
    dorm_area: str = "一二區"
    dorm_building: str = "禮齋"
    dorm_floor: str = tr('profile.dorm_floor_01')
    dorm_room: str = tr('profile.dorm_room_01')
    dorm_bed: str = tr('profile.dorm_bed_01')
    english_cert: str = tr('profile.english_cert_01')

    @property
    def birthday(self):
        code = self.birthday_code
        return tr('profile.birthday_01', year=int(code[:-4]), month=int(code[-4:-2]), day=int(code[-2:]))

    @property
    def department_grade(self):
        return tr('profile.format_01', department=(self.department), grade=(self.grade))

    @property
    def dorm_short(self):
        return tr('profile.dorm_short_01', dorm_building=(self.dorm_building), dorm_floor=(self.dorm_floor), dorm_room=(self.dorm_room))

    @property
    def dorm_full(self):
        return tr('profile.dorm_full_01', dorm_building=(self.dorm_building), dorm_floor=(self.dorm_floor), dorm_room=(self.dorm_room), dorm_bed=(self.dorm_bed))

    @property
    def shipping_address(self):
        return tr('profile.format_02', school_address=(self.school_address), school_name=(self.school_name), dorm_short=(self.dorm_short))

    @property
    def short_badge(self):
        return tr('profile.format_03', name=(self.name), department_grade=(self.department_grade))

    @property
    def summary_line(self):
        return tr('profile.summary_line_01', name=(self.name), gender=(self.gender), department_grade=(self.department_grade), student_id=(self.student_id))

    @property
    def email_sender(self):
        return tr('profile.format_04', name=(self.name), email=(self.email))

    def detail_lines(self):
        return (
            tr('profile.detail_lines_01', name=(self.name), gender=(self.gender)),
            tr('profile.detail_lines_02', student_id=(self.student_id)),
            tr('profile.detail_lines_08', id_code=(self.id_code)),
            tr('profile.detail_lines_09', birthday=(self.birthday)),
            tr('profile.detail_lines_03', department_grade=(self.department_grade)),
            tr('profile.detail_lines_04', email=(self.email)),
            tr('profile.detail_lines_05', english_cert=(self.english_cert)),
            tr('profile.detail_lines_06', school_address=(self.school_address)),
            tr('profile.detail_lines_07', dorm_full=(self.dorm_full)),
        )

    def detail_text(self):
        return tr('profile.detail_text_01').join(self.detail_lines())


PROTAGONIST = StudentProfile()

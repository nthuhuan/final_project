"""Protagonist personal profile shared across HUD, phone apps, forms, kiosk, and AI prompts."""
from dataclasses import dataclass


@dataclass(frozen=True)
class StudentProfile:
    name: str = "林程桓"
    gender: str = "男性"
    student_id: str = "191104029"
    department: str = "資工系"
    department_full: str = "資訊工程學系"
    grade: str = "一年級"
    email: str = "191104029@gapp.nthu.edu.tw"
    school_name: str = "國立清華大學"
    school_address: str = "300044 新竹市光復路二段101號"
    dorm_area: str = "一二區"
    dorm_building: str = "禮齋"
    dorm_floor: str = "一樓"
    dorm_room: str = "103"
    dorm_bed: str = "2"
    english_cert: str = "IELTS 6.5"

    @property
    def department_grade(self):
        return f"{self.department}{self.grade}"

    @property
    def dorm_short(self):
        return f"{self.dorm_building}{self.dorm_floor} {self.dorm_room} 室"

    @property
    def dorm_full(self):
        return f"{self.dorm_building}{self.dorm_floor} {self.dorm_room} 室 {self.dorm_bed} 床"

    @property
    def shipping_address(self):
        return f"{self.school_address} {self.school_name} {self.dorm_short}"

    @property
    def short_badge(self):
        return f"{self.name} · {self.department_grade}"

    @property
    def summary_line(self):
        return f"{self.name}（{self.gender}）· {self.department_grade} · 學號 {self.student_id}"

    @property
    def email_sender(self):
        return f"{self.name} <{self.email}>"

    def detail_lines(self):
        return (
            f"姓名：{self.name}（{self.gender}）",
            f"學號：{self.student_id}",
            f"系級：{self.department_grade}",
            f"校內信箱：{self.email}",
            f"英檢成績：{self.english_cert}",
            f"學校地址：{self.school_address}",
            f"宿舍住址：{self.dorm_full}",
        )

    def detail_text(self):
        return "\n".join(self.detail_lines())


PROTAGONIST = StudentProfile()

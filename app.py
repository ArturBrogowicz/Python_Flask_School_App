from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime, time, timedelta
from sqlalchemy import inspect
from flask import render_template, abort
from functools import wraps

#Dekorator do autoryzacji wykorzystywany w endpointach
EXPECTED_TOKEN = "Artur Brogowicz"

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if auth_header != EXPECTED_TOKEN:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated_function
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///szkola.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Definicja tabeli pomocniczej dla relacji wiele-do-wielu: Nauczyciel <-> Przedmiot
teacher_subject = db.Table('teacher_subject',
                db.Column('teacher_id', db.Integer, db.ForeignKey('nauczyciele.id_nauczyciela'),primary_key=True),
                db.Column('subject_id', db.Integer, db.ForeignKey('przedmioty.id'), primary_key=True)
                )


# Tabela Nauczyciele
class Teacher(db.Model):
    __tablename__ = 'nauczyciele'
    id_nauczyciela = db.Column(db.Integer, primary_key=True)
    imie = db.Column(db.String(50))
    nazwisko = db.Column(db.String(50))
    opis = db.Column(db.Text)
    ocena_nauczyciela = db.Column(db.Float)
    numer_telefonu = db.Column(db.String(20))
    stawka = db.Column(db.Integer)
    waluta = db.Column(db.String(10))
    email = db.Column(db.String(120), unique=True)
    # Relacja wiele-do-wielu z przedmiotami
    subjects = db.relationship('Subject', secondary=teacher_subject, backref=db.backref('teachers', lazy=True))
    # Nauczyciel ma przypisane lekcje
    lessons = db.relationship('Lesson', backref='teacher', lazy=True)
    # Nauczyciel ma kalendarz
    calendar = db.relationship('TeacherCalendar', backref='teacher', lazy=True)


# Tabela Studenci
class Student(db.Model):
    __tablename__ = 'studenci'
    id_studenta = db.Column(db.Integer, primary_key=True)
    imie = db.Column(db.String(50))
    nazwisko = db.Column(db.String(50))
    email = db.Column(db.String(120), unique=True)
    # Student ma przypisane lekcje
    lessons = db.relationship('Lesson', backref='student', lazy=True)


# Tabela Lekcje
class Lesson(db.Model):
    __tablename__ = 'lekcje'
    id_lekcji = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('nauczyciele.id_nauczyciela'))
    student_id = db.Column(db.Integer, db.ForeignKey('studenci.id_studenta'))
    subject_id = db.Column(db.Integer, db.ForeignKey('przedmioty.id'))
    data_lekcji = db.Column(db.Date)
    godzina_lekcji = db.Column(db.Time)  # nowe pole przechowujące godzinę rozpoczęcia lekcji
    subject = db.relationship('Subject', backref=db.backref('lessons', lazy=True))

# Tabela Kalendarz nauczycieli
class TeacherCalendar(db.Model):
    __tablename__ = 'kalendarz_nauczycieli'
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('nauczyciele.id_nauczyciela'))
    # Używamy typu Time dla reprezentacji godziny
    dostepny_od = db.Column(db.Time)
    dostepny_do = db.Column(db.Time)


# Tabela Lista przedmiotów
class Subject(db.Model):
    __tablename__ = 'przedmioty'
    id = db.Column(db.Integer, primary_key=True)
    nazwa_przedmiotu = db.Column(db.String(50))


# Funkcja inicjalizująca bazę danych i wypełniająca ją przykładowymi danymi
def init_db():
    db.drop_all()
    db.create_all()

    # Tworzymy przedmioty
    przedmioty_nazwy = ["matematyka", "fizyka", "chemia", "historia", "WoS", "biologia", "geografia"]
    subjects = {}
    for nazwa in przedmioty_nazwy:
        subj = Subject(nazwa_przedmiotu=nazwa)
        db.session.add(subj)
        subjects[nazwa] = subj

    # Tworzymy nauczycieli (5 nauczycieli) oraz przypisujemy im przedmioty
    t1 = Teacher(imie="Jan", nazwisko="Kowalski", opis="Doświadczony nauczyciel matematyki i fizyki",
                 ocena_nauczyciela=4.5, numer_telefonu="111222333", stawka=50, waluta="PLN",
                 email="jan.kowalski@example.com")
    t1.subjects = [subjects["matematyka"], subjects["fizyka"]]

    t2 = Teacher(imie="Anna", nazwisko="Nowak", opis="Specjalistka od chemii i historii",
                 ocena_nauczyciela=4.2, numer_telefonu="222333444", stawka=55, waluta="PLN",
                 email="anna.nowak@example.com")
    t2.subjects = [subjects["chemia"], subjects["historia"]]

    t3 = Teacher(imie="Piotr", nazwisko="Wiśniewski", opis="Lubi biologię i matematykę",
                 ocena_nauczyciela=4.7, numer_telefonu="333444555", stawka=60, waluta="PLN",
                 email="piotr.wisniewski@example.com")
    t3.subjects = [subjects["biologia"], subjects["matematyka"]]

    t4 = Teacher(imie="Katarzyna", nazwisko="Zielińska", opis="Nauczycielka fizyki i WoS",
                 ocena_nauczyciela=4.3, numer_telefonu="444555666", stawka=53, waluta="PLN",
                 email="katarzyna.zielinska@example.com")
    t4.subjects = [subjects["fizyka"], subjects["WoS"]]

    t5 = Teacher(imie="Marek", nazwisko="Lewandowski", opis="Ekspert od geografii i matematyki",
                 ocena_nauczyciela=4.6, numer_telefonu="555666777", stawka=58, waluta="PLN",
                 email="marek.lewandowski@example.com")
    t5.subjects = [subjects["geografia"], subjects["matematyka"]]

    db.session.add_all([t1, t2, t3, t4, t5])

    # Tworzymy studentów (3 studentów)
    s1 = Student(imie="Adam", nazwisko="Mickiewicz", email="adam.mickiewicz@example.com")
    s2 = Student(imie="Maria", nazwisko="Skłodowska", email="maria.sklodowska@example.com")
    s3 = Student(imie="Jacek", nazwisko="Młynarski", email="jacek.mlynarski@example.com")
    db.session.add_all([s1, s2, s3])

    # Tworzymy grafiki pracy (kalendarz nauczycieli)
    cal1 = TeacherCalendar(teacher=t1, dostepny_od=time(9, 0), dostepny_do=time(17, 0))
    cal2 = TeacherCalendar(teacher=t2, dostepny_od=time(8, 0), dostepny_do=time(13, 0))  # grafik weekendowy
    cal3 = TeacherCalendar(teacher=t3, dostepny_od=time(8, 0), dostepny_do=time(16, 0))
    cal4 = TeacherCalendar(teacher=t4, dostepny_od=time(14, 0), dostepny_do=time(20, 0))
    cal5 = TeacherCalendar(teacher=t5, dostepny_od=time(9, 0), dostepny_do=time(17, 0))
    db.session.add_all([cal1, cal2, cal3, cal4, cal5])

    # Tworzymy 15 umówionych lekcji.
    lessons = []
    # Lekcje z matematyki (7 lekcji)
    lessons.append(
        Lesson(teacher=t1, student=s1, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 7)))  # poniedziałek
    lessons.append(
        Lesson(teacher=t1, student=s1, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 8)))  # wtorek
    # Na środę – 3 lekcje dla t1 (spełniają F7 oraz F6)
    lessons.append(
        Lesson(teacher=t1, student=s2, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 9)))  # środa
    lessons.append(
        Lesson(teacher=t1, student=s1, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 9)))  # środa
    lessons.append(
        Lesson(teacher=t1, student=s2, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 9)))  # środa
    lessons.append(
        Lesson(teacher=t3, student=s1, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 10)))  # czwartek
    lessons.append(
        Lesson(teacher=t5, student=s1, subject=subjects["matematyka"], data_lekcji=date(2025, 4, 8)))  # wtorek

    # Pozostałe 8 lekcji (różne przedmioty)
    lessons.append(
        Lesson(teacher=t2, student=s3, subject=subjects["chemia"], data_lekcji=date(2025, 4, 12)))  # sobota (weekend)
    lessons.append(Lesson(teacher=t2, student=s3, subject=subjects["historia"],
                          data_lekcji=date(2025, 4, 13)))  # niedziela (weekend)
    lessons.append(
        Lesson(teacher=t4, student=s1, subject=subjects["fizyka"], data_lekcji=date(2025, 4, 14)))  # poniedziałek
    lessons.append(Lesson(teacher=t4, student=s2, subject=subjects["WoS"], data_lekcji=date(2025, 4, 15)))  # wtorek
    lessons.append(
        Lesson(teacher=t3, student=s1, subject=subjects["biologia"], data_lekcji=date(2025, 4, 17)))  # czwartek
    lessons.append(
        Lesson(teacher=t5, student=s2, subject=subjects["geografia"], data_lekcji=date(2025, 4, 17)))  # czwartek
    lessons.append(
        Lesson(teacher=t5, student=s1, subject=subjects["geografia"], data_lekcji=date(2025, 4, 21)))  # poniedziałek
    lessons.append(Lesson(teacher=t3, student=s2, subject=subjects["biologia"], data_lekcji=date(2025, 4, 8)))  # wtorek

    for lek in lessons:
        db.session.add(lek)

    db.session.commit()


# --- Funkcje zapytań ---

# F1. Liczba studentów, którzy mają lekcje w dni powszednie (poniedziałek-czwartek)
def f1_count_weekday_students():
    lessons = Lesson.query.all()
    weekday_student_ids = {lek.student_id for lek in lessons if lek.data_lekcji.weekday() in [0, 1, 2, 3]}
    return len(weekday_student_ids)


# F2. Liczba nauczycieli, którzy mają lekcje w weekend (piątek, sobota, niedziela: weekday 4,5,6)
def f2_count_weekend_teachers():
    lessons = Lesson.query.all()
    weekend_teacher_ids = {lek.teacher_id for lek in lessons if lek.data_lekcji.weekday() in [4, 5, 6]}
    return len(weekend_teacher_ids)


# F3. Student z największą liczbą umówionych lekcji
def f3_student_most_lessons():
    from sqlalchemy import func
    result = db.session.query(Student, func.count(Lesson.id_lekcji).label('lesson_count')) \
        .join(Lesson).group_by(Student.id_studenta).order_by(func.count(Lesson.id_lekcji).desc()).first()
    if result:
        student, count = result
        return student, count
    return None


# F4. Przedmiot najczęściej umawiany – nazwa i liczba lekcji
def f4_most_popular_subject():
    from sqlalchemy import func
    result = db.session.query(Subject.nazwa_przedmiotu, func.count(Lesson.id_lekcji).label('lesson_count')) \
        .join(Lesson, Lesson.subject_id == Subject.id) \
        .group_by(Subject.nazwa_przedmiotu).order_by(func.count(Lesson.id_lekcji).desc()).first()
    if result:
        nazwa, count = result
        return nazwa, count
    return None


# F5. Liczba lekcji z matematyki
def f5_math_lessons_count():
    from sqlalchemy import func
    count = db.session.query(func.count(Lesson.id_lekcji)) \
        .join(Subject, Lesson.subject_id == Subject.id) \
        .filter(Subject.nazwa_przedmiotu == "matematyka").scalar()
    return count


# F6. Liczba lekcji w środy (weekday==2)
def f6_wednesday_lessons_count():
    lessons = Lesson.query.all()
    return sum(1 for lek in lessons if lek.data_lekcji.weekday() == 2)


# F7. Lista lekcji dla danego nauczyciela w podanym dniu
def f7_lessons_for_teacher_on_day(teacher_id, lesson_day: date):
    return Lesson.query.filter_by(teacher_id=teacher_id, data_lekcji=lesson_day).all()


# --- Trasy dla wyświetlania danych ---

# --- Nowe endpointy ---

# 1. /teacher-list
@app.route("/teacher-list", methods=["GET"])
@require_auth
def teacher_list():
    teachers = Teacher.query.all()
    teacher_list = []
    for teacher in teachers:
        subjects = [subj.nazwa_przedmiotu for subj in teacher.subjects]
        teacher_list.append({
            "id_nauczyciela": teacher.id_nauczyciela,
            "imie": teacher.imie,
            "nazwisko": teacher.nazwisko,
            "przedmioty": subjects
        })
    return jsonify(teacher_list)

# 2. /teacher-details
@app.route("/teacher-details", methods=["GET"])
@require_auth
def teacher_details():
    teacher_id = request.args.get("id_nauczyciela")
    if not teacher_id:
        return jsonify({"error": "Brak id_nauczyciela w zapytaniu."}), 400
    teacher = Teacher.query.get(teacher_id)
    if not teacher:
        return jsonify({"error": "Nauczyciel nie istnieje."}), 404
    subjects = [subj.nazwa_przedmiotu for subj in teacher.subjects]
    calendar = [{
        "id": cal.id,
        "dostepny_od": cal.dostepny_od.strftime("%H:%M"),
        "dostepny_do": cal.dostepny_do.strftime("%H:%M")
    } for cal in teacher.calendar]
    teacher_data = {
        "id_nauczyciela": teacher.id_nauczyciela,
        "imie": teacher.imie,
        "nazwisko": teacher.nazwisko,
        "opis": teacher.opis,
        "ocena_nauczyciela": teacher.ocena_nauczyciela,
        "numer_telefonu": teacher.numer_telefonu,
        "stawka": teacher.stawka,
        "waluta": teacher.waluta,
        "email": teacher.email,
        "przedmioty": subjects,
        "kalendarz": calendar
    }
    return jsonify(teacher_data)

# 3. /book-lesson
@app.route("/book-lesson", methods=["POST"])
@require_auth
def book_lesson():
    data = request.get_json()
    # Oczekiwane dane: id_studenta, id_nauczyciela, termin (ISO datetime), nazwa_przedmiotu
    required = ["id_studenta", "id_nauczyciela", "termin", "nazwa_przedmiotu"]
    if not all(key in data for key in required):
        return jsonify({"error": "Brak wymaganych danych."}), 400
    try:
        id_studenta = int(data["id_studenta"])
        id_nauczyciela = int(data["id_nauczyciela"])
    except:
        return jsonify({"error": "Nieprawidłowy format id_studenta lub id_nauczyciela."}), 400

    try:
        termin = datetime.fromisoformat(data["termin"])
    except Exception as e:
        return jsonify({"error": "Nieprawidłowy format terminu. Użyj formatu ISO (np. 2025-04-09T10:00)."}), 400

    nazwa_przedmiotu = data["nazwa_przedmiotu"]

    teacher = Teacher.query.get(id_nauczyciela)
    if not teacher:
        return jsonify({"error": "Nauczyciel o podanym id nie istnieje."}), 404
    student = Student.query.get(id_studenta)
    if not student:
        return jsonify({"error": "Student o podanym id nie istnieje."}), 404

    # Sprawdzenie, czy nauczyciel prowadzi wskazany przedmiot
    subject = Subject.query.filter_by(nazwa_przedmiotu=nazwa_przedmiotu).first()
    if not subject or subject not in teacher.subjects:
        return jsonify({"error": "Nauczyciel nie prowadzi wskazanego przedmiotu."}), 400

    # Sprawdzenie kalendarza nauczyciela
    if not teacher.calendar:
        return jsonify({"error": "Brak kalendarza dla nauczyciela."}), 400
    teacher_cal = teacher.calendar[0]  # przyjmujemy pierwszy (główny) grafik

    lesson_start = termin.time()
    lesson_end = (datetime.combine(termin.date(), lesson_start) + timedelta(hours=1)).time()
    if lesson_start < teacher_cal.dostepny_od or lesson_end > teacher_cal.dostepny_do:
        return jsonify({"error": "Wybrany termin jest poza godzinami pracy nauczyciela."}), 400

    # Sprawdzenie, czy w danym terminie (data + godzina) nie ma już lekcji zarezerwowanej
    existing_lesson = Lesson.query.filter_by(
        teacher_id=id_nauczyciela,
        data_lekcji=termin.date(),
        godzina_lekcji=lesson_start
    ).first()
    if existing_lesson:
        return jsonify({"error": "Wskazany termin jest już zarezerwowany."}), 400

    new_lesson = Lesson(
        teacher=teacher,
        student=student,
        subject=subject,
        data_lekcji=termin.date(),
        godzina_lekcji=lesson_start
    )
    db.session.add(new_lesson)
    db.session.commit()
    return jsonify({"message": "Lekcja została pomyślnie zarezerwowana.", "lesson_id": new_lesson.id_lekcji})

# 4. /add-teacher
@app.route("/add-teacher", methods=["POST"])
@require_auth
def add_teacher():
    data = request.get_json()
    # Oczekiwane dane: imie, nazwisko, przedmioty, opis, ocena_nauczyciela, numer_telefonu, stawka, waluta, email, kalendarz
    required = ["imie", "nazwisko", "przedmioty", "opis", "ocena_nauczyciela", "numer_telefonu", "stawka", "waluta", "email", "kalendarz"]
    if not all(key in data for key in required):
        return jsonify({"error": "Brak wymaganych danych."}), 400
    try:
        teacher = Teacher(
            imie=data["imie"],
            nazwisko=data["nazwisko"],
            opis=data["opis"],
            ocena_nauczyciela=float(data["ocena_nauczyciela"]),
            numer_telefonu=data["numer_telefonu"],
            stawka=int(data["stawka"]),
            waluta=data["waluta"],
            email=data["email"]
        )
        # Dodanie przedmiotów
        subject_names = data["przedmioty"]
        for subj_name in subject_names:
            subj = Subject.query.filter_by(nazwa_przedmiotu=subj_name).first()
            if subj:
                teacher.subjects.append(subj)
        db.session.add(teacher)
        db.session.flush()  # żeby uzyskać id nauczyciela przed commit

        # Dodanie kalendarza – oczekujemy format: {"dostepny_od": "HH:MM", "dostepny_do": "HH:MM"}
        try:
            dostepny_od = datetime.strptime(data["kalendarz"]["dostepny_od"], "%H:%M").time()
            dostepny_do = datetime.strptime(data["kalendarz"]["dostepny_do"], "%H:%M").time()
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Nieprawidłowy format godzin w kalendarzu. Użyj formatu HH:MM."}), 400

        calendar = TeacherCalendar(
            teacher=teacher,
            dostepny_od=dostepny_od,
            dostepny_do=dostepny_do
        )
        db.session.add(calendar)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Wystąpił błąd podczas dodawania nauczyciela.", "details": str(e)}), 400

    return jsonify({"message": "Nauczyciel został dodany.", "id_nauczyciela": teacher.id_nauczyciela})

# 5. /get-lessons
@app.route("/get-lessons", methods=["GET"])
@require_auth
def get_lessons():
    id_studenta = request.args.get("id_studenta")
    data_pocz = request.args.get("data_poczatkowa")
    data_kon = request.args.get("data_koncowa")
    if not id_studenta or not data_pocz or not data_kon:
        return jsonify({"error": "Brak wymaganych parametrów."}), 400
    try:
        id_studenta = int(id_studenta)
        date_start = datetime.strptime(data_pocz, "%Y-%m-%d").date()
        date_end = datetime.strptime(data_kon, "%Y-%m-%d").date()
    except Exception as e:
        return jsonify({"error": "Nieprawidłowy format danych wejściowych."}), 400

    lessons = Lesson.query.filter(
        Lesson.student_id == id_studenta,
        Lesson.data_lekcji >= date_start,
        Lesson.data_lekcji <= date_end
    ).all()
    result = []
    for lek in lessons:
        teacher_obj = Teacher.query.get(lek.teacher_id)
        result.append({
            "data": lek.data_lekcji.isoformat(),
            "godzina": lek.godzina_lekcji.strftime("%H:%M") if lek.godzina_lekcji else None,
            "id_nauczyciela": teacher_obj.id_nauczyciela if teacher_obj else None,
            "imie_nauczyciela": teacher_obj.imie if teacher_obj else None,
            "nazwisko_nauczyciela": teacher_obj.nazwisko if teacher_obj else None,
            "przedmiot": lek.subject.nazwa_przedmiotu if lek.subject else None
        })
    return jsonify(result)

# Strona główna – rezultaty funkcji F1-F7
@app.route("/")
def index():
    f1 = f1_count_weekday_students()
    f2 = f2_count_weekend_teachers()

    result_f3 = f3_student_most_lessons()
    f3 = (f"Student: {result_f3[0].imie} {result_f3[0].nazwisko} {result_f3[0].email} (ID: {result_f3[0].id_studenta}) – liczba lekcji: {result_f3[1]}"
          if result_f3 else "Brak danych o studentach.")

    result_f4 = f4_most_popular_subject()
    f4 = (f"Przedmiot: {result_f4[0]} – liczba lekcji: {result_f4[1]}"
          if result_f4 else "Brak danych o przedmiotach.")

    f5 = f5_math_lessons_count()
    f6 = f6_wednesday_lessons_count()

    teacher = Teacher.query.filter_by(email="jan.kowalski@example.com").first()
    teacher_id = teacher.id_nauczyciela if teacher else None
    lesson_day = date(2025, 4, 9)
    lessons_for_teacher = f7_lessons_for_teacher_on_day(teacher_id, lesson_day) if teacher_id else []

    f7 = "<br>".join([
        f"Lekcja ID: {lek.id_lekcji} | Student: {Student.query.get(lek.student_id).imie} {Student.query.get(lek.student_id).nazwisko} | Przedmiot: {Subject.query.get(lek.subject_id).nazwa_przedmiotu}"
        for lek in lessons_for_teacher
    ]) or "Brak lekcji w wybranym dniu dla tego nauczyciela."

    return render_template("index.html", f1=f1, f2=f2, f3=f3, f4=f4, f5=f5, f6=f6,
                           f7=f7, teacher_id=teacher_id, lesson_day=lesson_day)


# Trasa wyświetlająca wszystkich nauczycieli
@app.route("/teachers")
def show_teachers():
    teachers = Teacher.query.all()
    return render_template("teachers.html", teachers=teachers)



# Trasa wyświetlająca wszystkich studentów
@app.route("/students")
def show_students():
    students = Student.query.all()
    return render_template("students.html", students=students)


# Trasa wyświetlająca wszystkie lekcje
@app.route("/lessons")
def show_lessons():
    lessons = Lesson.query.all()
    return render_template("lessons.html", lessons=lessons)



# Trasa wyświetlająca grafiki nauczycieli (kalendarze)
@app.route("/calendars")
def show_calendars():
    calendars = TeacherCalendar.query.all()
    return render_template("calendars.html", calendars=calendars)


# Trasa wyświetlająca przedmioty
@app.route("/subjects")
def show_subjects():
    subjects = Subject.query.all()
    return render_template("subjects.html", subjects=subjects)


@app.route("/debug")
def debug_tables():
    inspector = inspect(db.engine)
    result = inspector.get_table_names()
    return f"Obecne tabele w bazie: {result}"

@app.before_request
def initialize_database():
    init_db()

# --- Główna część aplikacji ---
if __name__ == '__main__':
    with app.app_context():
        initialize_database()
    app.run(debug=True, use_reloader=False)


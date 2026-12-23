CREATE TABLE Departments (
  dept_id INT PRIMARY KEY,
  dept_name VARCHAR2(80) NOT NULL
);

CREATE TABLE Programmes (
  prog_id INT PRIMARY KEY,
  prog_name VARCHAR2(60) NOT NULL,
  dept_id INT NOT NULL,
  FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
);

CREATE TABLE Students (
  reg_no VARCHAR2(15) PRIMARY KEY,
  student_name VARCHAR2(80) NOT NULL,
  dob DATE NOT NULL,
  email VARCHAR2(100) NOT NULL,
  admitted_on DATE NOT NULL,
  prog_id INT NOT NULL,
  FOREIGN KEY (prog_id) REFERENCES Programmes(prog_id)
);

CREATE TABLE Faculty (
  faculty_id INT PRIMARY KEY,
  faculty_name VARCHAR2(80) NOT NULL,
  dept_id INT NOT NULL,
  FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
);

CREATE TABLE Courses (
  course_id VARCHAR2(12) PRIMARY KEY,
  title VARCHAR2(80) NOT NULL,
  credits INT NOT NULL CHECK (credits > 0),
  dept_id INT NOT NULL,
  FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
);

CREATE TABLE Offerings (
  offering_id INT PRIMARY KEY,
  course_id VARCHAR2(12) NOT NULL,
  term_code VARCHAR2(12) NOT NULL,
  faculty_id INT NOT NULL,
  UNIQUE (course_id, term_code),
  FOREIGN KEY (course_id) REFERENCES Courses(course_id),
  FOREIGN KEY (faculty_id) REFERENCES Faculty(faculty_id)
);

CREATE TABLE Enrolments (
  enrol_id INT PRIMARY KEY,
  reg_no VARCHAR2(15) NOT NULL,
  offering_id INT NOT NULL,
  enrolled_on DATE NOT NULL,
  UNIQUE (reg_no, offering_id),
  FOREIGN KEY (reg_no) REFERENCES Students(reg_no),
  FOREIGN KEY (offering_id) REFERENCES Offerings(offering_id)
);

CREATE TABLE Attendance (
  enrol_id INT NOT NULL,
  session_no INT NOT NULL,
  class_date DATE NOT NULL,
  status CHAR(1) NOT NULL CHECK (status IN ('P','A')),
  PRIMARY KEY (enrol_id, session_no),
  FOREIGN KEY (enrol_id) REFERENCES Enrolments(enrol_id)
);

CREATE TABLE Exam_Results (
  enrol_id INT NOT NULL,
  exam_type VARCHAR2(20) NOT NULL,
  marks INT NOT NULL CHECK (marks BETWEEN 0 AND 100),
  PRIMARY KEY (enrol_id, exam_type),
  FOREIGN KEY (enrol_id) REFERENCES Enrolments(enrol_id)
);


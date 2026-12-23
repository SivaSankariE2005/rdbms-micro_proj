"""Single-user student desk, served only on localhost."""
import datetime as dt
import json, sqlite3, sys, getpass, re
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

root = Path(__file__).resolve().parent
oracle = '--oracle' in sys.argv
today = dt.date.today
if oracle:
    import oracledb
    user = input('Student schema username: ').strip()
    dsn = input('Host:port/service [localhost:1521/XEPDB1]: ').strip() or 'localhost:1521/XEPDB1'
    password = getpass.getpass('Oracle password: ')

def connect():
    if oracle:
        return oracledb.connect(user=user, password=password, dsn=dsn)
    db = sqlite3.connect(root/'demo.db')
    db.execute('PRAGMA foreign_keys=ON')
    if not db.execute("SELECT 1 FROM sqlite_master WHERE upper(name)='STUDENTS'").fetchone():
        script = '\n'.join((root/f).read_text() for f in ['schema.sql','sample.sql'])
        db.executescript('BEGIN;\n'+re.sub("DATE '", "'", script.replace('SYSDATE','CURRENT_DATE')))
    return db

def overview(c):
    def rows(sql):
        c.execute(sql)
        return [[str(v)[:10] if isinstance(v,dt.date) else v for v in row] for row in c]
    return dict(mode='Oracle' if oracle else 'SQLite demo',today=today(),
        programmes=rows('SELECT prog_id,prog_name FROM programmes ORDER BY prog_id'),
        students=rows("""SELECT s.reg_no,s.student_name,p.prog_name,s.email,s.admitted_on
            FROM students s JOIN programmes p ON p.prog_id=s.prog_id ORDER BY s.reg_no"""),
        courses=rows("""SELECT o.offering_id,c.title,o.term_code,f.faculty_name,c.credits,d.dept_name
            FROM offerings o JOIN courses c ON c.course_id=o.course_id
            JOIN faculty f ON f.faculty_id=o.faculty_id
            JOIN departments d ON d.dept_id=c.dept_id ORDER BY o.offering_id"""),
        enrolments=rows("""SELECT e.enrol_id,s.student_name,c.title,o.term_code,s.reg_no,
            e.enrolled_on FROM enrolments e JOIN students s ON s.reg_no=e.reg_no
            JOIN offerings o ON o.offering_id=e.offering_id
            JOIN courses c ON c.course_id=o.course_id ORDER BY e.enrol_id"""),
        attendance=rows("""SELECT e.enrol_id,a.session_no,a.class_date,a.status
            FROM attendance a JOIN enrolments e ON e.enrol_id=a.enrol_id
            ORDER BY a.class_date DESC,e.enrol_id"""),
        results=rows('SELECT enrol_id,exam_type,marks FROM exam_results ORDER BY enrol_id,exam_type'))

def change(c,d):
    def field(name,size=80):
        v=str(d.get(name,'')).strip()
        if not v or len(v)>size:
            raise ValueError('Check '+name)
        return v
    def date(name):
        v=dt.date.fromisoformat(field(name))
        if v>today():
            raise ValueError('Future dates are not allowed.')
        return dt.datetime.combine(v,dt.time()) if oracle else v.isoformat()
    action=field('action')
    if action in ('edit','remove'):
        reg=field('register',15)
        if action=='remove':
            c.execute('SELECT COUNT(*) FROM enrolments WHERE reg_no=:1',[reg])
            if c.fetchone()[0]:
                raise ValueError('This student has enrolments. Their academic history is protected.')
            c.execute('DELETE FROM students WHERE reg_no=:1',[reg])
        else:
            email=field('email',100)
            if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email):
                raise ValueError('Enter a valid email.')
            c.execute('UPDATE students SET student_name=:1,email=:2 WHERE reg_no=:3',
                      [field('name'),email,reg])
        if c.rowcount!=1:
            raise ValueError('Student no longer exists.')
        return 'Student removed' if action=='remove' else 'Student updated'
    if action=='students':
        dob,joined=date('birth'),date('admission')
        if dob>=joined or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',field('email',100)):
            raise ValueError('Check email and birth date.')
        c.execute("""INSERT INTO students
            (reg_no,student_name,dob,email,admitted_on,prog_id)
            VALUES (:1,:2,:3,:4,:5,:6)""",
            [field('register',15).upper(),field('name'),dob,field('email',100),joined,int(field('programme'))])
        return 'Student registered'
    if action=='enrolments':
        c.execute('SELECT admitted_on FROM students WHERE reg_no=:1',[field('student',15)])
        row=c.fetchone()
        if not row or str(date('enrolled'))[:10]<str(row[0])[:10]:
            raise ValueError('Enrolment cannot precede admission.')
        if oracle:
            c.execute('LOCK TABLE enrolments IN EXCLUSIVE MODE NOWAIT')
        c.execute('SELECT COALESCE(MAX(enrol_id),0)+1 FROM enrolments')
        eid=c.fetchone()[0]
        c.execute("""INSERT INTO enrolments(enrol_id,reg_no,offering_id,enrolled_on)
            VALUES(:1,:2,:3,:4)""",[eid,field('student',15),int(field('course')),date('enrolled')])
        return 'Enrolment saved'
    eid=int(field('enrolment'))
    if action=='attendance':
        session=int(field('session'))
        when=date('day')
        if session<1 or field('status') not in ('P','A'):
            raise ValueError('Check session and status.')
        c.execute('SELECT enrolled_on FROM enrolments WHERE enrol_id=:1',[eid])
        row=c.fetchone()
        if not row or str(when)[:10]<str(row[0])[:10]:
            raise ValueError('Check enrolment date.')
        c.execute("""INSERT INTO attendance(enrol_id,session_no,class_date,status)
            VALUES(:1,:2,:3,:4)""",[eid,session,when,field('status')])
        return 'Attendance saved'
    if action=='results':
        mark=int(field('marks'))
        if not 0<=mark<=100:
            raise ValueError('Marks must be between 0 and 100.')
        c.execute("""INSERT INTO exam_results(enrol_id,exam_type,marks)
            VALUES(:1,:2,:3)""",[eid,field('exam',20).upper(),mark])
        return 'Result saved'
    raise ValueError('Unknown action.')

class Desk(BaseHTTPRequestHandler):
    def send(self,data,code=200,kind='application/json'):
        body=data if isinstance(data,bytes) else json.dumps(data,default=str).encode()
        self.send_response(code)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') not in ('localhost:8080','127.0.0.1:8080'):
            return self.send_error(403)
        if self.path=='/' and self.command=='GET':
            return self.send((root/'index.html').read_bytes(),200,'text/html')
        if self.path!='/api':
            return self.send_error(404)
        db=None
        try:
            db=connect()
            c=db.cursor()
            if self.command=='POST':
                size=int(self.headers.get('Content-Length',0))
                if self.headers.get('Content-Type')!='application/json' or not 0<size<8192:
                    return self.send_error(400)
                if not oracle:
                    c.execute('BEGIN IMMEDIATE')
                msg=change(c,json.loads(self.rfile.read(size)))
                db.commit()
                data={'message':msg}
            else:
                data=overview(c)
        except ValueError as e:
            return self.send({'error':str(e)},400)
        except Exception as e:
            print(e)
            return self.send({'error':'Check for duplicate records or invalid IDs. See the server terminal for details.'},409)
        finally:
            if db:
                db.close()
        self.send(data)
    do_POST=do_GET

if __name__=='__main__':
    db=connect()
    print(overview(db.cursor())['mode'],'http://127.0.0.1:8080')
    db.close()
    server=HTTPServer(('127.0.0.1',8080),Desk)
    if '--open' in sys.argv:
        import webbrowser
        webbrowser.open('http://127.0.0.1:8080')
    server.serve_forever()

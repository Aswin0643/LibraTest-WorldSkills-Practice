from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Header
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
import sqlite3, hashlib, secrets, uuid, os, mimetypes

BASE=Path(__file__).resolve().parent.parent
DATA=BASE/'data'; UPLOADS=DATA/'uploads'; DATA.mkdir(exist_ok=True); UPLOADS.mkdir(exist_ok=True)
DB=DATA/'libratest.db'
app=FastAPI(title='LibraTest Library API',version='2.0.0',description='WorldSkills-style training system under test. See candidate_tasks/ for independent tasks.')

def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c

def init():
 c=conn(); c.executescript('''
 CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,password TEXT,role TEXT,active INTEGER DEFAULT 1);
 CREATE TABLE IF NOT EXISTS books(id INTEGER PRIMARY KEY,title TEXT,author TEXT,isbn TEXT UNIQUE,copies INTEGER,available INTEGER,cover TEXT);
 CREATE TABLE IF NOT EXISTS loans(id INTEGER PRIMARY KEY,book_id INTEGER,user_id INTEGER,status TEXT,issued_at TEXT DEFAULT CURRENT_TIMESTAMP,due_at TEXT,returned_at TEXT,FOREIGN KEY(book_id) REFERENCES books(id),FOREIGN KEY(user_id) REFERENCES users(id));
 CREATE TABLE IF NOT EXISTS reservations(id INTEGER PRIMARY KEY,book_id INTEGER,user_id INTEGER,status TEXT DEFAULT 'ACTIVE',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 ''')
 if not c.execute('SELECT 1 FROM users LIMIT 1').fetchone():
  c.execute('INSERT INTO users(email,password,role) VALUES(?,?,?)',('admin@libratest.local',hashlib.sha256(b'Admin@123').hexdigest(),'ADMIN'))
  c.execute('INSERT INTO users(email,password,role) VALUES(?,?,?)',('member@libratest.local',hashlib.sha256(b'Member@123').hexdigest(),'MEMBER'))
 if not c.execute('SELECT 1 FROM books LIMIT 1').fetchone():
  for x in [('Clean Code','Robert C. Martin','9780132350884',5),('Python Crash Course','Eric Matthes','9781593279288',4),('The Pragmatic Programmer','David Thomas','9780135957059',3),('Designing Data-Intensive Applications','Martin Kleppmann','9781449373320',2),('Learning SQL','Alan Beaulieu','9781492057611',6)]: c.execute('INSERT INTO books(title,author,isbn,copies,available) VALUES(?,?,?,?,?)',(*x,x[3]))
 c.commit(); c.close()
init()
class Login(BaseModel): email:str; password:str
class BookIn(BaseModel): title:str=Field(min_length=2,max_length=160); author:str=Field(min_length=2,max_length=120); isbn:str=Field(min_length=10,max_length=20); copies:int=Field(ge=0,le=500)
class BookPatch(BaseModel): title:str|None=None; author:str|None=None; copies:int|None=Field(default=None,ge=0,le=500)
class MemberIn(BaseModel): email:str; password:str=Field(min_length=8)

def auth(authorization:str|None=Header(default=None)):
 if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401,'Bearer token required')
 token=authorization[7:]
 if token not in TOKENS: raise HTTPException(401,'Invalid or expired token')
 c=conn(); u=c.execute('SELECT * FROM users WHERE id=?',(TOKENS[token],)).fetchone(); c.close()
 if not u or not u['active']: raise HTTPException(403,'Account disabled')
 return dict(u)
TOKENS={}
def admin(user=Depends(auth)):
 if user['role']!='ADMIN': raise HTTPException(403,'Administrator role required')
 return user
@app.get('/health')
def health(): return {'status':'UP','service':'LibraTest','version':'2.0.0'}
@app.post('/api/auth/login')
def login(body:Login):
 c=conn(); u=c.execute('SELECT * FROM users WHERE email=?',(body.email.lower(),)).fetchone(); c.close()
 if not u or u['password']!=hashlib.sha256(body.password.encode()).hexdigest(): raise HTTPException(401,'Invalid email or password')
 if not u['active']: raise HTTPException(403,'Account disabled')
 t=secrets.token_urlsafe(32); TOKENS[t]=u['id']; return {'message':'Login successful','access_token':t,'token_type':'bearer','user':{'id':u['id'],'email':u['email'],'role':u['role']}}
@app.get('/api/auth/me')
def me(user=Depends(auth)): return {'id':user['id'],'email':user['email'],'role':user['role']}
@app.post('/api/members',status_code=201)
def create_member(body:MemberIn):
 c=conn()
 try: cur=c.execute('INSERT INTO users(email,password,role) VALUES(?,?,?)',(body.email.lower(),hashlib.sha256(body.password.encode()).hexdigest(),'MEMBER')); c.commit(); return {'message':'Member created','id':cur.lastrowid,'email':body.email.lower()}
 except sqlite3.IntegrityError: raise HTTPException(409,'Email already registered')
 finally:c.close()
@app.get('/api/members')
def members(user=Depends(admin)):
 c=conn(); rows=c.execute("SELECT id,email,role,active FROM users ORDER BY id").fetchall(); c.close(); return {'total':len(rows),'data':[dict(r) for r in rows]}
@app.get('/api/books')
def list_books(q:str|None=None,available:bool|None=None,skip:int=0,limit:int=50):
 if skip<0 or limit<1 or limit>100: raise HTTPException(422,'Invalid pagination')
 sql='SELECT * FROM books WHERE 1=1'; args=[]
 if q: sql+=' AND (lower(title) LIKE ? OR lower(author) LIKE ? OR isbn LIKE ?)'; args += [f'%{q.lower()}%']*2+[f'%{q}%']
 if available is True: sql+=' AND available>0'
 if available is False: sql+=' AND available=0'
 c=conn(); rows=c.execute(sql+' ORDER BY id LIMIT ? OFFSET ?',(*args,limit,skip)).fetchall(); total=c.execute('SELECT COUNT(*) n FROM books').fetchone()['n']; c.close()
 return {'total':total,'count':len(rows),'data':[dict(r) for r in rows]}
@app.post('/api/books',status_code=201)
def add_book(body:BookIn,user=Depends(admin)):
 c=conn()
 try: cur=c.execute('INSERT INTO books(title,author,isbn,copies,available) VALUES(?,?,?,?,?)',(body.title,body.author,body.isbn,body.copies,body.copies)); c.commit(); row=c.execute('SELECT * FROM books WHERE id=?',(cur.lastrowid,)).fetchone(); return dict(row)
 except sqlite3.IntegrityError: raise HTTPException(409,'ISBN already exists')
 finally:c.close()
@app.get('/api/books/{book_id}')
def get_book(book_id:int):
 c=conn(); r=c.execute('SELECT * FROM books WHERE id=?',(book_id,)).fetchone(); c.close()
 if not r: raise HTTPException(404,'Book not found')
 return dict(r)
@app.patch('/api/books/{book_id}')
def update_book(book_id:int,body:BookPatch,user=Depends(admin)):
 c=conn(); r=c.execute('SELECT * FROM books WHERE id=?',(book_id,)).fetchone()
 if not r:c.close(); raise HTTPException(404,'Book not found')
 d=body.model_dump(exclude_unset=True)
 if 'copies' in d: d['available']=max(0,d['copies']-(r['copies']-r['available']))
 for k,v in d.items(): c.execute(f'UPDATE books SET {k}=? WHERE id=?',(v,book_id))
 c.commit(); r=c.execute('SELECT * FROM books WHERE id=?',(book_id,)).fetchone(); c.close(); return dict(r)
@app.delete('/api/books/{book_id}')
def delete_book(book_id:int,user=Depends(admin)):
 c=conn(); r=c.execute('SELECT * FROM books WHERE id=?',(book_id,)).fetchone()
 if not r:c.close(); raise HTTPException(404,'Book not found')
 if c.execute("SELECT 1 FROM loans WHERE book_id=? AND status='ISSUED'",(book_id,)).fetchone(): c.close(); raise HTTPException(409,'Book has an active loan')
 c.execute('DELETE FROM books WHERE id=?',(book_id,)); c.commit(); c.close(); return {'message':'Book deleted','id':book_id}
@app.post('/api/books/{book_id}/issue')
def issue(book_id:int,user=Depends(auth)):
 c=conn(); b=c.execute('SELECT * FROM books WHERE id=?',(book_id,)).fetchone()
 if not b:c.close(); raise HTTPException(404,'Book not found')
 if b['available']<1:c.close(); raise HTTPException(409,'No available copies')
 active=c.execute("SELECT 1 FROM loans WHERE book_id=? AND user_id=? AND status='ISSUED'",(book_id,user['id'])).fetchone()
 if active:c.close(); raise HTTPException(409,'You already have this book issued')
 c.execute('UPDATE books SET available=available-1 WHERE id=?',(book_id,)); cur=c.execute("INSERT INTO loans(book_id,user_id,status,due_at) VALUES(?,?,'ISSUED',datetime('now','+14 days'))",(book_id,user['id'])); c.commit(); row=c.execute('SELECT * FROM loans WHERE id=?',(cur.lastrowid,)).fetchone(); c.close(); return {'message':'Book issued','loan':dict(row)}
@app.post('/api/loans/{loan_id}/return')
def return_book(loan_id:int,user=Depends(auth)):
 c=conn(); l=c.execute('SELECT * FROM loans WHERE id=?',(loan_id,)).fetchone()
 if not l:c.close(); raise HTTPException(404,'Loan not found')
 if l['user_id']!=user['id'] and user['role']!='ADMIN':c.close(); raise HTTPException(403,'Not your loan')
 if l['status']!='ISSUED':c.close(); raise HTTPException(409,'Loan is already returned')
 c.execute("UPDATE loans SET status='RETURNED',returned_at=CURRENT_TIMESTAMP WHERE id=?",(loan_id,)); c.execute('UPDATE books SET available=available+1 WHERE id=?',(l['book_id'],)); c.commit(); c.close(); return {'message':'Book returned','loan_id':loan_id}
@app.get('/api/loans')
def loans(user=Depends(auth)):
 c=conn(); rows=c.execute('SELECT l.*,b.title,u.email FROM loans l JOIN books b ON b.id=l.book_id JOIN users u ON u.id=l.user_id WHERE (?=1 OR l.user_id=?) ORDER BY l.id DESC',(1 if user['role']=='ADMIN' else 0,user['id'])).fetchall(); c.close(); return {'total':len(rows),'data':[dict(r) for r in rows]}
@app.post('/api/books/{book_id}/reserve',status_code=201)
def reserve(book_id:int,user=Depends(auth)):
 c=conn(); b=c.execute('SELECT id FROM books WHERE id=?',(book_id,)).fetchone()
 if not b:c.close(); raise HTTPException(404,'Book not found')
 cur=c.execute("INSERT INTO reservations(book_id,user_id,status) VALUES(?,?,'ACTIVE')",(book_id,user['id'])); c.commit(); r=c.execute('SELECT * FROM reservations WHERE id=?',(cur.lastrowid,)).fetchone(); c.close(); return dict(r)
@app.post('/api/files/upload')
async def upload(file:UploadFile=File(...),user=Depends(auth)):
 ext=Path(file.filename or '').suffix.lower()
 if ext not in ['.png','.jpg','.jpeg','.pdf']: raise HTTPException(415,'Only PNG, JPG and PDF files are supported')
 content=await file.read()
 if len(content)>5*1024*1024: raise HTTPException(413,'Maximum file size is 5 MB')
 fid=uuid.uuid4().hex; dest=UPLOADS/f'{fid}{ext}'; dest.write_bytes(content)
 return {'message':'Upload successful','file_id':fid,'filename':Path(file.filename).name,'size':len(content),'content_type':file.content_type}
@app.get('/api/files/{file_id}/download')
def download(file_id:str,user=Depends(auth)):
 matches=list(UPLOADS.glob(file_id+'.*'))
 if not matches: raise HTTPException(404,'File not found')
 return FileResponse(matches[0],filename='download'+matches[0].suffix)
app.mount('/',StaticFiles(directory=str(BASE/'app'/'static'),html=True),name='web')

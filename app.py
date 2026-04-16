from flask import Flask, render_template, request, redirect, url_for, session, flash
import csv
import os
from datetime import datetime
from send_email import send_notification_email

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# File paths
BOOKS_CSV = 'books.csv'
WAITLIST_CSV = 'waitlist.csv'

# Admin credentials (in production, use database)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

def read_books():
    """Read books from CSV file"""
    books = []
    try:
        with open(BOOKS_CSV, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                books.append(row)
    except FileNotFoundError:
        pass
    return books

def write_books(books):
    """Write books to CSV file"""
    if books:
        fieldnames = ['book_id', 'title', 'author', 'total_copies', 'available_copies', 'category', 'request_count']

        # Filter out unexpected keys
        filtered_books = [
            {k: v for k, v in book.items() if k in fieldnames}
            for book in books
        ]

        with open(BOOKS_CSV, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(filtered_books)

def read_waitlist():
    """Read waitlist from CSV file"""
    waitlist = []
    try:
        with open(WAITLIST_CSV, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                waitlist.append(row)
    except FileNotFoundError:
        pass
    return waitlist

def write_waitlist(waitlist):
    """Write waitlist to CSV file"""
    with open(WAITLIST_CSV, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=['book_id', 'email', 'timestamp', 'book_title', 'book_author'])
        writer.writeheader()
        writer.writerows(waitlist)

def add_to_waitlist(book_id, email, book_title, book_author):
    """Add user to waitlist"""
    waitlist = read_waitlist()
    waitlist.append({
        'book_id': book_id,
        'email': email,
        'timestamp': datetime.now().isoformat(),
        'book_title': book_title,
        'book_author': book_author
    })
    write_waitlist(waitlist)

def get_next_in_waitlist(book_id):
    """Get next person in waitlist for a book"""
    waitlist = read_waitlist()
    for entry in waitlist:
        if entry['book_id'] == book_id:
            return entry
    return None

def remove_from_waitlist(book_id, email):
    """Remove specific entry from waitlist"""
    waitlist = read_waitlist()
    waitlist = [entry for entry in waitlist if not (entry['book_id'] == book_id and entry['email'] == email)]
    write_waitlist(waitlist)

def get_recommendations(book_id, limit=3):
    """Get alternative book recommendations based on category and availability"""
    all_books = read_books()
    current_book = next((b for b in all_books if b['book_id'] == book_id), None)
    if not current_book:
        return []
    
    recommendations = [
        b for b in all_books 
        if b['category'] == current_book['category'] 
        and b['book_id'] != book_id 
        and int(b['available_copies']) > 0
    ]
    # Sort by popularity (request_count)
    recommendations.sort(key=lambda x: int(x.get('request_count', 0)), reverse=True)
    return recommendations[:limit]

@app.route('/')
def index():
    books = read_books()
    return render_template('index.html', books=books)

@app.route('/request-book', methods=['POST'])
def request_book():
    book_id = request.form['book_id']
    email = request.form['email']
    
    books = read_books()
    book = next((b for b in books if b['book_id'] == book_id), None)
    
    if not book:
        flash('Book not found!', 'error')
        return redirect(url_for('index'))
    
    # Increment request count for research analytics
    book['request_count'] = str(int(book.get('request_count', 0)) + 1)
    write_books(books)
    
    if int(book['available_copies']) > 0:
        # Book is available, reserve it
        book['available_copies'] = str(int(book['available_copies']) - 1)
        write_books(books)
        return render_template('available.html', book=book, email=email)
    else:
        # Book is not available, show recommendations
        recommendations = get_recommendations(book_id)
        return render_template('waitlist.html', book=book, email=email, recommendations=recommendations)

@app.route('/join-waitlist', methods=['POST'])
def join_waitlist():
    book_id = request.form['book_id']
    email = request.form['email']
    book_title = request.form['book_title']
    book_author = request.form['book_author']
    
    add_to_waitlist(book_id, email, book_title, book_author)
    
    return render_template('waitlist_confirmation.html', 
                         book_title=book_title, 
                         book_author=book_author, 
                         email=email)

@app.route('/return-book')
def return_book():
    return render_template('return_book.html')

@app.route('/process-return', methods=['POST'])
def process_return():
    book_id = request.form['book_id']
    
    books = read_books()
    book = next((b for b in books if b['book_id'] == book_id), None)
    
    if not book:
        flash('Book ID not found!', 'error')
        return redirect(url_for('return_book'))
    
    # Mark book as available (increment copies)
    book['available_copies'] = str(int(book['available_copies']) + 1)
    write_books(books)
    
    # Check if anyone is waiting for this book
    next_person = get_next_in_waitlist(book_id)
    email_sent = False
    
    if next_person:
        # Send notification email
        try:
            send_notification_email(
                next_person['email'], 
                next_person['book_title'], 
                next_person['book_author']
            )
            # Remove from waitlist
            remove_from_waitlist(book_id, next_person['email'])
            # Reserve the book for the notified person (decrement copies)
            book['available_copies'] = str(int(book['available_copies']) - 1)
            write_books(books)
            email_sent = True
        except Exception as e:
            flash(f'Book returned but email notification failed: {str(e)}', 'warning')
    
    return render_template('return_success.html', 
                         book=book, 
                         next_person=next_person, 
                         email_sent=email_sent,
                         return_time=datetime.now().strftime("%B %d, %Y, %I:%M:%S %p")
                         )

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_inventory'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin/inventory')
def admin_inventory():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    
    books = read_books()
    return render_template('admin_inventory.html', books=books)

@app.route('/admin/waitlist')
def admin_waitlist():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    
    waitlist = read_waitlist()
    return render_template('admin_waitlist.html', waitlist=waitlist)

if __name__ == '__main__':
    app.run(debug=True)
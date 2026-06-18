from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'chiave_segreta_super_sicura'  # Sostituisci con una stringa casuale in produzione

DB_NAME = "mamma_ho_fame.db"

# Password di accesso per l'area amministratore
PASSWORD_ADMIN = "mammahofame2026"

def init_db():
    """Crea la tabella se non esiste e inserisce il menù reale iniziale"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS piatti (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            ingredienti TEXT,
            prezzo REAL NOT NULL,
            categoria TEXT NOT NULL,
            disponible INTEGER DEFAULT 1
        )
    ''')
    
    # Controlliamo se la tabella è vuota. Se è vuota, carichiamo il menu iniziale di Luca.
    cursor.execute("SELECT COUNT(*) FROM piatti")
    count = cursor.fetchone()[0]
    
    if count == 0:
        menu_reale = [
            # === 1. BURGER ===
            ("MAMMA ROSA", "Hamburger* 200g, cheddar, insalata, pomodoro", 6.00, "Burger"),
            ("MAMMA ANGELA", "Petto di pollo impanato, stracciatella, insalata, salsa cesar, bacon", 8.00, "Burger"),
            ("TARANTARSIA", "Hamburger di salsiccia, friggitelli fritti, caciocavallo, cipolla piastrata e maionese al pepe nero", 7.00, "Burger"),
            ("MAMMA CHE CRISPY", "Hamburger* di scottona 200g, cheddar, bacon, salsa burger, insalata, pomodoro", 8.00, "Burger"),
            ("CROCCANTE", "Hamburger* 200g, crema cacio e pepe, patatine chips, cipolla, bacon, insalata, pomodoro", 10.00, "Burger"),
            ("BIG CALABRIA", "Hamburger* di scottona 200g, carne di salsiccia 200g, caciocavallo, cheddar, cipolla, bacon, patatine", 13.00, "Burger"),
            ("SMASH BURGER", "Doppio hamburger* da 100g, insalata, salsa burger, bacon", 8.00, "Burger"),
            ("PULLED PORK", "Pulled pork, caciocavallo, cipolla, crema e granella di pistacchio", 10.00, "Burger"),
            ("SPICY BY THE TIME", "Hamburger* di scottona 200g, cheddar, mix di bacon, cipolla e peperoncino, maio al pepe nero", 8.00, "Burger"),
            ("CHEESE", "Smash* e formaggio fuso, insalata caciocavallo filante con corn flakes e maionese al pomodoro tipica giapponese", 8.50, "Burger"),

            # === 2. PIADINE ===
            ("BOMBA", "Pulled pork, hamburger*, insalata, caciocavallo, patatine* fritte, bacon", 12.00, "Piadine"),
            ("KEBAB", "Kebab, salsa yogurt, insalata, cipolla, pomodoro, piccante", 6.00, "Piadine"),
            ("MILANO", "Straccetti di pollo impanati, salsa cesar, bacon, insalata, caciocavallo, maionese", 8.00, "Piadine"),

            # === 3. BAO ===
            ("BAO 101", "Bao, insalata, salsa chili, straccetti di pollo panati nel panko (impanatura tipica giapponese)", 4.00, "Bao"),
            ("BAO 102", "Bao, pulled pork, caciocavallo, crema di pistacchio", 4.00, "Bao"),

            # === 4. SPECIAL ===
            ("CALABROSMASH", "Smash*, caciocavallo, bacon, cipolla caramellata, maionese alla 'nduja", 9.00, "Special"),
            ("PANINI CINESI", "3 panini cinesi con una salsa a scelta tra latte condensato, Nutella, pistacchio", 2.50, "Special"),

            # === 5. TRIS DI POLPETTE E TAGLIERI ===
            ("TRIS DI POLPETTE", "Polpette di vitello, maiale, melanzane e pollo", 5.00, "Tris di polpette e taglieri"),
            ("TAGLIERE PICCOLO", "Salumi e formaggio", 15.00, "Tris di polpette e taglieri"),
            ("TAGLIERE MEDIO", "Salumi e formaggio", 22.00, "Tris di polpette e taglieri"),
            ("TAGLIERE GRANDE", "Salumi, formaggio e fritti", 28.00, "Tris di polpette e taglieri"),

            # === 6. DOLCI ===
            ("YOGURT (Gusto Piccolo)", "Vari gusti (compreso di due gusti a scelta e granella, dalla 3° salsa +0,50€)", 2.50, "Dolci"),
            ("YOGURT (Gusto Medio)", "Vari gusti (compreso di due gusti a scelta e granella, dalla 3° salsa +0,50€)", 3.00, "Dolci"),
            ("YOGURT (Gusto Grande)", "Vari gusti (compreso di due gusti a scelta e granella, dalla 3° salsa +0,50€)", 5.00, "Dolci"),
            ("CREPES", "Vari gusti (compreso di due gusti a scelta e granella, dalla 3° salsa +0,50€)", 3.50, "Dolci"),
            ("PANCAKE", "Vari gusti (compreso di due gusti a scelta e granella, dalla 3° salsa +0,50€)", 3.50, "Dolci"),
            ("BUBBLE WAFFLE", "Vari gusti (compreso di due gusti a scelta e granella, dalla 3° salsa +0,50€)", 3.50, "Dolci"),

            # === 7. FRIGGITORIA ===
            ("PATATINE FRITTE (Piccole)", "Salse a scelta: 0,20€ la prima in omaggio", 2.50, "Friggitoria"),
            ("PATATINE FRITTE (Medie)", "Salse a scelta: 0,20€ la prima in omaggio", 3.00, "Friggitoria"),
            ("PATATINE FRITTE (Grandi)", "Salse a scelta: 0,20€ la prima in omaggio", 4.00, "Friggitoria"),
            ("PATATINE E POLPETTE", "Salse a scelta: 0,20€ la prima in omaggio", 4.00, "Friggitoria"),
            ("DIPPERS Cheddar e Bacon", "Patatone con buccia", 4.00, "Friggitoria"),
            ("DIPPERS Cacio e Pepe", "Patatone con buccia", 4.00, "Friggitoria"),
            ("DIPPERS Pistacchio e Mortadella", "Patatone con buccia, crema di pistacchio", 4.50, "Friggitoria"),
            ("ALETTE DI POLLO (6PZ)", "Croccanti ed extra saporite", 4.00, "Friggitoria"),
            ("BOX FRITTO*", "Misto fritti dello chef", 5.00, "Friggitoria"),
            ("BANDIDOS* (10PZ)", "Straccetti di pollo speziati e fritti", 5.00, "Friggitoria"),
            ("CHICKEN NUGGETS* (10PZ)", "Bocconcini di pollo fritti", 5.00, "Friggitoria"),
            ("RUSTICI MIGNON*", "Prezzo al pezzo", 0.50, "Friggitoria"),

            # === 8. BEVERAGE ===
            ("Acqua 50cl", "Naturale o Frizzante", 1.00, "Bevande"),
            ("Coca Cola 33cl", "In lattina", 2.00, "Bevande"),
            ("Fanta 33cl", "In lattina", 2.00, "Bevande"),
            ("Estathe Pesca 33cl", "In lattina", 2.00, "Bevande"),
            ("Estathe Limone 33cl", "In lattina", 2.00, "Bevande"),
            ("Estathe Pesca Brik", "In brik con cannuccia", 1.50, "Bevande"),
            ("Estathe Limone Brik", "In brik con cannuccia", 1.50, "Bevande"),
            ("Redbull", "Energy drink", 2.50, "Bevande"),
            ("Heineken 33cl", "Birra in bottiglia", 2.50, "Bevande"),
            ("Tuborg 33cl", "Birra in bottiglia", 2.00, "Bevande"),
            ("Corona 33cl", "Birra in bottiglia", 3.00, "Bevande")
        ]
        cursor.executemany("INSERT INTO piatti (nome, ingredienti, prezzo, categoria) VALUES (?, ?, ?, ?)", menu_reale)
        conn.commit()
    
    conn.close()

# Funzione per ottenere la connessione al database
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Permette di accedere alle colonne per nome
    return conn

# Funzione per caricare il menù diviso per categorie leggendo dal DB
def carica_menu_dal_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Ordine delle categorie stabilito in precedenza
    ordine_categorie = [
        "Burger", "Piadine", "Bao", "Special", 
        "Tris di polpette e taglieri", "Dolci", "Friggitoria", "Bevande"
    ]
    
    menu = {cat: [] for cat in ordine_categorie}
    
    # Selezioniamo solo i piatti disponibili per il cliente
    cursor.execute("SELECT * FROM piatti WHERE disponibile = 1")
    piatti = cursor.fetchall()
    
    # Rielaboriamo le righe prelevate
    for row in piatti:
        categoria = row['categoria']
        if categoria in menu:
            menu[categoria].append(dict(row))
            
    conn.close()
    return menu

# ==========================================
# ROTTE PUBBLICHE                          
# ==========================================

@app.route('/')
def mostra_menu():
    menu_completo = carica_menu_dal_db()
    return render_template('menu_v2.html', menu=menu_completo)

# ==========================================
# GESTIONE AREA ADMIN                      
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password_inserita = request.form['password']
        if password_inserita == PASSWORD_ADMIN:
            session['admin_logged_in'] = True
            flash('Accesso effettuato con successo!', 'success')
            return redirect(url_for('pannello_admin'))
        else:
            flash('Password errata, riprova.', 'danger')
            
    return render_template('admin_login.html')

@app.route('/admin')
def pannello_admin():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    
    # Per l'admin peschiamo tutto (anche non disponibile) per poterlo gestire
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM piatti")
    tutti_i_piatti = cursor.fetchall()
    conn.close()
    
    menu_admin = {
        "Burger": [], "Piadine": [], "Bao": [], "Special": [], 
        "Tris di polpette e taglieri": [], "Dolci": [], "Friggitoria": [], "Bevande": []
    }
    
    for row in tutti_i_piatti:
        cat = row['categoria']
        if cat in menu_admin:
            menu_admin[cat].append(dict(row))
            
    return render_template('admin_pannello.html', menu=menu_admin)

@app.route('/admin/aggiungi', methods=['POST'])
def aggiungi_piatto():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    
    categoria = request.form['categoria']
    nome = request.form['nome']
    prezzo = float(request.form['prezzo'])
    ingredienti = request.form['ingredienti']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO piatti (categoria, nome, prezzo, ingredienti) VALUES (?, ?, ?, ?)",
        (categoria, nome, prezzo, ingredienti)
    )
    conn.commit()
    conn.close()
    
    flash('Piatto aggiunto con successo al menù!', 'success')
    return redirect(url_for('pannello_admin'))

@app.route('/admin/elimina/<int:piatto_id>', methods=['POST'])
def elimina_piatto(piatto_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM piatti WHERE id = ?", (piatto_id,))
    conn.commit()
    conn.close()
    
    flash('Piatto rimosso dal menù.', 'info')
    return redirect(url_for('pannello_admin'))

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash('Disconnessione effettuata.', 'info')
    return redirect(url_for('login'))

# Inizializziamo il database all'avvio dell'app
init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
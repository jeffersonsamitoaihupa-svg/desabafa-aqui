# DESABAFA AQUI - VERSAO FINAL ROSA - 25 COISAS
import sqlite3, hashlib, os, re
from flask import Flask, request, redirect, session, g, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "desabafa-aqui-secreto-2026"
app.config['UPLOAD_FOLDER'] = 'static/fotos'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
DB = "desabafa.db"
CEO_NOME = "Jeff Aihupa"
NOMES_PROIBIDOS = ["jeff", "ceo", "admin", "administrador", "desabafa"]
PALAVROES = ["merda", "caralho", "porra", "foda"]

FRASES_DIA = [
    "Hoje, respira. Amanhã é um novo dia. 💗",
    "Você importa. Você não está sozinho. 💗",
    "Desabafar é coragem, não fraqueza. 💗",
    "Um dia de cada vez. Tu consegues. 💗",
    "O que sentes é válido. 💗",
]

def db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(e):
    d = g.pop('db', None)
    if d: d.close()

def init_db():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS usuarios(nome TEXT PRIMARY KEY, senha TEXT, genero TEXT, telefone TEXT UNIQUE, foto TEXT, data TEXT DEFAULT CURRENT_TIMESTAMP)")
    c.execute("CREATE TABLE IF NOT EXISTS desabafos(id INTEGER PRIMARY KEY AUTOINCREMENT, autor TEXT, texto TEXT, categoria TEXT, anonimo INTEGER DEFAULT 0, data TEXT DEFAULT CURRENT_TIMESTAMP)")
    c.execute("CREATE TABLE IF NOT EXISTS reacoes(id INTEGER PRIMARY KEY AUTOINCREMENT, desabafo_id INTEGER, usuario TEXT, tipo TEXT, UNIQUE(desabafo_id, usuario))")
    c.execute("CREATE TABLE IF NOT EXISTS mensagens(id INTEGER PRIMARY KEY AUTOINCREMENT, de TEXT, para TEXT, texto TEXT, lida INTEGER DEFAULT 0, data TEXT DEFAULT CURRENT_TIMESTAMP)")
    c.execute("CREATE TABLE IF NOT EXISTS notificacoes(id INTEGER PRIMARY KEY AUTOINCREMENT, para TEXT, texto TEXT, tipo TEXT, lida INTEGER DEFAULT 0, data TEXT DEFAULT CURRENT_TIMESTAMP)")
    c.commit()
    # 3 desabafos de exemplo para não ficar vazio
    n = c.execute("SELECT COUNT(*) FROM desabafos").fetchone()[0]
    if n == 0:
        c.execute("INSERT INTO desabafos(autor,texto,categoria,anonimo) VALUES('Equipa Desabafa Aqui','Bem-vindo! Este é um espaço seguro. Podes desabafar sem medo, ninguém te julga. 💗','Outro',0)")
        c.execute("INSERT INTO desabafos(autor,texto,categoria,anonimo) VALUES('Anónimo','Hoje estou triste mas sei que amanhã vai ser melhor. Obrigado por este espaço.','Tristeza',1)")
        c.execute("INSERT INTO desabafos(autor,texto,categoria,anonimo) VALUES('Anónimo','Às vezes a escola pesa muito. Alguém mais sente isso?','Escola',1)")
        c.commit()

def validar_telefone(tel):
    t = tel.replace(" ","").replace("+258","").replace("-","")
    # Tem que ter 9 números, começar com 8, segundo 2-7
    if not re.match(r"^8[2-7][0-9]{7}$", t):
        return None
    if t in ["888888888","812345678","876543210"]:
        return None
    return t

def is_ceo():
    return session.get('nome') == CEO_NOME

def header():
    nome = session.get('nome','')
    # Notificações só para CEO
    notif = 0
    if is_ceo():
        init_db()
        notif = db().execute("SELECT COUNT(*) FROM notificacoes WHERE para=? AND lida=0", (CEO_NOME,)).fetchone()[0]
    badge = ' '
    bell = f'<a href="/mensagens" style="font-size:22px;">💬</a> <a href="/notificacoes" style="font-size:22px;">🔔{badge}</a>'
    btns = f'<span>Olá, {nome}</span> <a href="/sair">Sair</a>' if nome else '<a href="/entrar" class="btn">🔑 ENTRAR</a> <a href="/registar" class="btn btn-branco">📝 REGISTAR</a>'
    return f"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><title>Desabafa Aqui</title>
    <style>
    *{{box-sizing:border-box}} body{{background:#FFF0F5;font-family:'Poppins',sans-serif;margin:0;padding:10px;color:#333}}
    a{{text-decoration:none;color:#FF5C8A}} .btn{{background:linear-gradient(90deg,#FF5C8A,#C084FC);color:white;padding:10px 16px;border-radius:20px;border:none;font-weight:bold;display:inline-block}}
    .btn-branco{{background:white;color:#FF5C8A;border:2px solid #FF5C8A}} .card{{background:white;border-radius:16px;padding:16px;margin:12px 0;box-shadow:0 2px 10px rgba(0,0,0,0.05)}}
    .input{{width:100%;padding:12px;border-radius:12px;border:1px solid #FFD6E7;margin:6px 0}} header{{background:white;padding:12px;border-radius:16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}}
    .hero{{background-image:url('https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?w=1200');background-size:cover;background-position:center;border-radius:16px;padding:30px;color:white;text-shadow:0 1px 5px #000}}
    @media(max-width:600px){{h1{{font-size:26px!important;text-align:center}} .btn{{width:100%;text-align:center;margin:4px 0}}}}
    </style></head><body>
    <header><b style="font-size:22px;color:#FF5C8A;">Desabafa <span style="color:#C084FC;">Aqui</span> 💗</b><div>{bell} {btns}</div></header>
    <div class="hero"><h1>Desabafa Aqui</h1><p>Um espaço seguro para partilhares o que sentes, receber apoio e saber que <b>não estás sozinho.</b></p><p style="text-align:right;font-style:italic;">Você importa.<br>Você não está sozinho. ♡</p></div>
    <div class="card" style="text-align:center;background:#FFE4EC;"><b>Frase do dia:</b> {FRASES_DIA[__import__('datetime').date.today().day % len(FRASES_DIA)]}</div>
    <div class="card" style="font-size:13px;"><b>📜 Regras:</b> 1. Sem ofensas 2. Sem expor ninguém 3. O que é dito aqui, fica aqui. | <a href="/ajuda">🆘 Preciso de ajuda urgente</a> | <a href="/termos">Termos e Privacidade</a></div>
    """

def footer():
    return "</body></html>"

@app.route("/")
def index():
    init_db()
    c = db()
    des = c.execute("SELECT * FROM desabafos ORDER BY id DESC").fetchall()
    html = header()
    if session.get('nome'):
        html += f"""<div class="card"><form action="/desabafar" method="post"><textarea name="texto" class="input" placeholder="Desabafa aqui... sem medo 💗" required></textarea>
        <select name="categoria" class="input"><option>💔 Amor</option><option>💼 Escola</option><option>👨‍👩‍👧 Família</option><option>😔 Tristeza</option><option>😡 Raiva</option><option>🙏 Outro</option></select>
        <label><input type="checkbox" name="anonimo" value="1"> Publicar como Anónimo 👻</label><br>
        <button class="btn" style="width:100%;margin-top:8px;">Publicar Desabafo 💗</button></form></div>
        <div class="card"><a href="/mensagens" class="btn" style="width:100%;text-align:center;">💬 Falar com a Equipa Desabafa Aqui</a><br><small>Só tu e a equipa veem. Ninguém mais.</small></div>"""
    for d in des:
        autor = "Anónimo 👻" if d['anonimo'] else d['autor']
        reacs = c.execute("SELECT tipo, COUNT(*) as n FROM reacoes WHERE desabafo_id=? GROUP BY tipo", (d['id'],)).fetchall()
        reacs_txt = " ".join([f"{r['tipo']} {r['n']}" for r in reacs]) or "Seja o primeiro a reagir"
        apagar = f'<a href="/apagar_desabafo/{d["id"]}" onclick="return confirm(\'Apagar este desabafo?\')">🗑️ Apagar</a>' if is_ceo() else ''
        html += f"""<div class="card"><b>{autor}</b> <small>• {d['categoria']} • {d['data']}</small><p>{d['texto']}</p><div>{reacs_txt} {apagar}</div>
        <div style="margin-top:8px;"><a href="/reagir/{d['id']}/❤️">❤️</a> <a href="/reagir/{d['id']}/😢">😢</a> <a href="/reagir/{d['id']}/🙏">🙏</a> <a href="/reagir/{d['id']}/💪">💪</a></div></div>"""
    return html + footer()

@app.route("/registar", methods=["GET","POST"])
def registar():
    init_db()
    if request.method == "POST":
        nome = request.form['nome'].strip()
        senha = hashlib.sha256(request.form['senha'].encode()).hexdigest()
        genero = request.form.get('genero','')
        tel = validar_telefone(request.form.get('telefone',''))
        if nome != CEO_NOME and (nome.lower() in NOMES_PROIBIDOS or any(p in nome.lower() for p in PALAVROES)):
            return "⚠️ Nome não permitido. <a href='/registar'>Voltar</a>"
        if not tel:
            return "⚠️ Telemóvel inválido. Tem que ser 9 números, começar com 8, ex: 84 123 4567. <a href='/registar'>Voltar</a>"
        foto = ""
        if 'foto' in request.files and request.files['foto'].filename:
            f = request.files['foto']
            if f.content_length and f.content_length > 1024*1024:
                return "⚠️ Foto maior que 1024 KB. <a href='/registar'>Voltar</a>"
            fn = secure_filename(f"{nome}_{f.filename}")
            f.save(os.path.join(app.config['UPLOAD_FOLDER'], fn))
            foto = fn
        try:
            db().execute("INSERT INTO usuarios VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)", (nome, senha, genero, tel, foto))
            db().commit()
        except:
            return "⚠️ Este telemóvel ou nome já está a ser usado. <a href='/entrar'>Entra aqui</a>"
        # Notificação CEO + Boas-vindas
        db().execute("INSERT INTO notificacoes(para,texto,tipo) VALUES(?,?,?)", (CEO_NOME, f"👤 Novo membro: {nome} entrou!", "membro"))
        db().execute("INSERT INTO mensagens(de,para,texto) VALUES(?,?,?)", ("Equipa Desabafa Aqui", nome, "Bem-vindo ao Desabafa Aqui 💜 Aqui és seguro. Podes desabafar sem medo, ninguém vai te julgar. Estamos aqui para ouvir."))
        db().commit()
        session['nome'] = nome
        return redirect("/")
    return header() + """<div class="card"><h3>📝 Registar</h3><form method="post" enctype="multipart/form-data">
    <input name="nome" class="input" placeholder="Teu nome" required>
    <input name="senha" type="password" class="input" placeholder="Palavra-passe" required>
    <select name="genero" class="input" required><option value="">Gênero...</option><option>👦 Masculino</option><option>👧 Feminino</option><option>🌈 Outro</option><option>🤫 Prefiro não dizer</option></select>
    <input name="telefone" class="input" placeholder="Telemóvel ex: 84 123 4567" required>
    <label>Foto de perfil (opcional, só no perfil, máx 1024 KB):</label><input type="file" name="foto" class="input" accept="image/*">
    <button class="btn" style="width:100%;">Criar conta 💗</button></form><p>Já tens conta? <a href="/entrar">Entra aqui</a></p></div>""" + footer()

@app.route("/entrar", methods=["GET","POST"])
def entrar():
    init_db()
    if request.method == "POST":
        nome = request.form['nome'].strip()
        senha = hashlib.sha256(request.form['senha'].encode()).hexdigest()
        u = db().execute("SELECT * FROM usuarios WHERE nome=?", (nome,)).fetchone()
        if not u or u['senha'] != senha:
            return "⚠️ Nome ou senha errada. <a href='/entrar'>Tentar de novo</a> | <a href='/recuperar'>Esqueci a senha</a>"
        session['nome'] = nome
        return redirect("/")
    return header() + """<div class="card"><h3>🔑 Entrar</h3><form method="post">
    <input name="nome" class="input" placeholder="Teu nome" required>
    <input name="senha" type="password" class="input" placeholder="Palavra-passe" required>
    <button class="btn" style="width:100%;">Entrar 💗</button></form>
    <p><a href="/recuperar">Esqueci a minha senha 😢</a> | <a href="/registar">Não tenho conta, registar</a></p></div>""" + footer()

@app.route("/recuperar", methods=["GET","POST"])
def recuperar():
    init_db()
    if request.method == "POST":
        nome = request.form['nome'].strip()
        tel = validar_telefone(request.form['telefone'])
        nova = hashlib.sha256(request.form['nova_senha'].encode()).hexdigest()
        u = db().execute("SELECT * FROM usuarios WHERE nome=?", (nome,)).fetchone()
        if not u or u['telefone'] != tel:
            return "⚠️ Nome ou telemóvel não batem. <a href='/recuperar'>Tentar de novo</a>"
        db().execute("UPDATE usuarios SET senha=? WHERE nome=?", (nova, nome)); db().commit()
        return "✅ Senha mudada! <a href='/entrar'>Entrar agora</a>"
    return header() + """<div class="card"><h3>🔑 Recuperar Senha</h3><form method="post">
    <input name="nome" class="input" placeholder="Teu nome" required>
    <input name="telefone" class="input" placeholder="Teu telemóvel" required>
    <input name="nova_senha" type="password" class="input" placeholder="Nova palavra-passe" required>
    <button class="btn" style="width:100%;">Mudar Senha</button></form></div>""" + footer()

@app.route("/desabafar", methods=["POST"])
def desabafar():
    if 'nome' not in session: return redirect("/entrar")
    init_db()
    texto = request.form['texto'].strip()
    cat = request.form.get('categoria','🙏 Outro')
    anon = 1 if request.form.get('anonimo') else 0
    db().execute("INSERT INTO desabafos(autor,texto,categoria,anonimo) VALUES(?,?,?,?)", (session['nome'], texto, cat, anon))
    db().execute("INSERT INTO notificacoes(para,texto,tipo) VALUES(?,?,?)", (CEO_NOME, f"💬 Novo desabafo de {session['nome']}", "desabafo"))
    db().commit()
    return redirect("/")

@app.route("/reagir/<int:did>/<tipo>")
def reagir(did, tipo):
    if 'nome' not in session: return redirect("/entrar")
    init_db()
    # Só 1 reação por pessoa por desabafo - se já reagiu, muda
    db().execute("INSERT OR REPLACE INTO reacoes(desabafo_id, usuario, tipo) VALUES(?,?,?)", (did, session['nome'], tipo))
    db().commit()
    return redirect("/")

@app.route("/mensagens", methods=["GET","POST"])
def mensagens():
    if 'nome' not in session: return redirect("/entrar")
    init_db()
    if request.method == "POST":
        # Só com CEO - membro só fala com CEO, CEO fala com membro
        texto = request.form['texto'].strip()
        para = request.form.get('para', CEO_NOME)
        if not is_ceo():
            para = CEO_NOME  # Membro só pode mandar para CEO
        db().execute("INSERT INTO mensagens(de,para,texto) VALUES(?,?,?)", (session['nome'], para, texto))
        # Notificação
        alvo = CEO_NOME if not is_ceo() else para
        db().execute("INSERT INTO notificacoes(para,texto,tipo) VALUES(?,?,?)", (alvo, f"✉️ Nova mensagem de {session['nome']}", "mensagem"))
        db().commit()
        return redirect("/mensagens")
    c = db()
    if is_ceo():
        # CEO vê todas as conversas
        msgs = c.execute("SELECT * FROM mensagens ORDER BY id DESC").fetchall()
        membros = c.execute("SELECT * FROM usuarios").fetchall()
        html = header() + "<div class='card'><h3>📊 Painel CEO</h3>"
        html += f"<p>Membros: {len(membros)} | Desabafos: {c.execute('SELECT COUNT(*) FROM desabafos').fetchone()[0]} | Mensagens: {len(msgs)}</p>"
        html += "<h4>Membros:</h4>"
        for m in membros:
            html += f"<div>{m['nome']} - {m['genero']} - {m['telefone']} <a href='/remover_membro/{m['nome']}' onclick=\"return confirm('Remover este membro? Os desabafos ficam como Anónimo.')\">❌ Remover</a></div>"
        html += "</div>"
    else:
        msgs = c.execute("SELECT * FROM mensagens WHERE (de=? OR para=?) ORDER BY id ASC", (session['nome'], session['nome'])).fetchall()
        html = header() + "<div class='card'><h3>💬 Conversa com a Equipa Desabafa Aqui</h3>"
    for m in msgs:
        apagar = f'<a href="/apagar_mensagem/{m["id"]}">🗑️</a>' if is_ceo() else ''
        html += f"<div class='card'><b>{m['de']} → {m['para']}</b><p>{m['texto']}</p><small>{m['data']}</small> {apagar}</div>"
    html += f"""<div class="card"><form method="post"><textarea name="texto" class="input" placeholder="Escreve a tua mensagem..." required></textarea>
    {'<input name="para" class="input" placeholder="Para quem? (nome do membro)">' if is_ceo() else ''}
    <button class="btn" style="width:100%;">Enviar 💬</button></form></div>"""
    return html + footer()

@app.route("/notificacoes")
def notificacoes():
    if not is_ceo(): return redirect("/")
    init_db()
    db().execute("UPDATE notificacoes SET lida=1 WHERE para=?", (CEO_NOME,)); db().commit()
    nots = db().execute("SELECT * FROM notificacoes WHERE para=? ORDER BY id DESC", (CEO_NOME,)).fetchall()
    html = header() + "<div class='card'><h3>🔔 Notificações</h3>"
    for n in nots:
        html += f"<div>{n['texto']} - {n['data']}</div>"
    return html + "</div>" + footer()

@app.route("/apagar_desabafo/<int:did>")
def apagar_desabafo(did):
    if not is_ceo(): return redirect("/")
    init_db(); db().execute("DELETE FROM desabafos WHERE id=?", (did,)); db().commit(); return redirect("/")

@app.route("/apagar_mensagem/<int:mid>")
def apagar_mensagem(mid):
    if not is_ceo(): return redirect("/")
    init_db(); db().execute("DELETE FROM mensagens WHERE id=?", (mid,)); db().commit(); return redirect("/mensagens")

@app.route("/remover_membro/<nome>")
def remover_membro(nome):
    if not is_ceo(): return redirect("/")
    init_db()
    # Guarda desabafos - muda para Anónimo, não apaga
    db().execute("UPDATE desabafos SET autor='Anónimo', anonimo=1 WHERE autor=?", (nome,))
    db().execute("DELETE FROM usuarios WHERE nome=?", (nome,))
    db().commit(); return redirect("/mensagens")

@app.route("/ajuda")
def ajuda():
    return header() + """<div class="card" style="background:#FFE4EC;"><h2>🆘 Preciso de ajuda urgente</h2>
    <p>Se estás em perigo ou a pensar em desistir, por favor fala AGORA com alguém de confiança.</p>
    <p><b>Tu importas. Tu não estás sozinho.</b></p>
    <p>Procura um familiar, professor, ou vai ao centro de saúde mais próximo.</p>
    <p>Se puderes, manda mensagem aqui na Equipa Desabafa Aqui, vamos ouvir-te.</p></div>""" + footer()

@app.route("/termos")
def termos():
    return header() + """<div class="card"><h3>📜 Termos e Privacidade</h3>
    <p>O que escreves aqui é só teu. Não partilhamos teu número com ninguém.</p>
    <p>Telemóvel é só para recuperar senha e só o CEO vê.</p>
    <p>Desabafos ficam guardados para sempre, mesmo se removeres a conta ficam como Anónimo.</p>
    <p>Sem ofensas, sem expor ninguém, sem seguidores.</p></div>""" + footer()

@app.route("/sair")
def sair():
    session.clear(); return redirect("/")

if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(host="0.0.0.0", port=5000)

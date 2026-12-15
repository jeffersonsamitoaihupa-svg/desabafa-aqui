import sqlite3, time, hashlib, os, re
from flask import Flask, request, redirect, g, session, send_file
app = Flask(__name__)
app.secret_key = "desabafa-seguro-2026"
DB = "desabafa.db"
PALAVROES = ["merda","porra","caralho","foder","puta","bosta","idiota","burro"]
def db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB); g.db.row_factory = sqlite3.Row
    return g.db
@app.teardown_appcontext
def close(e):
    d=g.pop('db',None)
    if d: d.close()
def init():
    c=db()
    c.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, sentimento TEXT, texto TEXT, apoios INTEGER DEFAULT 0, views INTEGER DEFAULT 0, criado REAL, categoria TEXT DEFAULT 'Geral')")
    c.execute("CREATE TABLE IF NOT EXISTS comentarios(id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER, nome TEXT, texto TEXT, criado REAL, resposta_para INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS apoios(post_id INTEGER, nome TEXT, tipo TEXT DEFAULT '❤️', UNIQUE(post_id,nome))")
    c.execute("CREATE TABLE IF NOT EXISTS seguidores(seguidor TEXT, seguindo TEXT, UNIQUE(seguidor,seguindo))")
    c.execute("CREATE TABLE IF NOT EXISTS notificacoes(id INTEGER PRIMARY KEY AUTOINCREMENT, para TEXT, texto TEXT, lida INTEGER DEFAULT 0, criado REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS mensagens(id INTEGER PRIMARY KEY AUTOINCREMENT, de TEXT, para TEXT, texto TEXT, criado REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS denuncias(id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER, motivo TEXT, criado REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS usuarios(nome TEXT PRIMARY KEY, senha TEXT, genero TEXT, telefone TEXT, foto TEXT)")
    c.commit()
with app.app_context(): init()
def logado(): return session.get('nome','')
def tem_palavrao(t): return any(p in t.lower() for p in PALAVROES)
def notificar(para, texto):
    if para and para!=logado():
        db().execute("INSERT INTO notificacoes(para,texto,criado) VALUES(?,?,?)",(para,texto,time.time())); db().commit()
def header():
    nome=logado()
    n=db().execute("SELECT COUNT(*) c FROM notificacoes WHERE para=? AND lida=0",(nome,)).fetchone()['c'] if nome else 0
    return f"""
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#6C5CE7">
<style>
*{{box-sizing:border-box}} body{{margin:0;font-family:'Segoe UI',sans-serif;background:#F8F9FA}}
#app{{max-width:650px;margin:0 auto;min-height:100vh;padding:12px;padding-bottom:95px}}
.card{{background:white;border-radius:18px;padding:16px;margin:12px 0;box-shadow:0 4px 18px rgba(0,0,0,.08)}}
.dark #app{{background:#111!important;color:white}} .dark .card{{background:#1e1e1e;color:white}} .dark .nav{{background:#1e1e1e}} .dark .nav a{{color:white}}
.btn{{border:none;padding:12px 16px;border-radius:25px;font-weight:700;cursor:pointer;font-size:15px;min-height:44px}}
.btn-p{{background:#6C5CE7;color:white}} .btn-g{{background:#eee}} .dark .btn-g{{background:#333;color:white}}
.input{{width:100%;padding:14px;border-radius:14px;border:1px solid #ddd;margin:6px 0;font-size:16px}}
.nav{{position:fixed;bottom:0;left:0;right:0;background:white;display:flex;justify-content:space-around;padding:10px 5px 18px;border-top:1px solid #eee;z-index:99}}
.nav a{{text-decoration:none;font-size:12px;font-weight:700;color:#333;text-align:center}}
.badge{{background:#FF4757;color:white;border-radius:10px;padding:1px 6px;font-size:11px}}
#app{{-webkit-user-select:none;user-select:none}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.feat{{background:#2a2a2a;color:white;border-radius:16px;padding:14px}}
.feat b{{font-size:15px}} .feat p{{font-size:12px;color:#ccc;margin:4px 0 0}}
</style>
<div id="app">
<div style="display:flex;justify-content:space-between;align-items:center"><h2 style="margin:0">💬 Desabafa Aqui</h2><button onclick="trocarTema()" style="border:none;padding:10px;border-radius:20px;cursor:pointer">🌙 / ☀️</button></div>
<p style="text-align:center;color:#888;font-size:13px">🔒 O que desabafas aqui, fica aqui. Sem partilha. Sem exposição. 🇲🇿</p>
<div class="card" style="text-align:center;background:#FFF3CD;border:none"><b>✨ Frase do Dia:</b><br><span id="fraseDia"></span><script>var frases=["Tu não estás sozinho. Nós estamos aqui para ti. ❤️","Desabafar não é fraqueza, é coragem. 💪","Um dia de cada vez. Tu consegues. 🌈","Aqui ninguém te julga. Aqui tu és seguro. 🤗","Falar cura. Não guardes tudo dentro de ti. 💬","Tu és mais forte do que pensas. ✨","Amanhã vai ser um dia melhor. Acredita. ☀️"];var hoje=new Date().getDate();document.getElementById('fraseDia').innerText=frases[hoje%frases.length];</script></div>
<div class="card" style="text-align:center">
{'<b>Olá, '+nome+' 👑</b> | <a href="/sair">Sair</a>' if nome else '''
<form action="/entrar" method="post" enctype="multipart/form-data">
<input name="nome" class="input" placeholder="Teu nome" required>
<input name="senha" type="password" class="input" placeholder="Palavra-passe" required>
<select name="genero" class="input" required><option value="">Gênero...</option><option>👦 Masculino</option><option>👧 Feminino</option><option>🌈 Outro</option><option>🤫 Prefiro não dizer</option></select>
<input name="telefone" class="input" placeholder="Telemóvel ex: 84 123 4567" required>
<input name="foto" type="file" accept="image/*" class="input" style="font-size:13px;">
<small>📸 Foto é opcional! Só quem quiser.</small>
<button class="btn btn-p" style="width:100%">Entrar / Criar Conta</button></form>
<small>O telemóvel é só teu, ninguém vê. Serve só para recuperar a senha.</small><br><a href="/recuperar" style="font-size:13px">Esqueci a minha senha 😢</a>'''}
</div>
<div style="display:flex;gap:8px;overflow:auto">
<a href="/"><button class="btn btn-p">🏠 Início</button></a>
<a href="/populares"><button class="btn btn-g">🔥 Populares</button></a>
<a href="/notificacoes"><button class="btn btn-g">🔔 Notif. {'<span class="badge">'+str(n)+'</span>' if n else ''}</button></a>
<a href="/mensagens"><button class="btn btn-g">💬 Mensagens</button></a>
<a href="/diario"><button class="btn btn-g">📔 Diário</button></a>
<a href="/pesquisa"><button class="btn btn-g">🔍 Pesquisa</button></a>
<a href="/ajuda"><button class="btn btn-g">🆘 Ajuda</button></a>
<a href="/regras"><button class="btn btn-g">📜 Regras</button></a>
<a href="/ceo"><button class="btn btn-g">👑 CEO</button></a>
</div>
<script>
function trocarTema(){{document.body.classList.toggle('dark');localStorage.setItem('dark',document.body.classList.contains('dark'))}}
if(localStorage.getItem('dark')=='true') document.body.classList.add('dark');
document.addEventListener('contextmenu', e=>e.preventDefault());
document.addEventListener('keydown', e=>{{ if(e.key==='PrintScreen'||(e.ctrlKey&&e.key==='p')){{ e.preventDefault(); document.getElementById('app').style.filter='blur(20px)'; alert('🔒 Espaço seguro. Por favor, não faças print.'); setTimeout(()=>{{document.getElementById('app').style.filter='none'}},3000); }}}});
document.addEventListener('visibilitychange', ()=>{{ if(document.hidden) document.getElementById('app').style.filter='blur(20px)'; else document.getElementById('app').style.filter='none'; }});
document.addEventListener('copy', e=>{{ e.preventDefault(); alert('🔒 Não podes copiar desabafos.'); }});
</script>
"""
def footer(): return """<div class="nav"><a href="/">🏠<br>Início</a><a href="/populares">🔥<br>Populares</a><a href="/notificacoes">🔔<br>Notif.</a><a href="/mensagens">💬<br>Msg</a><a href="/ceo">👑<br>CEO</a></div></div>"""
def card_post(p):
    dbc=db()
    coms=dbc.execute("SELECT * FROM comentarios WHERE post_id=? ORDER BY id DESC",(p['id'],)).fetchall()
    ja=dbc.execute("SELECT 1 FROM apoios WHERE post_id=? AND nome=?",(p['id'],logado())).fetchone() if logado() else None
    seg=dbc.execute("SELECT 1 FROM seguidores WHERE seguidor=? AND seguindo=?",(logado(),p['nome'])).fetchone() if logado() else None
    com_html=""
    for c in coms:
        com_html+=f"<div style='background:#f5f5f5;padding:8px;border-radius:10px;margin:5px 0'><b>{c['nome']}</b>: {c['texto']}<br><form action='/responder/{p['id']}/{c['id']}' method='post' style='display:flex;gap:4px;margin-top:4px'><input name='texto' placeholder='Responder...' style='flex:1;padding:6px;border-radius:8px;border:1px solid #ddd'><button style='border:none;background:#6C5CE7;color:white;border-radius:8px;padding:6px 10px'>↩️ Responder</button></form></div>"
    return f"""<div class="card"><div style="display:flex;justify-content:space-between"><a href="/perfil/{p['nome']}" style="text-decoration:none;font-weight:800;color:#6C5CE7">@{p['nome']} {'👑 CEO' if p['nome']=='Jeff Aihupa' else ''}</a><span>👁️ {p['views']} | {p['sentimento']} | 📂 {p['categoria']}</span></div><p style="font-size:16px;line-height:1.6">{p['texto']}<br><small style="opacity:0.3;font-size:10px">🔒 Desabafa Aqui - Não faças print</small></p><div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:8px;"><span style="font-size:13px;font-weight:700;">Reagir:</span><form action="/apoiar/{p['id']}" method="post"><button class="btn {'btn-p' if ja else 'btn-g'}" style="min-height:36px;padding:6px 10px;">❤️ Apoio ({p['apoios']})</button></form><button class="btn btn-g" style="min-height:36px;padding:6px 10px;" onclick="alert('🫂 Abraço enviado! Estamos contigo.')">🫂 Abraço</button><button class="btn btn-g" style="min-height:36px;padding:6px 10px;" onclick="alert('💙 Nós compreendemos. Não estás sozinho.')">💙 Compreendo</button><button class="btn btn-g" style="min-height:36px;padding:6px 10px;" onclick="alert('😢 Tocou-nos. Obrigado por confiares.')">😢 Tocou-me</button></div><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px;"><form action="/denunciar/{p['id']}" method="post"><button class="btn btn-g">🚩 Denunciar</button></form>{'<form action="/seguir/'+p['nome']+'" method="post"><button class="btn btn-g">'+('✅ A seguir' if seg else '➕ Seguir')+'</button></form>' if logado() and p['nome']!=logado() else ''}</div><div style="margin-top:10px"><b>💬 Comentários ({len(coms)})</b>{com_html}<form action="/comentar/{p['id']}" method="post" style="display:flex;gap:5px;margin-top:6px"><input name="texto" class="input" placeholder="Escreve um comentário de apoio..." required style="margin:0"><button class="btn btn-p">Enviar</button></form></div></div>"""
@app.route("/")
def home():
    cat=request.args.get('cat','')
    if cat: posts=db().execute("SELECT * FROM posts WHERE categoria LIKE ? OR sentimento LIKE ? ORDER BY id DESC LIMIT 30",('%'+cat+'%','%'+cat+'%')).fetchall()
    else: posts=db().execute("SELECT * FROM posts WHERE categoria!='Diário' ORDER BY id DESC LIMIT 30").fetchall()
    feat="""<div class="card" style="background:#111;color:white;"><h2 style="margin:0;color:#A78BFA">Ninguém precisa enfrentar tudo sozinho.</h2><div class="grid" style="margin-top:12px;"><div class="feat"><b>🕶️ Desabafos anónimos</b><p>Publicar sem mostrar o nome.</p></div><div class="feat"><b>💬 Comentários</b><p>Conversar e responder.</p></div><div class="feat"><b>❤️ Novas reações</b><p>Apoio, Abraço, Compreendo.</p></div><div class="feat"><b>📂 Categorias</b><p>Amor, Família, Escola...</p></div><div class="feat"><b>👤 Perfis</b><p>Cada utilizador terá o seu perfil.</p></div><div class="feat"><b>🚩 Denúncias</b><p>Proteger a comunidade.</p></div><div class="feat"><b>🔔 Notificações</b><p>Avisar sobre interações.</p></div><div class="feat"><b>✨ Frase do dia</b><p>Uma mensagem inspiradora.</p></div></div></div>"""
    bio="""<div class="card" style="text-align:center; border:2px solid #6C5CE7;"><img src="/foto/Jeff Aihupa" style="width:120px;height:120px;border-radius:50%;object-fit:cover;border:3px solid #6C5CE7;" onerror="this.style.display='none'"><div style="font-size:40px;">😎</div><h2 style="margin:5px 0;">Jeff Aihupa</h2><p style="color:#6C5CE7;font-weight:700;margin:0;">CEO & Fundador do Desabafa Aqui 🇲🇿</p><p style="font-size:15px;line-height:1.6;">Olá! Eu sou o Jeff Aihupa.<br><br>Eu criei o Desabafa Aqui porque sei que muitas vezes precisamos falar, mas não temos com quem falar sem sermos julgados.<br><br>Aqui, tu não estás sozinho. Aqui, nós conversamos, nós apoiamos, nós cuidamos uns dos outros. ❤️<br><br>O que fica aqui, fica aqui. Sem partilha, sem exposição, sem julgamento.<br><br><b>Se precisares de ajuda, fala connosco. Estamos aqui para ti.</b></p><a href="/perfil/Jeff Aihupa"><button class="btn btn-p">👤 Ver Perfil do CEO</button></a> <a href="/mensagem/Jeff Aihupa"><button class="btn btn-g">💬 Falar Connosco</button></a></div>"""
    cats="""<div style="display:flex;gap:6px;overflow:auto;margin:8px 0;"><a href="/"><button class="btn btn-g">Todos</button></a><a href="/?cat=Amor"><button class="btn btn-g">❤️ Amor</button></a><a href="/?cat=Tristeza"><button class="btn btn-g">😢 Tristeza</button></a><a href="/?cat=Família"><button class="btn btn-g">👨‍👩‍👧 Família</button></a><a href="/?cat=Amizade"><button class="btn btn-g">👫 Amizade</button></a><a href="/?cat=Ansiedade"><button class="btn btn-g">😰 Ansiedade</button></a><a href="/?cat=Felicidade"><button class="btn btn-g">😊 Felicidade</button></a><a href="/?cat=Conquistas"><button class="btn btn-g">🏆 Conquistas</button></a></div>"""
    form="""<div class="card"><h3 style="margin:0">Como te sentes hoje?</h3><form action="/publicar" method="post"><select name="sentimento" class="input"><option>😊 Feliz</option><option>😢 Triste</option><option>😡 Zangado</option><option>😰 Ansioso</option><option>❤️ Apaixonado</option><option>😔 Sozinho</option></select><select name="categoria" class="input"><option>Geral</option><option>❤️ Amor</option><option>😢 Tristeza</option><option>👨‍👩‍👧 Família</option><option>👫 Amizade</option><option>😰 Ansiedade</option><option>😊 Felicidade</option><option>🏆 Conquistas</option><option>🏫 Escola</option></select><select name="anonimo" class="input"><option value="nao">Mostrar o meu nome</option><option value="sim">🕶️ Publicar Anónimo</option></select><textarea name="texto" class="input" rows="3" placeholder="Desabafa aqui... ninguém te julga ❤️" required></textarea><button class="btn btn-p" style="width:100%">✨ Publicar Desabafo</button></form></div>"""
    html=header()+feat+bio+form+cats+"<h3>🕐 Recentes</h3>"
    html+=''.join([card_post(p) for p in posts]) if posts else "<div class='card' style='text-align:center'>Ainda não há desabafos. Sê o primeiro! 💬</div>"
    return html+footer()
@app.route("/entrar", methods=["POST"])
def entrar():
    nome=request.form['nome'].strip()[:20]; senha=hashlib.sha256(request.form['senha'].encode()).hexdigest()
    genero=request.form.get('genero',''); telefone=request.form.get('telefone','').strip()
    nomes_proibidos=["admin","ceo","dono","moderador","suporte","desabafa"]
    if nome!="Jeff Aihupa":
        for proibido in nomes_proibidos:
            if proibido in nome.lower(): return f"⚠️ Nome '{nome}' é reservado. <a href='/'>Voltar</a>"
    if tem_palavrao(nome): return "⚠️ Sem palavrão no nome. <a href='/'>Voltar</a>"
    if len(nome)<3: return "⚠️ Nome min 3 letras. <a href='/'>Voltar</a>"
    if len(telefone.replace(" ","").replace("+258",""))<9: return "⚠️ Telemóvel inválido. <a href='/'>Voltar</a>"
    os.makedirs("fotos", exist_ok=True); foto_nome=""
    if 'foto' in request.files:
        f=request.files['foto']
        if f and f.filename!="": foto_nome=f"fotos/{nome}.jpg"; f.save(foto_nome)
    u=db().execute("SELECT * FROM usuarios WHERE nome=?",(nome,)).fetchone()
    if u:
        if u['senha']!=senha: return "⚠️ Senha errada. <a href='/recuperar'>Esqueci a senha</a> <a href='/'>Voltar</a>"
    else:
        db().execute("INSERT INTO usuarios VALUES(?,?,?,?,?)",(nome,senha,genero,telefone,foto_nome)); db().commit()
    session['nome']=nome; return redirect("/")
@app.route("/sair")
def sair(): session.clear(); return redirect("/")
@app.route("/publicar", methods=["POST"])
def publicar():
    if not logado(): return redirect("/")
    texto=request.form['texto'].strip()
    if tem_palavrao(texto): return "⚠️ Sem palavrões aqui. <a href='/'>Voltar</a>"
    if re.search(r'\d{9,}', texto.replace(" ","")): return "⚠️ Não podes publicar número de telefone aqui. É para tua segurança. <a href='/'>Voltar</a>"
    ultimo=db().execute("SELECT criado FROM posts WHERE nome=? ORDER BY id DESC LIMIT 1",(logado(),)).fetchone()
    if ultimo and time.time()-ultimo['criado']<10: return "⏳ Espera 10s (anti-spam). <a href='/'>Voltar</a>"
    if request.form.get('categoria')=='Diário':
        db().execute("INSERT INTO posts(nome,sentimento,texto,criado,categoria) VALUES(?,?,?,?,?)",(logado(),request.form['sentimento'],texto,time.time(),"Diário")); db().commit(); return redirect("/diario")
    nome_exibir="Anónimo 🕶️" if request.form.get('anonimo')=='sim' else logado()
    db().execute("INSERT INTO posts(nome,sentimento,texto,criado,categoria) VALUES(?,?,?,?,?)",(nome_exibir,request.form['sentimento'],texto,time.time(),request.form.get('categoria','Geral'))); db().commit(); return redirect("/")
@app.route("/apoiar/<int:pid>", methods=["POST"])
def apoiar(pid):
    if not logado(): return redirect("/")
    p=db().execute("SELECT * FROM posts WHERE id=?",(pid,)).fetchone()
    ja=db().execute("SELECT 1 FROM apoios WHERE post_id=? AND nome=?",(pid,logado())).fetchone()
    if ja: db().execute("DELETE FROM apoios WHERE post_id=? AND nome=?",(pid,logado())); db().execute("UPDATE posts SET apoios=apoios-1 WHERE id=?",(pid,))
    else: db().execute("INSERT INTO apoios VALUES(?,?,?)",(pid,logado(),'❤️')); db().execute("UPDATE posts SET apoios=apoios+1 WHERE id=?",(pid,)); notificar(p['nome'], f"{logado()} apoiou o teu desabafo ❤️")
    db().commit(); return redirect(request.referrer or "/")
@app.route("/comentar/<int:pid>", methods=["POST"])
def comentar(pid):
    if not logado(): return redirect("/")
    texto=request.form['texto'].strip()
    if tem_palavrao(texto): return "Sem palavrões ❤️ <a href='/'>Voltar</a>"
    if re.search(r'\d{9,}', texto.replace(" ","")): return "⚠️ Sem telefone nos comentários. <a href='/'>Voltar</a>"
    db().execute("INSERT INTO comentarios(post_id,nome,texto,criado) VALUES(?,?,?,?)",(pid,logado(),texto,time.time()))
    p=db().execute("SELECT * FROM posts WHERE id=?",(pid,)).fetchone(); notificar(p['nome'], f"{logado()} comentou: {texto[:40]}")
    db().commit(); return redirect("/")
@app.route("/responder/<int:pid>/<int:cid>", methods=["POST"])
def responder(pid,cid):
    if not logado(): return redirect("/")
    texto=request.form['texto'].strip()
    if tem_palavrao(texto): return "Sem palavrões ❤️ <a href='/'>Voltar</a>"
    db().execute("INSERT INTO comentarios(post_id,nome,texto,criado,resposta_para) VALUES(?,?,?,?,?)",(pid,logado(),texto,time.time(),cid)); db().commit(); return redirect("/")
@app.route("/seguir/<nome>", methods=["POST"])
def seguir(nome):
    if not logado(): return redirect("/")
    ja=db().execute("SELECT 1 FROM seguidores WHERE seguidor=? AND seguindo=?",(logado(),nome)).fetchone()
    if ja: db().execute("DELETE FROM seguidores WHERE seguidor=? AND seguindo=?",(logado(),nome))
    else: db().execute("INSERT INTO seguidores VALUES(?,?)",(logado(),nome)); notificar(nome, f"{logado()} começou a seguir-te ➕")
    db().commit(); return redirect(request.referrer or "/")
@app.route("/populares")
def populares():
    posts=db().execute("SELECT * FROM posts WHERE categoria!='Diário' ORDER BY apoios DESC, views DESC LIMIT 30").fetchall()
    return header()+"<h3>🔥 Desabafo do Dia - Mais Apoiados</h3>"+''.join([card_post(p) for p in posts])+footer()
@app.route("/perfil/<nome>")
def perfil(nome):
    dbc=db(); dbc.execute("UPDATE posts SET views=views+1 WHERE nome=?",(nome,)); dbc.commit()
    posts=dbc.execute("SELECT * FROM posts WHERE nome=? AND categoria!='Diário' ORDER BY id DESC",(nome,)).fetchall()
    seg=dbc.execute("SELECT COUNT(*) c FROM seguidores WHERE seguindo=?",(nome,)).fetchone()['c']
    return header()+f"<div class='card' style='text-align:center'><img src='/foto/{nome}' style='width:100px;height:100px;border-radius:50%;object-fit:cover;border:3px solid #6C5CE7;' onerror='this.style.display=\"none\"'><h2>👤 @{nome} {'👑 CEO' if nome=='Jeff Aihupa' else ''}</h2><p>👥 {seg} seguidores | 📝 {len(posts)} desabafos</p><a href='/mensagem/{nome}'><button class='btn btn-p'>💬 Enviar Mensagem</button></a></div>"+"".join([card_post(p) for p in posts])+footer()
@app.route("/foto/<nome>")
def foto_user(nome):
    try:
        u=db().execute("SELECT foto FROM usuarios WHERE nome=?",(nome,)).fetchone()
        if u and u['foto'] and os.path.exists(u['foto']): return send_file(u['foto'])
        if os.path.exists("ceo.jpg") and nome=="Jeff Aihupa": return send_file("ceo.jpg")
        return "Sem foto", 404
    except: return "Sem foto", 404
@app.route("/notificacoes")
def notifs():
    if not logado(): return redirect("/")
    db().execute("UPDATE notificacoes SET lida=1 WHERE para=?",(logado(),)); db().commit()
    ns=db().execute("SELECT * FROM notificacoes WHERE para=? ORDER BY id DESC LIMIT 30",(logado(),)).fetchall()
    return header()+"<h3>🔔 Notificações</h3>"+"".join([f"<div class='card'>{n['texto']}</div>" for n in ns]) if ns else header()+"<div class='card'>Sem notificações ainda</div>"+footer()+footer()
@app.route("/mensagens")
def msgs():
    if not logado(): return redirect("/")
    ms=db().execute("SELECT * FROM mensagens WHERE para=? OR de=? ORDER BY id DESC LIMIT 30",(logado(),logado())).fetchall()
    return header()+"<h3>💬 Mensagens</h3>"+"".join([f"<div class='card'><b>{m['de']} → {m['para']}</b><p>{m['texto']}</p></div>" for m in ms])+footer()
@app.route("/mensagem/<para>", methods=["GET","POST"])
def mensagem(para):
    if not logado(): return redirect("/")
    if request.method=="POST":
        db().execute("INSERT INTO mensagens(de,para,texto,criado) VALUES(?,?,?,?)",(logado(),para,request.form['texto'],time.time())); db().commit(); notificar(para, f"{logado()} enviou-te uma mensagem 💬"); return redirect("/mensagens")
    return header()+f"<div class='card'><h3>💬 Mensagem para @{para}</h3><form method='post'><textarea name='texto' class='input' required placeholder='Escreve com carinho...'></textarea><button class='btn btn-p'>Enviar</button></form></div>"+footer()
@app.route("/denunciar/<int:pid>", methods=["POST"])
def denunciar(pid):
    db().execute("INSERT INTO denuncias(post_id,motivo,criado) VALUES(?,?,?)",(pid,"Denúncia",time.time())); db().commit(); return "Obrigado! Vamos rever. <a href='/'>Voltar</a>"
@app.route("/pesquisa", methods=["GET"])
def pesquisa():
    q = request.args.get('q','').strip()
    categoria = request.args.get('categoria','')
    pessoa = request.args.get('pessoa','').strip()
    tipo = request.args.get('tipo','desabafos')
    html = header() + """
    <div class="card" style="border:2px solid #6C5CE7;">
      <h2 style="margin:0;">🔍 Pesquisa Independente</h2>
      <p style="color:#888;font-size:13px;">Pesquisa sem precisar entrar. Livre para todos.</p>
      <form action="/pesquisa" method="get">
        <input name="q" class="input" placeholder="🔍 Escreve uma palavra... ex: escola, triste, amor">
        <select name="categoria" class="input"><option value="">📂 Todas as categorias</option><option>❤️ Amor</option><option>😢 Tristeza</option><option>👨‍👩‍👧 Família</option><option>👫 Amizade</option><option>😰 Ansiedade</option><option>😊 Felicidade</option><option>🏆 Conquistas</option><option>🏫 Escola</option><option>Geral</option></select>
        <input name="pessoa" class="input" placeholder="👤 Pesquisar por pessoa... ex: Jeff Aihupa">
        <select name="tipo" class="input"><option value="desabafos">📝 Pesquisar Desabafos</option><option value="pessoas">👤 Pesquisar Pessoas</option></select>
        <button class="btn btn-p" style="width:100%">🔍 Pesquisar Agora</button>
      </form>
    </div>
    """
    if not q and not categoria and not pessoa:
        html += "<div class='card' style='text-align:center;color:#888;'>Escreve algo em cima e aperta Pesquisar.</div>"
        return html + footer()
    if tipo == "pessoas":
        nome_busca = pessoa or q
        users = db().execute("SELECT * FROM usuarios WHERE nome LIKE ?", ('%'+nome_busca+'%',)).fetchall()
        html += f"<h3>👤 Pessoas encontradas: {len(users)}</h3>"
        for u in users:
            html += f"""<div class="card" style="display:flex;align-items:center;gap:10px;"><img src="/foto/{u['nome']}" style="width:60px;height:60px;border-radius:50%;object-fit:cover;" onerror="this.style.display='none'"><div><b>@{u['nome']}</b><br><small>{u['genero'] or ''}</small><br><a href="/perfil/{u['nome']}"><button class="btn btn-p" style="min-height:32px;padding:6px 12px;">Ver Perfil</button></a></div></div>"""
        return html + footer()
    sql = "SELECT * FROM posts WHERE categoria != 'Diário'"
    params = []
    if q: sql += " AND texto LIKE ?"; params.append('%'+q+'%')
    if categoria: sql += " AND categoria LIKE ?"; params.append('%'+categoria+'%')
    if pessoa: sql += " AND nome LIKE ?"; params.append('%'+pessoa+'%')
    sql += " ORDER BY id DESC LIMIT 30"
    posts = db().execute(sql, params).fetchall()
    html += f"<h3>📝 Desabafos encontrados: {len(posts)}</h3>"
    if not posts: html += "<div class='card' style='text-align:center;'>Nenhum desabafo encontrado. Tenta outra palavra.</div>"
    else: html += ''.join([card_post(p) for p in posts])
    return html + footer()
@app.route("/diario")
def diario():
    if not logado(): return redirect("/")
    posts=db().execute("SELECT * FROM posts WHERE nome=? AND categoria='Diário' ORDER BY id DESC",(logado(),)).fetchall()
    return header()+"""<div class="card"><h3>📔 Meu Diário Pessoal</h3><p style="color:#888;font-size:14px;">Só tu vês isto. Ninguém mais. É o teu lugar seguro.</p><form action="/publicar" method="post"><input type="hidden" name="categoria" value="Diário"><input type="hidden" name="anonimo" value="nao"><select name="sentimento" class="input"><option>😊 Feliz</option><option>😢 Triste</option><option>😰 Ansioso</option></select><textarea name="texto" class="input" rows="3" placeholder="Escreve só para ti... ninguém vai ver." required></textarea><button class="btn btn-p" style="width:100%">🔒 Guardar no Meu Diário</button></form></div>"""+"".join([f"<div class='card'><p>{m['texto']}</p><small>📔 Só tu vês</small></div>" for m in posts])+footer()
@app.route("/ajuda")
def ajuda():
    return header()+"""<div class="card" style="border:2px solid #FF4757;"><h2>🆘 Precisas de Ajuda?</h2><p>Se estás a passar por um momento muito difícil, por favor, não fiques sozinho.</p><p><b>Em Moçambique:</b><br>📞 Fala com alguém de confiança: família, professor, líder religioso<br>🏫 Na escola, procura o professor ou psicólogo<br>👨‍👩‍👧 Fala connosco aqui no Desabafa Aqui, a comunidade está aqui para ti</p><p style="background:#FFF3CD;padding:10px;border-radius:10px;"><b>⚠️ Se pensas em magoar-te:</b> Por favor, fala AGORA com alguém de confiança ao teu lado. A tua vida vale muito. Tu és importante. ❤️</p><a href="/"><button class="btn btn-p">Voltar e Desabafar</button></a></div>"""+footer()
@app.route("/regras")
def regras():
    return header()+"""<div class="card"><h2>📜 Regras da Comunidade</h2><p>Para o Desabafa Aqui continuar seguro:</p><p>1. ❌ <b>Sem palavrões, sem insultos.</b><br>2. ❌ <b>Sem partilha, sem print.</b> O que fica aqui, fica aqui.<br>3. ❌ <b>Sem expor ninguém.</b> Sem telefone, morada, nome ou foto de outra pessoa.<br>4. ✅ <b>Respeita.</b> Se não tens nada de bom, não digas.<br>5. ✅ <b>Apoia.</b> Um ❤️ pode salvar o dia de alguém.<br>6. 🚩 <b>Denuncia</b> se vires algo errado. O CEO Jeff Aihupa vai rever.<br><br>Quem quebrar as regras, é banido. A comunidade é nossa, vamos cuidar dela juntos. ❤️</p></div>"""+footer()
@app.route("/recuperar", methods=["GET","POST"])
def recuperar():
    if request.method=="POST":
        nome=request.form['nome'].strip(); telefone=request.form['telefone'].strip(); nova=hashlib.sha256(request.form['nova_senha'].encode()).hexdigest()
        u=db().execute("SELECT * FROM usuarios WHERE nome=?",(nome,)).fetchone()
        if not u: return "⚠️ Nome não encontrado. <a href='/recuperar'>Tentar de novo</a>"
        if (u['telefone'] or "").replace(" ","").replace("+258","")!=telefone.replace(" ","").replace("+258",""): return "⚠️ Telemóvel não bate. <a href='/recuperar'>Tentar de novo</a>"
        db().execute("UPDATE usuarios SET senha=? WHERE nome=?",(nova,nome)); db().commit()
        return "✅ Senha mudada! <a href='/'>Entrar agora</a>"
    return header()+"""<div class="card"><h3>🔑 Recuperar Senha</h3><form method="post"><input name="nome" class="input" placeholder="Teu nome" required><input name="telefone" class="input" placeholder="Teu telemóvel" required><input name="nova_senha" type="password" class="input" placeholder="Nova palavra-passe" required><button class="btn btn-p" style="width:100%">Mudar Senha</button></form></div>"""+footer()
@app.route("/ceo")
def ceo():
    if logado()!="Jeff Aihupa": return header()+"<div class='card'>👑 Só o CEO pode ver isto.</div>"+footer()
    d=db(); total=d.execute("SELECT COUNT(*) c FROM posts").fetchone()['c']; users=d.execute("SELECT COUNT(*) c FROM usuarios").fetchone()['c']; dens=d.execute("SELECT * FROM denuncias ORDER BY id DESC").fetchall()
    return header()+f"<div class='card'><h2>👑 Painel CEO - Jeff Aihupa</h2><p>📝 Total Desabafos: {total}</p><p>👥 Utilizadores: {users}</p><p>🚩 Denúncias: {len(dens)}</p><p>Tecnologia: Python + Flask + HTML + SQLite</p></div>"+"".join([f"<div class='card'>Post {x['post_id']} - <a href='/apagar/{x['post_id']}'>Apagar</a></div>" for x in dens])+footer()
@app.route("/apagar/<int:pid>")
def apagar(pid):
    if logado()!="Jeff Aihupa": return redirect("/")
    db().execute("DELETE FROM posts WHERE id=?",(pid,)); db().execute("DELETE FROM comentarios WHERE post_id=?",(pid,)); db().commit(); return redirect("/ceo")
if __name__=="__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

# ===== CEO AUTO-RECONHECIDO - SEM PRECISAR INSCREVER SEMPRE =====
from datetime import timedelta
app.permanent_session_lifetime = timedelta(days=30)

# Quando faz login, fica logado 30 dias
@app.before_request
def manter_logado():
    session.permanent = True

@app.route("/ceo")
def pagina_ceo():
    if logado() == "Jeff Aihupa":
        return header() + """<div class="card" style="text-align:center;border:3px solid gold;background:#FFF0F5;">
        <div style="font-size:50px">😎</div>
        <h2 style="color:#FF5C8A">Bem-vindo, CEO Jeff Aihupa!</h2>
        <p>✅ Tu estás identificado como CEO.</p>
        <p>Não precisas criar conta de novo. A tua conta já é a de CEO.</p>
        <a href="/membros" class="btn btn-p">👥 Ver Membros</a>
        <a href="/mensagens" class="btn btn-g">💬 Ver Mensagens</a>
        </div>""" + footer()
    return header() + """<div class="card" style="text-align:center">
    <div style="font-size:50px">😎</div>
    <h2>Entrar como CEO</h2>
    <p>Se és o Jeff Aihupa, entra com o teu nome e senha de sempre.</p>
    <form action="/entrar" method="post" enctype="multipart/form-data">
    <input name="nome" class="input" value="Jeff Aihupa" readonly>
    <input name="senha" type="password" class="input" placeholder="Tua palavra-passe de CEO" required>
    <select name="genero" class="input"><option>👦 Masculino</option></select>
    <input name="telefone" class="input" placeholder="Teu telemóvel" required>
    <button class="btn btn-p" style="width:100%;background:#FF5C8A">😎 Entrar como CEO</button>
    </form>
    <p><small>O nome já vem preenchido. Só precisas da senha + telemóvel.</small></p>
    </div>""" + footer()

# ===== CEO AUTO-RECONHECIDO =====
from datetime import timedelta
app.permanent_session_lifetime = timedelta(days=30)

@app.before_request
def manter_logado():
    session.permanent = True

@app.route("/ceo")
def pagina_ceo():
    if logado() == "Jeff Aihupa":
        return header() + """<div class="card" style="text-align:center;border:3px solid gold;background:#FFF0F5;">
        <div style="font-size:50px">😎</div>
        <h2 style="color:#FF5C8A">Bem-vindo, CEO Jeff Aihupa!</h2>
        <p>✅ Tu estás identificado como CEO.</p>
        <p>Não precisas criar conta de novo.</p>
        <a href="/membros" class="btn btn-p">👥 Ver Membros</a>
        <a href="/mensagens" class="btn btn-g">💬 Ver Mensagens</a>
        </div>""" + footer()
    return header() + """<div class="card" style="text-align:center">
    <div style="font-size:50px">😎</div>
    <h2>Entrar como CEO</h2>
    <p>Se és o Jeff Aihupa, entra com o teu nome e senha de sempre.</p>
    <form action="/entrar" method="post" enctype="multipart/form-data">
    <input name="nome" class="input" value="Jeff Aihupa" readonly>
    <input name="senha" type="password" class="input" placeholder="Tua palavra-passe de CEO" required>
    <select name="genero" class="input"><option>👦 Masculino</option></select>
    <input name="telefone" class="input" placeholder="Teu telemóvel" required>
    <button class="btn btn-p" style="width:100%;background:#FF5C8A">😎 Entrar como CEO</button>
    </form>
    </div>""" + footer()

_orig_header = header
def header():
    base = _orig_header()
    if logado() == "Jeff Aihupa":
        faixa = """<div style="background:linear-gradient(90deg,gold,#FFD700);color:black;text-align:center;padding:10px;border-radius:12px;font-weight:800;margin:8px 0;">😎 CEO LOGADO - Jeff Aihupa ✅ | <a href="/ceo" style="color:black">Painel do CEO</a> | <a href="/membros" style="color:black">Membros</a></div>"""
        base = base.replace('<div id="app">', '<div id="app">' + faixa, 1)
    return base

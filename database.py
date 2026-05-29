import sqlite3, os, shutil, hashlib
from datetime import datetime, date, timedelta
from contextlib import contextmanager

import sys
_DATA_DIR = os.environ.get('SALGATERIA_DATA')
if not _DATA_DIR:
    if getattr(sys, 'frozen', False):
        _DATA_DIR = os.path.join(os.path.expanduser("~"), ".salgateria")
    else:
        _DATA_DIR = os.path.join(os.path.dirname(__file__), ".data")
try:
    os.makedirs(_DATA_DIR, exist_ok=True)
except PermissionError:
    _DATA_DIR = os.path.join(os.path.dirname(__file__), ".data")
    os.makedirs(_DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(_DATA_DIR, "salgateria.db")

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL UNIQUE, senha TEXT NOT NULL,
                nome TEXT, admin INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE, tipo TEXT NOT NULL CHECK(tipo IN ('produto','despesa','receita'))
            );
            CREATE TABLE IF NOT EXISTS fornecedores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, contato TEXT, telefone TEXT, email TEXT,
                endereco TEXT, observacao TEXT, ativo INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, categoria_id INTEGER REFERENCES categorias(id),
                preco_venda REAL NOT NULL DEFAULT 0, preco_custo REAL DEFAULT 0,
                estoque_atual REAL DEFAULT 0, estoque_minimo REAL DEFAULT 0,
                unidade TEXT DEFAULT 'un', codigo_barras TEXT, ativo INTEGER DEFAULT 1,
                custo_adicional REAL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS vendas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP, valor_total REAL NOT NULL DEFAULT 0,
                desconto REAL DEFAULT 0, forma_pagamento TEXT DEFAULT 'dinheiro',
                status TEXT DEFAULT 'concluida', cliente TEXT, observacao TEXT,
                funcionario_id INTEGER REFERENCES funcionarios(id), comissao REAL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS itens_venda (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                venda_id INTEGER NOT NULL REFERENCES vendas(id) ON DELETE CASCADE,
                produto_id INTEGER REFERENCES produtos(id), produto_nome TEXT,
                quantidade REAL NOT NULL DEFAULT 1, preco_unitario REAL NOT NULL, subtotal REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS despesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP, descricao TEXT NOT NULL,
                valor REAL NOT NULL, categoria_id INTEGER REFERENCES categorias(id),
                forma_pagamento TEXT DEFAULT 'dinheiro', pago INTEGER DEFAULT 1,
                data_vencimento DATE, data_pagamento DATE,
                fornecedor_id INTEGER REFERENCES fornecedores(id), observacao TEXT,
                recorrente INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS contas_receber (
                id INTEGER PRIMARY KEY AUTOINCREMENT, data_emissao DATE NOT NULL,
                data_vencimento DATE NOT NULL, data_recebimento DATE, descricao TEXT NOT NULL,
                valor REAL NOT NULL, valor_recebido REAL, cliente TEXT,
                status TEXT DEFAULT 'pendente', venda_id INTEGER REFERENCES vendas(id), observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS contas_pagar (
                id INTEGER PRIMARY KEY AUTOINCREMENT, data_emissao DATE NOT NULL,
                data_vencimento DATE NOT NULL, data_pagamento DATE, descricao TEXT NOT NULL,
                valor REAL NOT NULL, valor_pago REAL, categoria_id INTEGER REFERENCES categorias(id),
                fornecedor_id INTEGER REFERENCES fornecedores(id), status TEXT DEFAULT 'pendente',
                despesa_id INTEGER REFERENCES despesas(id), observacao TEXT, recorrente INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS movimentacoes_caixa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP, tipo TEXT NOT NULL CHECK(tipo IN ('entrada','saida')),
                descricao TEXT NOT NULL, valor REAL NOT NULL, categoria TEXT, forma_pagamento TEXT,
                saldo_apos REAL, venda_id INTEGER REFERENCES vendas(id),
                despesa_id INTEGER REFERENCES despesas(id), observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS funcionarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, cargo TEXT, telefone TEXT,
                salario REAL DEFAULT 0, comissao REAL DEFAULT 0,
                data_admissao DATE, data_demissao DATE,
                dias_pagamento TEXT DEFAULT '5', ativo INTEGER DEFAULT 1, observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS ponto (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                funcionario_id INTEGER REFERENCES funcionarios(id),
                data DATE NOT NULL, entrada TIME, saida TIME,
                horas REAL DEFAULT 0, observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS producao (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data DATE NOT NULL, produto_nome TEXT NOT NULL,
                quantidade REAL NOT NULL, observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS config (chave TEXT PRIMARY KEY, valor TEXT);
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('nome_empresa', 'Minha Salgateria');
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('saldo_inicial', '0');
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('endereco', '');
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('telefone', '');
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('cnpj', '');
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('comissao_padrao', '0');
            INSERT OR IGNORE INTO config (chave, valor) VALUES ('taxa_entrega_padrao', '5.00');
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, telefone TEXT, endereco TEXT, bairro TEXT,
                email TEXT, observacao TEXT, data_cadastro DATE DEFAULT (date('now')),
                ativo INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS bairros_entrega (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE, taxa REAL DEFAULT 0,
                tempo_estimado TEXT, ativo INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS motoristas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, telefone TEXT, veiculo TEXT,
                ativo INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS entregas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                venda_id INTEGER REFERENCES vendas(id),
                cliente_id INTEGER REFERENCES clientes(id),
                bairro_id INTEGER REFERENCES bairros_entrega(id),
                motorista_id INTEGER REFERENCES motoristas(id),
                data_entrega DATE, taxa_entrega REAL DEFAULT 0,
                endereco_entrega TEXT, status TEXT DEFAULT 'pendente',
                observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS caixa_abertura (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data DATE NOT NULL, hora_abertura TIME,
                valor_inicial REAL DEFAULT 0, valor_esperado REAL,
                valor_final REAL, hora_fechamento TIME,
                status TEXT DEFAULT 'aberto', observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS notas_compra (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data DATE NOT NULL, fornecedor_id INTEGER REFERENCES fornecedores(id),
                numero_nota TEXT, valor_total REAL DEFAULT 0,
                forma_pagamento TEXT DEFAULT 'dinheiro',
                observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS itens_nota_compra (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nota_id INTEGER NOT NULL REFERENCES notas_compra(id) ON DELETE CASCADE,
                produto_id INTEGER REFERENCES produtos(id),
                produto_nome TEXT, quantidade REAL NOT NULL,
                preco_unitario REAL NOT NULL, subtotal REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS lotes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto_id INTEGER NOT NULL REFERENCES produtos(id),
                quantidade REAL NOT NULL, data_validade DATE,
                data_entrada DATE DEFAULT (date('now')),
                numero_lote TEXT, observacao TEXT
            );
            CREATE TABLE IF NOT EXISTS metas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                funcionario_id INTEGER REFERENCES funcionarios(id),
                mes INTEGER NOT NULL, ano INTEGER NOT NULL,
                valor_meta REAL DEFAULT 0, valor_realizado REAL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS orcamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mes INTEGER NOT NULL, ano INTEGER NOT NULL,
                categoria TEXT NOT NULL,
                valor_previsto REAL DEFAULT 0,
                UNIQUE(mes, ano, categoria)
            );
            CREATE TABLE IF NOT EXISTS log_auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER REFERENCES usuarios(id),
                usuario_nome TEXT, acao TEXT NOT NULL,
                tabela TEXT, registro_id INTEGER,
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        # === Migrações para colunas que podem faltar ===
        migracoes = [
            "ALTER TABLE vendas ADD COLUMN funcionario_id INTEGER REFERENCES funcionarios(id)",
            "ALTER TABLE vendas ADD COLUMN comissao REAL DEFAULT 0",
            "ALTER TABLE despesas ADD COLUMN data_pagamento DATE",
            "ALTER TABLE despesas ADD COLUMN observacao TEXT",
            "ALTER TABLE produtos ADD COLUMN custo_adicional REAL DEFAULT 0",
        ]
        for sql in migracoes:
            try: conn.execute(sql)
            except sqlite3.OperationalError: pass

        senha = hashlib.sha256("admin123".encode()).hexdigest()
        conn.execute("INSERT OR IGNORE INTO usuarios (usuario,senha,nome,admin) VALUES (?,?,?,?)",
                     ("admin", senha, "Administrador", 1))

def query(query, params=(), one=False):
    with get_db() as conn:
        cur = conn.execute(query, params)
        if one:
            row = cur.fetchone()
            return dict(row) if row else None
        return [dict(r) for r in cur.fetchall()]

def execute(query, params=()):
    with get_db() as conn:
        cur = conn.execute(query, params)
        return cur.lastrowid

def moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def get_saldo_atual():
    e = query("SELECT COALESCE(SUM(valor),0) as t FROM movimentacoes_caixa WHERE tipo='entrada'", one=True)
    s = query("SELECT COALESCE(SUM(valor),0) as t FROM movimentacoes_caixa WHERE tipo='saida'", one=True)
    si = float(query("SELECT valor FROM config WHERE chave='saldo_inicial'", one=True)['valor'])
    return si + (e['t'] or 0) - (s['t'] or 0)

def get_resumo_mes(ano=None, mes=None):
    if ano is None: ano = datetime.now().year
    if mes is None: mes = datetime.now().month
    r = query("SELECT COALESCE(SUM(valor),0) as t FROM movimentacoes_caixa WHERE tipo='entrada' AND strftime('%Y-%m', data)=?", (f"{ano:04d}-{mes:02d}",), one=True)
    d = query("SELECT COALESCE(SUM(valor),0) as t FROM movimentacoes_caixa WHERE tipo='saida' AND strftime('%Y-%m', data)=?", (f"{ano:04d}-{mes:02d}",), one=True)
    v = query("SELECT COALESCE(SUM(valor_total),0) as t FROM vendas WHERE strftime('%Y-%m', data)=? AND status='concluida'", (f"{ano:04d}-{mes:02d}",), one=True)
    return {'receitas': r['t'], 'despesas': d['t'], 'vendas': v['t'], 'lucro': r['t'] - d['t']}

def registrar_movimento(tipo, descricao, valor, categoria=None, forma_pagamento=None, venda_id=None, despesa_id=None, observacao=None):
    saldo = get_saldo_atual()
    sa = saldo + valor if tipo == 'entrada' else saldo - valor
    return execute("INSERT INTO movimentacoes_caixa (tipo,descricao,valor,categoria,forma_pagamento,saldo_apos,venda_id,despesa_id,observacao) VALUES (?,?,?,?,?,?,?,?,?)",
                   (tipo, descricao, valor, categoria, forma_pagamento, sa, venda_id, despesa_id, observacao))

def get_movimentos_dia(data=None):
    if data is None: data = date.today().isoformat()
    return query("SELECT * FROM movimentacoes_caixa WHERE date(data)=? ORDER BY data DESC", (data,))

# Produtos
def listar_produtos(ativos=True):
    q = "SELECT p.*, c.nome as categoria_nome FROM produtos p LEFT JOIN categorias c ON p.categoria_id=c.id"
    if ativos: q += " WHERE p.ativo=1"
    return query(q + " ORDER BY p.nome")

def salvar_produto(d):
    if d.get('id'):
        execute("UPDATE produtos SET nome=?,categoria_id=?,preco_venda=?,preco_custo=?,estoque_atual=?,estoque_minimo=?,unidade=? WHERE id=?",
                (d['nome'], d.get('cat'), d['pv'], d.get('pc',0), d.get('est',0), d.get('min',0), d.get('un','un'), d['id']))
    else:
        return execute("INSERT INTO produtos (nome,categoria_id,preco_venda,preco_custo,estoque_atual,estoque_minimo,unidade) VALUES (?,?,?,?,?,?,?)",
                       (d['nome'], d.get('cat'), d['pv'], d.get('pc',0), d.get('est',0), d.get('min',0), d.get('un','un')))

def deletar_produto(pid):
    execute("UPDATE produtos SET ativo=0 WHERE id=?", (pid,))

# Vendas
def criar_venda(fp='dinheiro', cliente=None):
    return execute("INSERT INTO vendas (forma_pagamento, cliente) VALUES (?,?)", (fp, cliente))

def add_item_venda(venda_id, produto_id, qtd, preco):
    sub = qtd * preco
    p = query("SELECT nome FROM produtos WHERE id=?", (produto_id,), one=True)
    execute("INSERT INTO itens_venda (venda_id,produto_id,produto_nome,quantidade,preco_unitario,subtotal) VALUES (?,?,?,?,?,?)",
            (venda_id, produto_id, p['nome'], qtd, preco, sub))
    execute("UPDATE vendas SET valor_total = (SELECT COALESCE(SUM(subtotal),0) FROM itens_venda WHERE venda_id=?) WHERE id=?", (venda_id, venda_id))
    execute("UPDATE produtos SET estoque_atual = estoque_atual - ? WHERE id=?", (qtd, produto_id))

def finalizar_venda(venda_id):
    v = query("SELECT * FROM vendas WHERE id=?", (venda_id,), one=True)
    if not v: return
    execute("UPDATE vendas SET status='concluida' WHERE id=?", (venda_id,))
    registrar_movimento('entrada', f'Venda #{venda_id}', v['valor_total'], 'Vendas', v['forma_pagamento'], venda_id=venda_id)

def listar_vendas(data=None):
    q = """SELECT v.*, f.nome as funcionario_nome,
        (SELECT COUNT(*) FROM itens_venda WHERE venda_id=v.id) as itens
        FROM vendas v LEFT JOIN funcionarios f ON v.funcionario_id=f.id"""
    p = []
    if data: q += " WHERE date(v.data)=?"; p.append(data)
    return query(q + " ORDER BY v.data DESC", p)

def get_itens_venda(venda_id):
    return query("SELECT * FROM itens_venda WHERE venda_id=?", (venda_id,))

# Despesas
def salvar_despesa(d):
    if d.get('id'):
        antiga = query("SELECT * FROM despesas WHERE id=?", (d['id'],), one=True)
        execute("UPDATE despesas SET descricao=?,valor=?,categoria_id=?,forma_pagamento=?,pago=?,data_pagamento=?,observacao=? WHERE id=?",
                (d['descricao'], d['valor'], d.get('cat'), d.get('fp','dinheiro'), d.get('pago',1), d.get('data_pagamento'), d.get('obs',''), d['id']))
        if antiga:
            mov = query("SELECT id FROM movimentacoes_caixa WHERE despesa_id=?", (d['id'],), one=True)
            if d.get('pago') and not mov:
                registrar_movimento('saida', d['descricao'], d['valor'], 'Despesas', d.get('fp','dinheiro'), despesa_id=d['id'])
            elif not d.get('pago') and mov:
                execute("DELETE FROM movimentacoes_caixa WHERE id=?", (mov['id'],))
    else:
        nid = execute("INSERT INTO despesas (descricao,valor,categoria_id,forma_pagamento,pago,data_pagamento) VALUES (?,?,?,?,?,?)",
                      (d['descricao'], d['valor'], d.get('cat'), d.get('fp','dinheiro'), d.get('pago',1), d.get('data_pagamento')))
        if d.get('pago'):
            registrar_movimento('saida', d['descricao'], d['valor'], 'Despesas', d.get('fp','dinheiro'), despesa_id=nid)
        return nid

def listar_despesas():
    return query("SELECT d.*, c.nome as categoria_nome FROM despesas d LEFT JOIN categorias c ON d.categoria_id=c.id ORDER BY d.data DESC")

# Categorias
def listar_categorias(tipo=None):
    q = "SELECT * FROM categorias"
    p = []
    if tipo: q += " WHERE tipo=?"; p.append(tipo)
    return query(q + " ORDER BY nome", p)

# Fornecedores
def listar_fornecedores():
    return query("SELECT * FROM fornecedores WHERE ativo=1 ORDER BY nome")

def salvar_fornecedor(d):
    if d.get('id'):
        execute("UPDATE fornecedores SET nome=?,contato=?,telefone=?,email=? WHERE id=?",
                (d['nome'], d.get('contato'), d.get('tel'), d.get('email'), d['id']))
    else:
        return execute("INSERT INTO fornecedores (nome,contato,telefone,email) VALUES (?,?,?,?)",
                       (d['nome'], d.get('contato'), d.get('tel'), d.get('email')))

# Contas
def listar_contas_receber():
    return query("SELECT * FROM contas_receber ORDER BY data_vencimento ASC")

def criar_conta_receber(cliente, descricao, valor, dias=30):
    v = (date.today() + timedelta(days=dias)).isoformat()
    return execute("INSERT INTO contas_receber (data_emissao,data_vencimento,descricao,valor,cliente) VALUES (?,?,?,?,?)",
                   (date.today().isoformat(), v, descricao, valor, cliente))

def receber_conta(cid):
    c = query("SELECT * FROM contas_receber WHERE id=?", (cid,), one=True)
    if not c: return
    execute("UPDATE contas_receber SET status='recebido', data_recebimento=?, valor_recebido=? WHERE id=?",
            (date.today().isoformat(), c['valor'], cid))
    registrar_movimento('entrada', f'Recebimento: {c["descricao"]}', c['valor'], 'Contas a Receber')

def listar_contas_pagar():
    return query("SELECT cp.*, c.nome as categoria_nome, f.nome as fornecedor_nome FROM contas_pagar cp LEFT JOIN categorias c ON cp.categoria_id=c.id LEFT JOIN fornecedores f ON cp.fornecedor_id=f.id ORDER BY cp.data_vencimento ASC")

def criar_conta_pagar(descricao, valor, vencimento, fornecedor_id=None):
    return execute("INSERT INTO contas_pagar (data_emissao,data_vencimento,descricao,valor,fornecedor_id) VALUES (?,?,?,?,?)",
                   (date.today().isoformat(), vencimento, descricao, valor, fornecedor_id))

def pagar_conta(cid):
    c = query("SELECT * FROM contas_pagar WHERE id=?", (cid,), one=True)
    if not c: return
    execute("UPDATE contas_pagar SET status='pago', data_pagamento=?, valor_pago=? WHERE id=?",
            (date.today().isoformat(), c['valor'], cid))
    registrar_movimento('saida', f'Pagamento: {c["descricao"]}', c['valor'], 'Contas a Pagar')

def get_estoque_baixo():
    return query("SELECT * FROM produtos WHERE ativo=1 AND estoque_atual <= estoque_minimo AND estoque_minimo > 0")

def get_dre(ano, mes):
    r = query("SELECT COALESCE(SUM(valor),0) as t FROM movimentacoes_caixa WHERE tipo='entrada' AND strftime('%Y-%m', data)=?", (f"{ano:04d}-{mes:02d}",), one=True)['t']
    d = query("SELECT COALESCE(SUM(valor),0) as t FROM movimentacoes_caixa WHERE tipo='saida' AND strftime('%Y-%m', data)=?", (f"{ano:04d}-{mes:02d}",), one=True)['t']
    dc = query("SELECT COALESCE(SUM(m.valor),0) as total, m.categoria FROM movimentacoes_caixa m WHERE m.tipo='saida' AND strftime('%Y-%m', m.data)=? GROUP BY m.categoria ORDER BY total DESC", (f"{ano:04d}-{mes:02d}",))
    vp = query("SELECT iv.produto_nome, SUM(iv.quantidade) as qtd, SUM(iv.subtotal) as total FROM itens_venda iv JOIN vendas v ON iv.venda_id=v.id WHERE v.status='concluida' AND strftime('%Y-%m', v.data)=? GROUP BY iv.produto_nome ORDER BY total DESC", (f"{ano:04d}-{mes:02d}",))
    vf = query("SELECT forma_pagamento, COUNT(*) as qtd, SUM(valor_total) as total FROM vendas WHERE status='concluida' AND strftime('%Y-%m', data)=? GROUP BY forma_pagamento", (f"{ano:04d}-{mes:02d}",))
    return {'receitas': r, 'despesas': d, 'lucro': r - d, 'despesas_cat': dc, 'vendas_produto': vp, 'vendas_forma': vf}

# Funcionarios
def listar_funcionarios(ativos=True):
    q = "SELECT * FROM funcionarios"
    if ativos: q += " WHERE ativo=1"
    return query(q + " ORDER BY nome")

def salvar_funcionario(d):
    if d.get('id'):
        execute("""UPDATE funcionarios SET nome=?,cargo=?,telefone=?,salario=?,data_admissao=?,data_demissao=?,dias_pagamento=?,observacao=? WHERE id=?""",
                (d['nome'], d.get('cargo'), d.get('tel'), d.get('salario',0), d.get('admissao'), d.get('demissao'), d.get('dias_pag','5'), d.get('obs'), d['id']))
    else:
        return execute("""INSERT INTO funcionarios (nome,cargo,telefone,salario,data_admissao,dias_pagamento,observacao) VALUES (?,?,?,?,?,?,?)""",
                       (d['nome'], d.get('cargo'), d.get('tel'), d.get('salario',0), d.get('admissao') or date.today().isoformat(), d.get('dias_pag','5'), d.get('obs')))

def demitir_funcionario(fid):
    execute("UPDATE funcionarios SET ativo=0, data_demissao=? WHERE id=?", (date.today().isoformat(), fid))

# ========== USUARIOS / LOGIN ==========
def verificar_login(usuario, senha):
    senha_hash = hashlib.sha256(senha.encode()).hexdigest()
    u = query("SELECT * FROM usuarios WHERE usuario=? AND senha=?", (usuario, senha_hash), one=True)
    return u

# ========== EDIT / DELETE ==========
def deletar_movimento(mid):
    execute("DELETE FROM movimentacoes_caixa WHERE id=?", (mid,))

def deletar_despesa(did):
    d = query("SELECT * FROM despesas WHERE id=?", (did,), one=True)
    if d:
        execute("DELETE FROM movimentacoes_caixa WHERE despesa_id=?", (did,))
        execute("DELETE FROM despesas WHERE id=?", (did,))

def deletar_venda(vid):
    itens = query("SELECT * FROM itens_venda WHERE venda_id=?", (vid,))
    for item in itens:
        execute("UPDATE produtos SET estoque_atual = estoque_atual + ? WHERE id=?", (item['quantidade'], item['produto_id']))
    execute("DELETE FROM movimentacoes_caixa WHERE venda_id=?", (vid,))
    execute("DELETE FROM itens_venda WHERE venda_id=?", (vid,))
    execute("DELETE FROM vendas WHERE id=?", (vid,))

# ========== PAGAR SALARIO ==========
def pagar_salario(fid, mes, ano):
    f = query("SELECT * FROM funcionarios WHERE id=?", (fid,), one=True)
    if not f or not f['salario']: return
    desc = f"Salário {f['nome']} - {mes:02d}/{ano}"
    nid = execute("INSERT INTO despesas (descricao,valor,forma_pagamento,pago,data_vencimento) VALUES (?,?,?,?,?)",
                  (desc, f['salario'], 'pix', 1, f"{ano:04d}-{mes:02d}-{f['dias_pagamento'] or '05'}"))
    registrar_movimento('saida', desc, f['salario'], 'Salários', 'pix', despesa_id=nid)

# ========== PONTO ==========
def registrar_ponto(fid):
    hoje = date.today().isoformat()
    p = query("SELECT * FROM ponto WHERE funcionario_id=? AND data=?", (fid, hoje), one=True)
    agora = datetime.now().strftime("%H:%M")
    if not p:
        execute("INSERT INTO ponto (funcionario_id,data,entrada) VALUES (?,?,?)", (fid, hoje, agora))
    elif p and not p['saida']:
        e = datetime.strptime(p['entrada'], "%H:%M")
        s = datetime.strptime(agora, "%H:%M")
        horas = round((s - e).total_seconds() / 3600, 2)
        execute("UPDATE ponto SET saida=?, horas=? WHERE id=?", (agora, horas, p['id']))
    return not (p and p['saida'])

def listar_ponto(data=None):
    if data is None: data = date.today().isoformat()
    return query("SELECT p.*, f.nome as funcionario_nome, f.cargo FROM ponto p JOIN funcionarios f ON p.funcionario_id=f.id WHERE p.data=? ORDER BY p.entrada", (data,))

# ========== PRODUCAO ==========
def registrar_producao(produto_nome, quantidade, observacao=None):
    return execute("INSERT INTO producao (data,produto_nome,quantidade,observacao) VALUES (?,?,?,?)",
                   (date.today().isoformat(), produto_nome, quantidade, observacao))

def listar_producao(data=None):
    if data is None: data = date.today().isoformat()
    return query("SELECT * FROM producao WHERE data=? ORDER BY id", (data,))

# ========== CONFIG ==========
def get_config(chave):
    c = query("SELECT valor FROM config WHERE chave=?", (chave,), one=True)
    return c['valor'] if c else ''

def set_config(chave, valor):
    execute("INSERT OR REPLACE INTO config (chave, valor) VALUES (?,?)", (chave, valor))

# ========== BACKUP ==========
def fazer_backup():
    backup_dir = os.path.join(_DATA_DIR, "backups")
    os.makedirs(backup_dir, exist_ok=True)
    nome = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    destino = os.path.join(backup_dir, nome)
    shutil.copy2(DB_PATH, destino)
    return nome

# ========== DADOS PARA GRAFICOS ==========
def get_vendas_por_dia(ano, mes):
    return query("""SELECT strftime('%d', data) as dia, SUM(valor_total) as total
        FROM vendas WHERE status='concluida' AND strftime('%Y-%m', data)=?
        GROUP BY dia ORDER BY dia""", (f"{ano:04d}-{mes:02d}",))

def get_despesas_por_categoria_mes(ano, mes):
    return query("""SELECT d.categoria, SUM(d.valor) as total
        FROM movimentacoes_caixa d WHERE d.tipo='saida' AND strftime('%Y-%m', d.data)=?
        GROUP BY d.categoria ORDER BY total DESC""", (f"{ano:04d}-{mes:02d}",))

def get_movimentos_periodo(inicio, fim):
    return query("""SELECT * FROM movimentacoes_caixa
        WHERE date(data) >= ? AND date(data) <= ?
        ORDER BY data DESC""", (inicio, fim))

# ========== CLIENTES ==========
def listar_clientes():
    return query("SELECT * FROM clientes WHERE ativo=1 ORDER BY nome")

def salvar_cliente(d):
    if d.get('id'):
        execute("UPDATE clientes SET nome=?,telefone=?,endereco=?,bairro=?,email=?,observacao=? WHERE id=?",
                (d['nome'], d.get('tel',''), d.get('end',''), d.get('bairro',''), d.get('email',''), d.get('obs',''), d['id']))
    else:
        return execute("INSERT INTO clientes (nome,telefone,endereco,bairro,email,observacao) VALUES (?,?,?,?,?,?)",
                       (d['nome'], d.get('tel',''), d.get('end',''), d.get('bairro',''), d.get('email',''), d.get('obs','')))

# ========== DELIVERY ==========
def listar_bairros():
    return query("SELECT * FROM bairros_entrega WHERE ativo=1 ORDER BY nome")

def salvar_bairro(d):
    if d.get('id'):
        execute("UPDATE bairros_entrega SET nome=?,taxa=?,tempo_estimado=? WHERE id=?", (d['nome'], d['taxa'], d.get('tempo',''), d['id']))
    else:
        return execute("INSERT INTO bairros_entrega (nome,taxa,tempo_estimado) VALUES (?,?,?)", (d['nome'], d['taxa'], d.get('tempo','')))

def listar_motoristas():
    return query("SELECT * FROM motoristas WHERE ativo=1 ORDER BY nome")

def salvar_motorista(d):
    if d.get('id'):
        execute("UPDATE motoristas SET nome=?,telefone=?,veiculo=? WHERE id=?", (d['nome'], d.get('tel',''), d.get('veiculo',''), d['id']))
    else:
        return execute("INSERT INTO motoristas (nome,telefone,veiculo) VALUES (?,?,?)", (d['nome'], d.get('tel',''), d.get('veiculo','')))

# ========== CAIXA ==========
def abrir_caixa(valor_inicial=0):
    hoje = date.today().isoformat()
    existe = query("SELECT * FROM caixa_abertura WHERE data=? AND status='aberto'", (hoje,), one=True)
    if existe: return existe['id']
    agora = datetime.now().strftime("%H:%M")
    return execute("INSERT INTO caixa_abertura (data,hora_abertura,valor_inicial,status) VALUES (?,?,?,?)",
                   (hoje, agora, valor_inicial, 'aberto'))

def fechar_caixa(valor_final):
    hoje = date.today().isoformat()
    caixa = query("SELECT * FROM caixa_abertura WHERE data=? AND status='aberto'", (hoje,), one=True)
    if not caixa: return
    agora = datetime.now().strftime("%H:%M")
    execute("UPDATE caixa_abertura SET valor_final=?,hora_fechamento=?,status='fechado',valor_esperado=? WHERE id=?",
            (valor_final, agora, get_saldo_atual(), caixa['id']))

def get_caixa_hoje():
    return query("SELECT * FROM caixa_abertura WHERE data=? ORDER BY id DESC LIMIT 1", (date.today().isoformat(),), one=True)

# ========== COMPRAS / NOTAS ==========
def listar_notas_compra():
    return query("""SELECT n.*, f.nome as fornecedor_nome FROM notas_compra n
        LEFT JOIN fornecedores f ON n.fornecedor_id=f.id ORDER BY n.data DESC""")

def criar_nota_compra(fornecedor_id, numero_nota=None, forma_pagamento='dinheiro', observacao=None):
    return execute("INSERT INTO notas_compra (data,fornecedor_id,numero_nota,forma_pagamento,observacao) VALUES (?,?,?,?,?)",
                   (date.today().isoformat(), fornecedor_id, numero_nota, forma_pagamento, observacao))

def add_item_nota(nota_id, produto_id, produto_nome, qtd, preco):
    sub = qtd * preco
    execute("INSERT INTO itens_nota_compra (nota_id,produto_id,produto_nome,quantidade,preco_unitario,subtotal) VALUES (?,?,?,?,?,?)",
            (nota_id, produto_id, produto_nome, qtd, preco, sub))
    execute("UPDATE notas_compra SET valor_total = (SELECT COALESCE(SUM(subtotal),0) FROM itens_nota_compra WHERE nota_id=?) WHERE id=?", (nota_id, nota_id))
    execute("UPDATE produtos SET estoque_atual = estoque_atual + ?, preco_custo = ? WHERE id=?",
            (qtd, preco, produto_id))

# ========== LOTES ==========
def registrar_lote(produto_id, quantidade, data_validade=None, numero_lote=None):
    return execute("INSERT INTO lotes (produto_id,quantidade,data_validade,numero_lote) VALUES (?,?,?,?)",
                   (produto_id, quantidade, data_validade, numero_lote))

def listar_lotes(produto_id=None):
    if produto_id:
        return query("SELECT l.*, p.nome as produto_nome FROM lotes l JOIN produtos p ON l.produto_id=p.id WHERE l.produto_id=? ORDER BY data_validade", (produto_id,))
    return query("SELECT l.*, p.nome as produto_nome FROM lotes l JOIN produtos p ON l.produto_id=p.id ORDER BY data_validade")

# ========== METAS ==========
def salvar_meta(funcionario_id, mes, ano, valor_meta):
    m = query("SELECT * FROM metas WHERE funcionario_id=? AND mes=? AND ano=?", (funcionario_id, mes, ano), one=True)
    if m:
        execute("UPDATE metas SET valor_meta=? WHERE id=?", (valor_meta, m['id']))
    else:
        execute("INSERT INTO metas (funcionario_id,mes,ano,valor_meta) VALUES (?,?,?,?)", (funcionario_id, mes, ano, valor_meta))

def get_metas_mes(mes, ano):
    return query("""SELECT m.*, f.nome as funcionario_nome FROM metas m
        JOIN funcionarios f ON m.funcionario_id=f.id WHERE m.mes=? AND m.ano=?
        ORDER BY f.nome""", (mes, ano))

# ========== AUDITORIA ==========
def log_auditoria(usuario_id, usuario_nome, acao, tabela=None, registro_id=None):
    execute("INSERT INTO log_auditoria (usuario_id,usuario_nome,acao,tabela,registro_id) VALUES (?,?,?,?,?)",
            (usuario_id, usuario_nome, acao, tabela, registro_id))

# ========== ORÇAMENTOS ==========
def salvar_orcamento(mes, ano, categoria, valor_previsto):
    execute("INSERT OR REPLACE INTO orcamentos (mes,ano,categoria,valor_previsto) VALUES (?,?,?,?)",
            (mes, ano, categoria, valor_previsto))

def get_orcamentos(mes, ano):
    return query("SELECT * FROM orcamentos WHERE mes=? AND ano=? ORDER BY categoria", (mes, ano))

def get_orcamentos_vs_real(mes, ano):
    orc = query("SELECT * FROM orcamentos WHERE mes=? AND ano=?", (mes, ano))
    # get actual spending by category from movimentacoes_caixa where tipo='saida'
    real = query("""SELECT COALESCE(categoria, 'Sem categoria') as cat, COALESCE(SUM(valor),0) as total
        FROM movimentacoes_caixa WHERE tipo='saida' AND strftime('%Y-%m', data)=?
        GROUP BY cat""", (f"{ano:04d}-{mes:02d}",))
    real_dict = {r['cat']: r['total'] for r in real}
    result = []
    for o in orc:
        result.append({
            'categoria': o['categoria'],
            'previsto': o['valor_previsto'],
            'real': real_dict.get(o['categoria'], 0),
        })
    # add categories with spending but no budget
    for r in real:
        if r['cat'] not in [x['categoria'] for x in result]:
            result.append({'categoria': r['cat'], 'previsto': 0, 'real': r['total']})
    return result

# ========== LUCRO POR PRODUTO ==========
def get_lucro_produtos(mes, ano):
    return query("""SELECT p.id, p.nome,
        COALESCE(SUM(iv.quantidade),0) as qtd_vendida,
        COALESCE(SUM(iv.subtotal),0) as total_vendas,
        p.preco_custo,
        (COALESCE(SUM(iv.subtotal),0) - (COALESCE(SUM(iv.quantidade),0) * p.preco_custo)) as lucro_bruto
        FROM produtos p
        LEFT JOIN itens_venda iv ON iv.produto_id=p.id
        LEFT JOIN vendas v ON iv.venda_id=v.id AND strftime('%Y-%m', v.data)=? AND v.status='concluida'
        WHERE p.ativo=1
        GROUP BY p.id ORDER BY lucro_bruto DESC""", (f"{ano:04d}-{mes:02d}",))

# ========== PRODUCAO VS VENDAS ==========
def get_producao_vs_vendas(data_inicio, data_fim):
    prod = query("""SELECT produto_nome, SUM(quantidade) as total
        FROM producao WHERE data>=? AND data<=?
        GROUP BY produto_nome""", (data_inicio, data_fim))
    vend = query("""SELECT iv.produto_nome, SUM(iv.quantidade) as total
        FROM itens_venda iv JOIN vendas v ON iv.venda_id=v.id
        WHERE v.status='concluida' AND v.data>=? AND v.data<=?
        GROUP BY iv.produto_nome""", (data_inicio, data_fim))
    return prod, vend

# ========== HISTORICO VENDAS FUNCIONARIO ==========
def get_vendas_funcionario(fid, mes, ano):
    return query("SELECT * FROM vendas WHERE funcionario_id=? AND strftime('%Y-%m', data)=? AND status='concluida' ORDER BY data", (fid, f"{ano:04d}-{mes:02d}"))

# ========== ATUALIZAR COMISSAO VENDA ==========
def atualizar_comissao_venda(venda_id):
    v = query("SELECT * FROM vendas WHERE id=?", (venda_id,), one=True)
    if not v or not v['funcionario_id']: return
    f = query("SELECT * FROM funcionarios WHERE id=?", (v['funcionario_id'],), one=True)
    if not f or not f['comissao']: return
    comissao_valor = v['valor_total'] * (f['comissao'] / 100)
    execute("UPDATE vendas SET comissao=? WHERE id=?", (comissao_valor, venda_id))

# ========== CSV EXPORT ==========
def exportar_csv(tabela, filtros=None):
    if tabela == 'vendas':
        return query("""SELECT v.id, v.data, v.valor_total, v.forma_pagamento, v.status,
            f.nome as funcionario FROM vendas v LEFT JOIN funcionarios f ON v.funcionario_id=f.id
            ORDER BY v.data DESC""")
    elif tabela == 'movimentos':
        return query("""SELECT * FROM movimentacoes_caixa ORDER BY data DESC""")
    elif tabela == 'produtos':
        return listar_produtos()
    return []

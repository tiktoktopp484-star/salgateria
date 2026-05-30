from flask import Flask, render_template, request, redirect, url_for, jsonify, session, Response, send_from_directory
from functools import wraps
from database import *
from datetime import date, datetime
import csv, io, json, os

app = Flask(__name__)
app.secret_key = 'salgateria2026'

init_db()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'usuario_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('usuario_admin'):
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated

@app.context_processor
def inject_globals():
    return {
        'saldo': get_saldo_atual(),
        'nome_empresa': get_config('nome_empresa'),
        'moeda': moeda,
        'query': query,
        'execute': execute,
        'date': date,
        'datetime': datetime,
        'now': datetime.now(),
        'session': session,
        'get_config': get_config,
    }

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = verificar_login(request.form['usuario'], request.form['senha'])
        if u:
            session['usuario_id'] = u['id']
            session['usuario_nome'] = u['nome']
            session['usuario_admin'] = u['admin']
            log_auditoria(u['id'], u['nome'], 'login')
            return redirect(url_for('dashboard'))
        return render_template('login.html', erro='Usuário ou senha inválidos')
    return render_template('login.html')

@app.route('/privacidade')
def privacidade():
    return render_template('privacidade.html')

@app.route('/logout')
def logout():
    if 'usuario_id' in session:
        log_auditoria(session['usuario_id'], session['usuario_nome'], 'logout')
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def dashboard():
    a, m = datetime.now().year, datetime.now().month
    resumo = get_resumo_mes(a, m)
    eb = get_estoque_baixo()
    cr = query("SELECT COUNT(*) as q FROM contas_receber WHERE status='pendente'", one=True)
    cp = query("SELECT COUNT(*) as q FROM contas_pagar WHERE status='pendente' OR status='atrasado'", one=True)
    vendas_dia = get_vendas_por_dia(a, m)
    desp_cat = get_despesas_por_categoria_mes(a, m)
    caixa = get_caixa_hoje()
    metas = get_metas_mes(m, a)
    orc = get_orcamentos_vs_real(m, a)
    orc_total_prev = sum(o['previsto'] for o in orc)
    orc_total_real = sum(o['real'] for o in orc)
    return render_template('dashboard.html', resumo=resumo, estoque_baixo=eb,
                         contas_pend=(cr['q'] or 0) + (cp['q'] or 0),
                         vendas_dia=vendas_dia, desp_cat=desp_cat, ano=a, mes=m,
                         caixa=caixa, metas=metas, orcamentos=orc,
                         orc_total_prev=orc_total_prev, orc_total_real=orc_total_real)

@app.route('/fluxo_caixa')
@login_required
def fluxo_caixa():
    ini = request.args.get('inicio', date.today().isoformat())
    fim = request.args.get('fim', date.today().isoformat())
    movs = get_movimentos_periodo(ini, fim)
    return render_template('fluxo_caixa.html', movs=movs, inicio=ini, fim=fim)

@app.route('/fluxo_caixa/add', methods=['POST'])
@login_required
def fluxo_caixa_add():
    registrar_movimento(request.form['tipo'], request.form['descricao'],
                       float(request.form['valor']), categoria=request.form.get('categoria'))
    return redirect(url_for('fluxo_caixa'))

@app.route('/fluxo_caixa/delete/<int:mid>')
@login_required
def fluxo_caixa_delete(mid):
    deletar_movimento(mid)
    return redirect(request.referrer or url_for('fluxo_caixa'))

@app.route('/vendas')
@login_required
def vendas():
    prods = listar_produtos()
    funcs = listar_funcionarios()
    cats = listar_categorias('produto')
    clientes = listar_clientes()
    vendas = listar_vendas()
    return render_template('vendas.html', produtos=prods, vendas=vendas,
                         funcionarios=funcs, categorias=cats, clientes=clientes)

@app.route('/vendas/nova', methods=['POST'])
@login_required
def vendas_nova():
    fp = request.form.get('forma_pagamento', 'dinheiro')
    cliente_nome = request.form.get('cliente_nome', '')
    v = criar_venda(fp, cliente_nome)
    itens = json.loads(request.form.get('itens', '[]'))
    for item in itens:
        add_item_venda(v, item['id'], item['qtd'], item['preco'])
    if request.form.get('finalizar'):
        desconto = float(request.form.get('desconto', 0) or 0)
        if desconto > 0:
            execute("UPDATE vendas SET desconto=? WHERE id=?", (desconto, v))
            vt = query("SELECT valor_total FROM vendas WHERE id=?", (v,), one=True)
            execute("UPDATE vendas SET valor_total = valor_total - ? WHERE id=?", (desconto, v))
        execute("UPDATE vendas SET funcionario_id=? WHERE id=?",
                (int(request.form['funcionario']) if request.form.get('funcionario') else None, v))
        if request.form.get('cliente_id'):
            execute("UPDATE vendas SET cliente=? WHERE id=?", (
                query("SELECT nome FROM clientes WHERE id=?", (request.form['cliente_id'],), one=True)['nome'], v))
        finalizar_venda(v)
        atualizar_comissao_venda(v)
        if request.form.get('cliente_id') and fp == 'fiado':
            c = query("SELECT * FROM clientes WHERE id=?", (request.form['cliente_id'],), one=True)
            criar_conta_receber(c['nome'], f"Venda #{v}", float(query("SELECT valor_total FROM vendas WHERE id=?", (v,), one=True)['valor']))
        log_auditoria(session['usuario_id'], session['usuario_nome'], 'venda_criada', 'vendas', v)
    return redirect(url_for('vendas'))

@app.route('/vendas/delete/<int:vid>')
@login_required
def vendas_delete(vid):
    deletar_venda(vid)
    return redirect(url_for('vendas'))

@app.route('/vendas/items/<int:venda_id>')
@login_required
def vendas_items(venda_id):
    return jsonify(get_itens_venda(venda_id))

@app.route('/vendas/comprovante/<int:vid>')
@login_required
def vendas_comprovante(vid):
    v = query("SELECT * FROM vendas WHERE id=?", (vid,), one=True)
    itens = get_itens_venda(vid)
    return render_template('comprovante.html', venda=v, itens=itens)

@app.route('/estoque')
@login_required
def estoque():
    prods = listar_produtos()
    return render_template('estoque.html', produtos=prods)

@app.route('/estoque/update/<int:pid>', methods=['POST'])
@login_required
def estoque_update(pid):
    p = query("SELECT * FROM produtos WHERE id=?", (pid,), one=True)
    if p:
        salvar_produto({'id': pid, 'nome': p['nome'], 'cat': p['categoria_id'],
                       'pv': p['preco_venda'], 'pc': p['preco_custo'],
                       'est': float(request.form['estoque']),
                       'min': float(request.form.get('minimo', 0)),
                       'un': p['unidade']})
    return redirect(url_for('estoque'))

@app.route('/despesas')
@login_required
def despesas():
    cats = listar_categorias('despesa')
    desps = listar_despesas()
    return render_template('despesas.html', categorias=cats, despesas=desps)

@app.route('/despesas/add', methods=['POST'])
@login_required
def despesas_add():
    salvar_despesa({
        'descricao': request.form['descricao'],
        'valor': float(request.form['valor']),
        'cat': int(request.form['categoria']) if request.form.get('categoria') else None,
        'fp': request.form.get('forma_pagamento', 'dinheiro'),
        'pago': 1 if request.form.get('pago') else 0,
        'data_pagamento': request.form.get('data_pagamento') or None,
    })
    return redirect(url_for('despesas'))

@app.route('/despesas/edit/<int:did>', methods=['POST'])
@login_required
def despesas_edit(did):
    salvar_despesa({
        'id': did,
        'descricao': request.form['descricao'],
        'valor': float(request.form['valor']),
        'cat': int(request.form['categoria']) if request.form.get('categoria') else None,
        'fp': request.form.get('forma_pagamento', 'dinheiro'),
        'pago': 1 if request.form.get('pago') else 0,
        'data_pagamento': request.form.get('data_pagamento') or None,
    })
    return redirect(url_for('despesas'))

@app.route('/despesas/delete/<int:did>')
@login_required
def despesas_delete(did):
    deletar_despesa(did)
    return redirect(url_for('despesas'))

@app.route('/categoria/add', methods=['POST'])
@login_required
def categoria_add():
    execute("INSERT INTO categorias (nome,tipo) VALUES (?,?)",
            (request.form['nome'], request.form['tipo']))
    return redirect(request.referrer or url_for('produtos'))

@app.route('/produtos')
@login_required
def produtos():
    cats = listar_categorias('produto')
    prods = listar_produtos()
    return render_template('produtos.html', categorias=cats, produtos=prods)

@app.route('/produtos/edit/<int:pid>', methods=['POST'])
@login_required
def produtos_edit(pid):
    salvar_produto({
        'id': pid, 'nome': request.form['nome'],
        'cat': int(request.form['categoria']) if request.form.get('categoria') else None,
        'pv': float(request.form['preco_venda']),
        'pc': float(request.form.get('preco_custo', 0) or 0),
        'est': float(request.form.get('estoque', 0) or 0),
        'min': float(request.form.get('minimo', 0) or 0),
        'un': request.form.get('unidade', 'un'),
    })
    return redirect(url_for('produtos'))

@app.route('/produtos/delete/<int:pid>')
@login_required
def produtos_delete(pid):
    deletar_produto(pid)
    return redirect(url_for('produtos'))

@app.route('/produtos/add', methods=['POST'])
@login_required
def produtos_add():
    salvar_produto({
        'nome': request.form['nome'],
        'cat': int(request.form['categoria']) if request.form.get('categoria') else None,
        'pv': float(request.form['preco_venda']),
        'pc': float(request.form.get('preco_custo', 0) or 0),
        'est': float(request.form.get('estoque', 0) or 0),
        'min': float(request.form.get('minimo', 0) or 0),
        'un': request.form.get('unidade', 'un'),
    })
    return redirect(url_for('produtos'))

@app.route('/fornecedores')
@login_required
def fornecedores():
    forns = listar_fornecedores()
    return render_template('fornecedores.html', fornecedores=forns)

@app.route('/fornecedores/add', methods=['POST'])
@login_required
def fornecedores_add():
    salvar_fornecedor({
        'nome': request.form['nome'], 'contato': request.form.get('contato'),
        'tel': request.form.get('telefone'), 'email': request.form.get('email'),
    })
    return redirect(url_for('fornecedores'))

@app.route('/funcionarios')
@login_required
def funcionarios():
    funcs = listar_funcionarios()
    m = int(request.args.get('mes', datetime.now().month))
    a = int(request.args.get('ano', datetime.now().year))
    metas = get_metas_mes(m, a)
    return render_template('funcionarios.html', funcionarios=funcs, mes=m, ano=a, metas=metas)

@app.route('/funcionarios/add', methods=['POST'])
@login_required
def funcionarios_add():
    salvar_funcionario({
        'nome': request.form['nome'], 'cargo': request.form.get('cargo'),
        'tel': request.form.get('telefone'),
        'salario': float(request.form.get('salario', 0) or 0),
        'comissao': float(request.form.get('comissao', 0) or 0),
        'admissao': request.form.get('admissao') or date.today().isoformat(),
        'dias_pag': request.form.get('dias_pagamento', '5'),
        'obs': request.form.get('observacao'),
    })
    return redirect(url_for('funcionarios'))

@app.route('/funcionarios/demitir/<int:fid>')
@login_required
def funcionarios_demitir(fid):
    demitir_funcionario(fid)
    return redirect(url_for('funcionarios'))

@app.route('/funcionarios/pagar/<int:fid>')
@login_required
def funcionarios_pagar(fid):
    m = int(request.args.get('mes', datetime.now().month))
    a = int(request.args.get('ano', datetime.now().year))
    pagar_salario(fid, m, a)
    return redirect(url_for('funcionarios'))

@app.route('/funcionarios/vendas/<int:fid>')
@login_required
def funcionarios_vendas(fid):
    m = int(request.args.get('mes', datetime.now().month))
    a = int(request.args.get('ano', datetime.now().year))
    f = query("SELECT * FROM funcionarios WHERE id=?", (fid,), one=True)
    vendas = get_vendas_funcionario(fid, m, a)
    return render_template('funcionario_vendas.html', funcionario=f, vendas=vendas, mes=m, ano=a)

@app.route('/funcionarios/meta', methods=['POST'])
@login_required
def funcionarios_meta():
    salvar_meta(int(request.form['funcionario_id']), int(request.form['mes']),
               int(request.form['ano']), float(request.form['valor_meta']))
    return redirect(url_for('funcionarios'))

@app.route('/contas')
@login_required
def contas():
    cr = listar_contas_receber()
    cp = listar_contas_pagar()
    cats = listar_categorias('despesa')
    forns = listar_fornecedores()
    return render_template('contas.html', contas_receber=cr, contas_pagar=cp,
                         categorias=cats, fornecedores=forns)

@app.route('/contas/receber/add', methods=['POST'])
@login_required
def contas_receber_add():
    criar_conta_receber(request.form['cliente'], request.form['descricao'],
                       float(request.form['valor']))
    return redirect(url_for('contas'))

@app.route('/contas/receber/<int:cid>')
@login_required
def contas_receber_pagar(cid):
    receber_conta(cid)
    return redirect(url_for('contas'))

@app.route('/contas/pagar/add', methods=['POST'])
@login_required
def contas_pagar_add():
    criar_conta_pagar(request.form['descricao'], float(request.form['valor']),
                     request.form['vencimento'],
                     int(request.form['fornecedor']) if request.form.get('fornecedor') else None)
    return redirect(url_for('contas'))

@app.route('/contas/pagar/<int:cid>')
@login_required
def contas_pagar_pagar(cid):
    pagar_conta(cid)
    return redirect(url_for('contas'))

@app.route('/relatorios')
@login_required
def relatorios():
    a = int(request.args.get('ano', datetime.now().year))
    m = int(request.args.get('mes', datetime.now().month))
    dre = get_dre(a, m)
    vendas_dia = get_vendas_por_dia(a, m)
    desp_cat = get_despesas_por_categoria_mes(a, m)
    lucro_prod = get_lucro_produtos(m, a)
    return render_template('relatorios.html', dre=dre, ano=a, mes=m,
                         anos=range(datetime.now().year-3, datetime.now().year+1),
                         vendas_dia=vendas_dia, desp_cat=desp_cat, lucro_prod=lucro_prod)

@app.route('/relatorios/producao_vs_vendas')
@login_required
def relatorios_producao_vs_vendas():
    ini = request.args.get('inicio', date.today().isoformat())
    fim = request.args.get('fim', date.today().isoformat())
    prod, vend = get_producao_vs_vendas(ini, fim)
    return render_template('relatorio_producao_vendas.html', producao=prod, vendas=vend, inicio=ini, fim=fim)

@app.route('/exportar/<tabela>')
@login_required
def exportar(tabela):
    dados = exportar_csv(tabela)
    if not dados: return redirect(url_for('relatorios'))
    output = io.StringIO()
    w = csv.writer(output)
    if dados:
        w.writerow(dados[0].keys())
        for d in dados:
            w.writerow(d.values())
    return Response(output.getvalue(), mimetype='text/csv',
                   headers={"Content-Disposition": f"attachment;filename={tabela}_{date.today().isoformat()}.csv"})

@app.route('/configuracoes', methods=['GET', 'POST'])
@login_required
def configuracoes():
    if request.method == 'POST':
        for chave in ['nome_empresa', 'endereco', 'telefone', 'cnpj', 'comissao_padrao', 'taxa_entrega_padrao']:
            set_config(chave, request.form.get(chave, ''))
        return redirect(url_for('configuracoes'))
    configs = {c['chave']: c['valor'] for c in query("SELECT * FROM config")}
    return render_template('configuracoes.html', configs=configs)

@app.route('/producao')
@login_required
def producao():
    data = request.args.get('data', date.today().isoformat())
    prods = listar_producao(data)
    return render_template('producao.html', producoes=prods, data=data)

@app.route('/producao/add', methods=['POST'])
@login_required
def producao_add():
    registrar_producao(request.form['produto'], float(request.form['quantidade']),
                      request.form.get('observacao'))
    return redirect(url_for('producao'))

@app.route('/ponto')
@login_required
def ponto():
    data = request.args.get('data', date.today().isoformat())
    pontos = listar_ponto(data)
    funcs = listar_funcionarios()
    return render_template('ponto.html', pontos=pontos, funcionarios=funcs, data=data)

@app.route('/ponto/mensal')
@login_required
def ponto_mensal():
    m = int(request.args.get('mes', datetime.now().month))
    a = int(request.args.get('ano', datetime.now().year))
    dados = query("""SELECT f.id, f.nome,
        COUNT(p.id) as dias_trabalhados,
        COALESCE(SUM(p.horas),0) as total_horas
        FROM funcionarios f
        LEFT JOIN ponto p ON p.funcionario_id=f.id
        AND strftime('%Y-%m', p.data)=? AND p.horas > 0
        WHERE f.ativo=1
        GROUP BY f.id ORDER BY f.nome""", (f"{a:04d}-{m:02d}",))
    return render_template('ponto_mensal.html', dados=dados, mes=m, ano=a)

@app.route('/ponto/registrar/<int:fid>')
@login_required
def ponto_registrar(fid):
    registrar_ponto(fid)
    return redirect(url_for('ponto'))

@app.route('/backup')
@login_required
def backup():
    nome = fazer_backup()
    return f'<script>alert("Backup: {nome}");window.location.href="{url_for("configuracoes")}";</script>'

@app.route('/clientes')
@login_required
def clientes():
    clientes = listar_clientes()
    return render_template('clientes.html', clientes=clientes)

@app.route('/clientes/add', methods=['POST'])
@login_required
def clientes_add():
    salvar_cliente({
        'nome': request.form['nome'], 'tel': request.form.get('telefone'),
        'end': request.form.get('endereco'), 'bairro': request.form.get('bairro'),
        'email': request.form.get('email'), 'obs': request.form.get('observacao'),
    })
    return redirect(url_for('clientes'))

@app.route('/clientes/edit/<int:cid>', methods=['POST'])
@login_required
def clientes_edit(cid):
    salvar_cliente({
        'id': cid, 'nome': request.form['nome'], 'tel': request.form.get('telefone'),
        'end': request.form.get('endereco'), 'bairro': request.form.get('bairro'),
        'email': request.form.get('email'), 'obs': request.form.get('observacao'),
    })
    return redirect(url_for('clientes'))

@app.route('/clientes/delete/<int:cid>')
@login_required
def clientes_delete(cid):
    execute("UPDATE clientes SET ativo=0 WHERE id=?", (cid,))
    return redirect(url_for('clientes'))

@app.route('/delivery')
@login_required
def delivery():
    bairros = listar_bairros()
    motoristas = listar_motoristas()
    return render_template('delivery.html', bairros=bairros, motoristas=motoristas)

@app.route('/delivery/bairro/add', methods=['POST'])
@login_required
def delivery_bairro_add():
    salvar_bairro({'nome': request.form['nome'], 'taxa': float(request.form.get('taxa', 0)),
                  'tempo': request.form.get('tempo_estimado')})
    return redirect(url_for('delivery'))

@app.route('/delivery/motorista/add', methods=['POST'])
@login_required
def delivery_motorista_add():
    salvar_motorista({'nome': request.form['nome'], 'tel': request.form.get('telefone'),
                     'veiculo': request.form.get('veiculo')})
    return redirect(url_for('delivery'))

@app.route('/caixa')
@login_required
def caixa():
    caixa = get_caixa_hoje()
    historico = query("SELECT * FROM caixa_abertura ORDER BY data DESC LIMIT 30")
    return render_template('caixa.html', caixa=caixa, historico=historico)

@app.route('/caixa/abrir', methods=['POST'])
@login_required
def caixa_abrir():
    abrir_caixa(float(request.form.get('valor_inicial', 0)))
    return redirect(url_for('caixa'))

@app.route('/caixa/fechar', methods=['POST'])
@login_required
def caixa_fechar():
    fechar_caixa(float(request.form.get('valor_final', 0)))
    return redirect(url_for('caixa'))

@app.route('/compras')
@login_required
def compras():
    notas = listar_notas_compra()
    forns = listar_fornecedores()
    prods = listar_produtos()
    return render_template('compras.html', notas=notas, fornecedores=forns, produtos=prods)

@app.route('/compras/add', methods=['POST'])
@login_required
def compras_add():
    nid = criar_nota_compra(int(request.form['fornecedor_id']) if request.form.get('fornecedor_id') else None,
                           request.form.get('numero_nota'), request.form.get('forma_pagamento'))
    itens = json.loads(request.form.get('itens', '[]'))
    for item in itens:
        p = query("SELECT * FROM produtos WHERE id=?", (item['id'],), one=True)
        add_item_nota(nid, item['id'], p['nome'], item['qtd'], item['preco'])
        if request.form.get('data_validade'):
            registrar_lote(item['id'], item['qtd'], request.form['data_validade'])
    return redirect(url_for('compras'))

@app.route('/lotes')
@login_required
def lotes():
    lotes = listar_lotes()
    prods = listar_produtos()
    return render_template('lotes.html', lotes=lotes, produtos=prods)

@app.route('/lotes/add', methods=['POST'])
@login_required
def lotes_add():
    registrar_lote(int(request.form['produto_id']), float(request.form['quantidade']),
                  request.form.get('data_validade'), request.form.get('numero_lote'))
    return redirect(url_for('lotes'))

@app.route('/pdv')
@login_required
def pdv():
    prods = listar_produtos()
    cats = listar_categorias('produto')
    return render_template('pdv.html', produtos=prods, categorias=cats)

@app.route('/cardapio')
@login_required
def cardapio():
    prods = query("SELECT p.*, c.nome as categoria_nome FROM produtos p LEFT JOIN categorias c ON p.categoria_id=c.id WHERE p.ativo=1 ORDER BY c.nome, p.nome")
    cats = query("SELECT DISTINCT c.id, c.nome FROM produtos p JOIN categorias c ON p.categoria_id=c.id WHERE p.ativo=1 ORDER BY c.nome")
    return render_template('cardapio.html', produtos=prods, categorias=cats)

@app.route('/assets/<path:filename>')
def serve_asset(filename):
    assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
    return send_from_directory(assets_dir, filename)

@app.route('/manifest.json')
def manifest():
    return jsonify({
        "name": get_config('nome_empresa'),
        "short_name": "Salgateria",
        "description": "Sistema de gestão para salgateria",
        "start_url": "/",
        "display": "standalone",
        "orientation": "any",
        "theme_color": "#1e293b",
        "background_color": "#0f172a",
        "categories": ["business", "productivity"],
        "icons": [
            {"src": url_for('serve_asset', filename='icon-192.png'), "sizes": "192x192", "type": "image/png"},
            {"src": url_for('serve_asset', filename='icon-512.png'), "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
        ]
    })

@app.route('/sw.js')
def sw():
    return Response("""self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => e.respondWith(
    fetch(e.request).catch(() => caches.match(e.request))
));""", mimetype='application/javascript')

@app.route('/orcamento', methods=['GET', 'POST'])
@login_required
def orcamento():
    m = int(request.args.get('mes', datetime.now().month))
    a = int(request.args.get('ano', datetime.now().year))
    if request.method == 'POST':
        cats = request.form.getlist('categoria[]')
        vals = request.form.getlist('valor[]')
        for cat, val in zip(cats, vals):
            if val:
                salvar_orcamento(m, a, cat, float(val))
        return redirect(url_for('orcamento', mes=m, ano=a))
    orc = get_orcamentos_vs_real(m, a)
    return render_template('orcamento.html', orcamentos=orc, mes=m, ano=a)

@app.route('/metas')
@login_required
def metas():
    m = int(request.args.get('mes', datetime.now().month))
    a = int(request.args.get('ano', datetime.now().year))
    dados = get_metas_mes(m, a)
    return render_template('metas.html', metas=dados, mes=m, ano=a)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

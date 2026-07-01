"""
=======================================================================
  CONTROLE DE ESTOQUE  –  SA2
  Evolução da Situação de Aprendizagem 1
-----------------------------------------------------------------------
  Evoluções em relação à SA1
  ───────────────────────────
  1. MATRIZ (lista de listas)
     - `d['historico']` armazena cada movimento como uma lista:
       [data_hora, id, codigo, nome, tipo, quantidade, saldo]
     - Cada célula é acessada por dois índices: historico[linha][coluna]
     - Utilizada para exibição tabular, filtragem e exportação.

  2. DICIONÁRIOS como entidade principal
     - Produtos continuam representados por dicionários (mantido da SA1).
     - NOVO: `d['fornecedores']` é um dicionário de dicionários; cada
       chave é o código do fornecedor e o valor contém nome, contato,
       cidade e data de cadastro.
     - Produtos agora referenciam fornecedores via chave do dicionário.

  3. BIBLIOTECAS NATIVAS
     - `datetime` → carimbos de data/hora em movimentos e cadastros.
     - `csv`      → exportação do histórico para arquivo .csv.
     - `statistics` → cálculo de média, mediana e desvio-padrão
                      das quantidades em estoque (Relatório).
     - `json` e `os` já existiam na SA1 e foram mantidos.

  4. NOVAS FUNCIONALIDADES
     - Histórico de movimentos (entrada, saída, estoque inicial).
     - Gerenciamento de fornecedores.
     - Estatísticas de estoque no Relatório.
     - Exportação do histórico para CSV.
=======================================================================
Teste de requeste de pull para o GitHub Classroom (SA2) – 2024-06-10
"""

import json, os, csv, statistics
from datetime import datetime

ARQUIVO          = 'estoque.json'
ARQUIVO_CSV      = 'historico_movimentos.csv'
G = '\033[92m'; R = '\033[91m'; Y = '\033[93m'; B = '\033[94m'; X = '\033[0m'

# Colunas da matriz de histórico (constantes para acesso legível)
COL_DATA   = 0
COL_ID     = 1
COL_CODIGO = 2
COL_NOME   = 3
COL_TIPO   = 4
COL_QTD    = 5
COL_SALDO  = 6

# ── Persistência ───────────────────────────────────────────────────────────────

def carregar():
    """Carrega dados do JSON; retrocompatível com arquivos da SA1."""
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, encoding='utf-8') as f:
            dados = json.load(f)
        # Garante chaves novas para arquivos antigos
        dados.setdefault('historico',    [])   # matriz de movimentos
        dados.setdefault('fornecedores', {})   # dicionário de fornecedores
        return dados
    return {
        "produtos":     [],
        "proximo_id":   1,
        "historico":    [],   # ← MATRIZ: lista de listas
        "fornecedores": {}    # ← DICIONÁRIO de entidades
    }

def salvar(d):
    with open(ARQUIVO, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

# ── Helpers ────────────────────────────────────────────────────────────────────

def limpar():
    os.system('cls' if os.name == 'nt' else 'clear')

def cabecalho(titulo):
    limpar()
    print(f"\n{B}{'─'*50}")
    print(f"  📦  {titulo}")
    print(f"{'─'*50}{X}\n")

def pausar():
    input(f"\n{B}  [ENTER para continuar]{X}")

def num(campo, tipo=float, minimo=0):
    while True:
        try:
            v = tipo(input(f"  {campo}: "))
            if v >= minimo:
                return v
            print(f"  {R}Mínimo: {minimo}{X}")
        except ValueError:
            print(f"  {R}Número inválido.{X}")

def achar(d, pid):
    return next((p for p in d['produtos'] if p['id'] == pid), None)

def agora():
    """Retorna data/hora atual formatada – usa biblioteca datetime."""
    return datetime.now().strftime('%d/%m/%Y %H:%M:%S')

# ── Matriz: histórico de movimentos ────────────────────────────────────────────

def registrar_movimento(d, produto, tipo, qtd, saldo):
    """
    Adiciona uma linha à MATRIZ d['historico'].
    Estrutura de cada linha (7 colunas):
      [data_hora, id, codigo, nome, tipo, quantidade, saldo]
    Acesso posterior: historico[i][COL_TIPO], historico[i][COL_SALDO], etc.
    """
    linha = [
        agora(),            # COL_DATA   = 0  → datetime (biblioteca nativa)
        produto['id'],      # COL_ID     = 1
        produto['codigo'],  # COL_CODIGO = 2
        produto['nome'],    # COL_NOME   = 3
        tipo,               # COL_TIPO   = 4  (ENTRADA / SAÍDA / INICIAL)
        qtd,                # COL_QTD    = 5
        saldo               # COL_SALDO  = 6
    ]
    d['historico'].append(linha)  # lista de listas → matriz

# ── Funcionalidades ────────────────────────────────────────────────────────────

def cadastrar(d):
    cabecalho("CADASTRAR PRODUTO")
    cod = input("  Código: ").strip()
    if any(p['codigo'] == cod for p in d['produtos']):
        print(f"  {R}Código já existe!{X}"); pausar(); return

    # Exibe fornecedores (dicionário) para seleção
    fornecedor_sel = None
    if d['fornecedores']:
        print(f"\n  {B}Fornecedores disponíveis:{X}")
        for chave, forn in d['fornecedores'].items():
            # Acesso por chave do dicionário
            print(f"    {B}[{chave}]{X}  {forn['nome']}  –  {forn['cidade']}")
        entrada_forn = input("\n  Código do fornecedor (vazio = nenhum): ").strip().upper()
        if entrada_forn in d['fornecedores']:
            fornecedor_sel = entrada_forn

    # Produto representado como dicionário (evoluído com novos campos)
    qtd_inicial = num("Quantidade inicial", int)
    produto = {
        "id":          d['proximo_id'],
        "codigo":      cod,
        "nome":        input("  Nome: ").strip(),
        "preco":       num("Preço (R$)"),
        "quantidade":  qtd_inicial,
        "minimo":      num("Estoque mínimo", int),
        "fornecedor":  fornecedor_sel,          # chave do dict fornecedores
        "cadastrado":  agora(),                 # datetime (biblioteca nativa)
    }
    d['produtos'].append(produto)
    d['proximo_id'] += 1

    # Registra quantidade inicial na matriz de histórico
    if qtd_inicial > 0:
        registrar_movimento(d, produto, 'INICIAL', qtd_inicial, qtd_inicial)

    salvar(d)
    print(f"\n  {G}✔  Produto cadastrado com sucesso!{X}")
    pausar()

def listar(d):
    cabecalho("PRODUTOS")
    if not d['produtos']:
        print(f"  {Y}Nenhum produto cadastrado.{X}"); pausar(); return

    print(f"  {'ID':<4} {'CÓD':<9} {'NOME':<22} {'QTD':>5}  {'PREÇO':>9}  {'FORNECEDOR'}")
    print(f"  {'─'*65}")
    for p in d['produtos']:
        cor = G if p['quantidade'] > p['minimo'] else (Y if p['quantidade'] > 0 else R)
        alerta = ' ⚠' if p['quantidade'] <= p['minimo'] else ''
        # Acessa o nome do fornecedor pelo dicionário via chave armazenada no produto
        forn_nome = ''
        if p.get('fornecedor') and p['fornecedor'] in d['fornecedores']:
            forn_nome = d['fornecedores'][p['fornecedor']]['nome'][:12]
        print(f"  {p['id']:<4} {p['codigo']:<9} {p['nome'][:21]:<22} "
              f"{cor}{p['quantidade']:>5}{X}{alerta:2}  R$ {p['preco']:>7.2f}  {forn_nome}")
    pausar()

def entrada(d):
    cabecalho("ENTRADA DE ESTOQUE")
    listar(d)
    cabecalho("ENTRADA DE ESTOQUE")
    try:
        pid = int(input("  ID do produto: "))
    except ValueError:
        print(f"  {R}ID inválido.{X}"); pausar(); return

    p = achar(d, pid)
    if not p:
        print(f"  {R}Produto não encontrado.{X}"); pausar(); return

    qtd = num(f"Quantidade a adicionar ({p['nome']})", int, 1)
    p['quantidade'] += qtd
    registrar_movimento(d, p, 'ENTRADA', qtd, p['quantidade'])  # registra na MATRIZ
    salvar(d)
    print(f"\n  {G}✔  +{qtd} | Novo estoque: {p['quantidade']}{X}")
    pausar()

def saida(d):
    cabecalho("SAÍDA DE ESTOQUE")
    listar(d)
    cabecalho("SAÍDA DE ESTOQUE")
    try:
        pid = int(input("  ID do produto: "))
    except ValueError:
        print(f"  {R}ID inválido.{X}"); pausar(); return

    p = achar(d, pid)
    if not p:
        print(f"  {R}Produto não encontrado.{X}"); pausar(); return
    if p['quantidade'] == 0:
        print(f"  {R}Estoque zerado!{X}"); pausar(); return

    qtd = num(f"Quantidade a retirar (disponível: {p['quantidade']})", int, 1)
    if qtd > p['quantidade']:
        print(f"  {R}Quantidade insuficiente!{X}"); pausar(); return

    p['quantidade'] -= qtd
    registrar_movimento(d, p, 'SAÍDA', qtd, p['quantidade'])  # registra na MATRIZ
    salvar(d)
    print(f"\n  {G}✔  -{qtd} | Novo estoque: {p['quantidade']}{X}")
    if p['quantidade'] <= p['minimo']:
        print(f"  {Y}⚠  Estoque abaixo do mínimo! (mín: {p['minimo']}){X}")
    pausar()

def relatorio(d):
    cabecalho("RELATÓRIO")
    if not d['produtos']:
        print(f"  {Y}Nenhum produto cadastrado.{X}"); pausar(); return

    total_itens = sum(p['quantidade'] for p in d['produtos'])
    valor_total = sum(p['quantidade'] * p['preco'] for p in d['produtos'])
    zerados     = [p for p in d['produtos'] if p['quantidade'] == 0]
    criticos    = [p for p in d['produtos'] if 0 < p['quantidade'] <= p['minimo']]

    print(f"  Produtos cadastrados : {len(d['produtos'])}")
    print(f"  Total de itens       : {total_itens}")
    print(f"  Valor em estoque     : {G}R$ {valor_total:.2f}{X}")
    print(f"  Movimentos gravados  : {len(d['historico'])}")

    # ── Estatísticas com biblioteca nativa 'statistics' ────────────────────────
    qtds = [p['quantidade'] for p in d['produtos']]
    if len(qtds) >= 2:
        print(f"\n  {B}── Estatísticas de estoque (lib: statistics) ──{X}")
        print(f"  Média de quantidade  : {statistics.mean(qtds):.1f} un")
        print(f"  Mediana              : {statistics.median(qtds):.1f} un")
        print(f"  Desvio padrão        : {statistics.stdev(qtds):.1f} un")
    elif len(qtds) == 1:
        print(f"\n  {Y}(estatísticas requerem 2+ produtos){X}")

    if zerados:
        print(f"\n  {R}Sem estoque:{X}")
        for p in zerados:
            print(f"    {R}• {p['codigo']} – {p['nome']}{X}")

    if criticos:
        print(f"\n  {Y}Estoque crítico:{X}")
        for p in criticos:
            print(f"    {Y}• {p['codigo']} – {p['nome']} ({p['quantidade']}/{p['minimo']}){X}")

    if not zerados and not criticos:
        print(f"\n  {G}✔  Todos os produtos com estoque normal.{X}")
    pausar()

# ── Histórico de movimentos (MATRIZ) ──────────────────────────────────────────

def historico(d):
    """
    Exibe e exporta a MATRIZ de movimentos.
    A matriz d['historico'] é uma lista de listas; cada elemento é
    acessado por dois índices: historico[linha][coluna].
    """
    cabecalho("HISTÓRICO DE MOVIMENTOS")

    matriz = d['historico']   # ← MATRIZ: lista de listas

    if not matriz:
        print(f"  {Y}Nenhum movimento registrado ainda.{X}")
        pausar()
        return

    # Filtro por tipo de operação
    print(f"  Filtrar:  {B}[1]{X} Todos  {B}[2]{X} Entradas  {B}[3]{X} Saídas")
    filtro = input("  Opção: ").strip()

    # Acesso por dois índices: linha[COL_TIPO] == linha[4]
    if filtro == '2':
        linhas    = [linha for linha in matriz if linha[COL_TIPO] == 'ENTRADA']
        descricao = "ENTRADAS"
    elif filtro == '3':
        linhas    = [linha for linha in matriz if linha[COL_TIPO] == 'SAÍDA']
        descricao = "SAÍDAS"
    else:
        linhas    = matriz
        descricao = "TODOS"

    cabecalho(f"HISTÓRICO – {descricao}  ({len(linhas)} registros)")
    print(f"  {'DATA/HORA':<20} {'CÓD':<9} {'PRODUTO':<20} {'TIPO':<8} {'QTD':>5} {'SALDO':>6}")
    print(f"  {'─'*72}")

    exibir = linhas[-20:]   # últimos 20 registros
    for i, linha in enumerate(exibir):
        # ── Acesso por DOIS ÍNDICES: linha[COL_TIPO] e linha[COL_SALDO] ──────
        cor = G if linha[COL_TIPO] == 'ENTRADA' else (R if linha[COL_TIPO] == 'SAÍDA' else B)
        print(
            f"  {linha[COL_DATA]:<20} "    # índice 0
            f"{linha[COL_CODIGO]:<9} "     # índice 2
            f"{str(linha[COL_NOME])[:19]:<20} "  # índice 3
            f"{cor}{linha[COL_TIPO]:<8}{X} "     # índice 4
            f"{linha[COL_QTD]:>5} "              # índice 5
            f"{linha[COL_SALDO]:>6}"             # índice 6
        )

    if len(linhas) > 20:
        print(f"\n  {Y}(exibindo últimos 20 de {len(linhas)} registros){X}")

    # ── Exportação com biblioteca nativa 'csv' ─────────────────────────────────
    resp = input(f"\n  Exportar histórico para CSV? {B}[S/N]{X}: ").strip().upper()
    if resp == 'S':
        cabecalho_csv = ['Data/Hora', 'ID', 'Código', 'Produto', 'Tipo', 'Quantidade', 'Saldo']
        with open(ARQUIVO_CSV, 'w', newline='', encoding='utf-8') as arq:
            escritor = csv.writer(arq)          # biblioteca nativa 'csv'
            escritor.writerow(cabecalho_csv)    # cabeçalho
            escritor.writerows(linhas)          # escreve toda a matriz de uma vez
        print(f"  {G}✔  Exportado para '{ARQUIVO_CSV}' com {len(linhas)} linha(s).{X}")

    pausar()

# ── Fornecedores (DICIONÁRIO de dicionários) ───────────────────────────────────

def gerenciar_fornecedores(d):
    """
    Fornecedores são representados como um dicionário de dicionários:
      d['fornecedores'] = {
          'FOR01': {'nome': ..., 'contato': ..., 'cidade': ..., 'cadastrado': ...},
          ...
      }
    Acesso sempre via chave: d['fornecedores']['FOR01']['nome']
    """
    while True:
        cabecalho("GERENCIAR FORNECEDORES")

        if d['fornecedores']:
            print(f"  {'CÓD':<8} {'NOME':<25} {'CONTATO':<18} {'CIDADE'}")
            print(f"  {'─'*65}")
            for chave, forn in d['fornecedores'].items():
                # Acesso por chave do dicionário
                print(f"  {chave:<8} {forn['nome']:<25} {forn['contato']:<18} {forn['cidade']}")
        else:
            print(f"  {Y}Nenhum fornecedor cadastrado.{X}")

        print(f"\n  {B}[1]{X} Adicionar  {B}[2]{X} Remover  {B}[0]{X} Voltar")
        op = input("  Opção: ").strip()

        if op == '0':
            break

        elif op == '1':
            cod = input("  Código do fornecedor (ex: FOR01): ").strip().upper()
            if not cod:
                print(f"  {R}Código não pode ser vazio.{X}"); pausar(); continue
            if cod in d['fornecedores']:
                print(f"  {R}Código já existe!{X}"); pausar(); continue

            # Entidade fornecedor como dicionário com múltiplos atributos
            d['fornecedores'][cod] = {
                "nome":       input("  Nome:    ").strip(),
                "contato":    input("  Contato: ").strip(),
                "cidade":     input("  Cidade:  ").strip(),
                "cadastrado": agora(),   # datetime (biblioteca nativa)
            }
            salvar(d)
            print(f"  {G}✔  Fornecedor '{cod}' adicionado!{X}")
            pausar()

        elif op == '2':
            cod = input("  Código a remover: ").strip().upper()
            if cod in d['fornecedores']:
                # Verifica se algum produto usa esse fornecedor
                vinculados = [p['nome'] for p in d['produtos'] if p.get('fornecedor') == cod]
                if vinculados:
                    print(f"  {Y}Atenção: {len(vinculados)} produto(s) vinculado(s) a este fornecedor.{X}")
                del d['fornecedores'][cod]
                salvar(d)
                print(f"  {G}✔  Fornecedor removido!{X}")
            else:
                print(f"  {R}Código '{cod}' não encontrado.{X}")
            pausar()

# ── Menu principal ─────────────────────────────────────────────────────────────

def main():
    d = carregar()
    opcoes = {
        '1': ("Cadastrar produto",       lambda: cadastrar(d)),
        '2': ("Listar produtos",         lambda: listar(d)),
        '3': ("Entrada de estoque",      lambda: entrada(d)),
        '4': ("Saída de estoque",        lambda: saida(d)),
        '5': ("Relatório",               lambda: relatorio(d)),
        '6': ("Histórico de movimentos", lambda: historico(d)),
        '7': ("Fornecedores",            lambda: gerenciar_fornecedores(d)),
        '0': ("Sair",                    None),
    }

    while True:
        cabecalho("CONTROLE DE ESTOQUE  v2.0  –  SA2")
        criticos = sum(1 for p in d['produtos'] if p['quantidade'] <= p['minimo'])
        if criticos:
            print(f"  {Y}⚠  {criticos} produto(s) com estoque baixo!{X}\n")

        for cod, (desc, _) in opcoes.items():
            print(f"  {B}[{cod}]{X}  {desc}")

        op = input(f"\n  Opção: ").strip()

        if op == '0':
            limpar()
            print(f"\n  {G}Até logo!{X}\n")
            break
        elif op in opcoes:
            opcoes[op][1]()
        else:
            print(f"  {R}Opção inválida.{X}")
            pausar()

if __name__ == "__main__":
    main()

"""Gera um banco SQLite de vendas 100% sintético.

Distribuidora fictícia de componentes industriais. Nenhum dado real.
Mesma semente = mesmo banco, para que testes e avaliações sejam reproduzíveis.
"""

from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

ESQUEMA = """
CREATE TABLE clientes (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    segmento TEXT NOT NULL,          -- Agro, Construção, Energia, Mineração, Saneamento
    uf TEXT NOT NULL,
    regiao TEXT NOT NULL             -- Norte, Nordeste, Centro-Oeste, Sudeste, Sul
);
CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    descricao TEXT NOT NULL,
    familia TEXT NOT NULL,           -- Válvulas, Conexões, Rolamentos, Vedações, Motores
    preco_lista REAL NOT NULL
);
CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),
    data_pedido TEXT NOT NULL,       -- ISO AAAA-MM-DD
    data_prometida TEXT NOT NULL,    -- data de entrega combinada com o cliente
    status TEXT NOT NULL,            -- aberto, faturado, cancelado
    canal TEXT NOT NULL              -- Representante, E-commerce, Televendas
);
CREATE TABLE itens_pedido (
    id INTEGER PRIMARY KEY,
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
    produto_id INTEGER NOT NULL REFERENCES produtos(id),
    quantidade INTEGER NOT NULL,
    preco_unitario REAL NOT NULL,    -- já com desconto
    desconto_pct REAL NOT NULL
);
CREATE TABLE entregas (
    id INTEGER PRIMARY KEY,
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
    data_entrega TEXT NOT NULL,
    quantidade_entregue INTEGER NOT NULL,
    transportadora TEXT NOT NULL
);
CREATE INDEX ix_pedidos_cliente ON pedidos(cliente_id);
CREATE INDEX ix_itens_pedido ON itens_pedido(pedido_id);
CREATE INDEX ix_entregas_pedido ON entregas(pedido_id);
"""

UFS = {
    "Norte": ["AM", "PA"],
    "Nordeste": ["BA", "PE", "CE"],
    "Centro-Oeste": ["GO", "MT", "DF"],
    "Sudeste": ["SP", "MG", "RJ", "ES"],
    "Sul": ["PR", "SC", "RS"],
}
PESO_REGIAO = {"Norte": 1, "Nordeste": 2, "Centro-Oeste": 2, "Sudeste": 5, "Sul": 3}
SEGMENTOS = ["Agro", "Construção", "Energia", "Mineração", "Saneamento"]
PREFIXOS = ["Alfa", "Boreal", "Cerrado", "Delta", "Estrela", "Fênix", "Granito", "Horizonte",
            "Ipê", "Jequitibá", "Lume", "Meridiano", "Norte", "Orla", "Pampa", "Quartzo",
            "Rota", "Serra", "Trilha", "Vale"]
SUFIXOS = ["Indústria", "Engenharia", "Agroindustrial", "Saneamento", "Energia", "Mineração",
           "Construtora", "Montagens"]
FAMILIAS = {
    "Válvulas": (["Válvula esfera", "Válvula gaveta", "Válvula retenção", "Válvula borboleta"], (180, 2400)),
    "Conexões": (["Cotovelo 90°", "Tê igual", "Luva", "Flange cego", "Redução concêntrica"], (15, 320)),
    "Rolamentos": (["Rolamento rígido", "Rolamento autocompensador", "Mancal", "Rolamento cônico"], (40, 900)),
    "Vedações": (["Junta espiralada", "Anel O-ring kit", "Gaxeta grafitada", "Retentor"], (8, 260)),
    "Motores": (["Motor trifásico 5cv", "Motor trifásico 10cv", "Motoredutor", "Motor monofásico 2cv"], (1500, 9800)),
}
TRANSPORTADORAS = ["RodoSul", "TransCerrado", "ExpressoLeste", "NortLog"]
# Atraso médio (dias) e chance de entrega parcial por transportadora: dá história aos dados.
PERFIL_TRANSP = {"RodoSul": (-1, 0.05), "TransCerrado": (1, 0.10), "ExpressoLeste": (0, 0.06), "NortLog": (3, 0.15)}
CANAIS = ["Representante", "E-commerce", "Televendas"]

INICIO = date(2025, 1, 1)
FIM = date(2026, 11, 30)


def gerar(caminho: str | Path, semente: int = 42, n_clientes: int = 120, n_pedidos: int = 4000) -> Path:
    """Cria (ou recria) o banco em `caminho` e devolve o caminho."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if caminho.exists():
        caminho.unlink()
    rnd = random.Random(semente)
    con = sqlite3.connect(caminho)
    con.executescript(ESQUEMA)

    regioes = list(PESO_REGIAO)
    nomes_usados: set[str] = set()
    clientes = []
    for cid in range(1, n_clientes + 1):
        regiao = rnd.choices(regioes, weights=[PESO_REGIAO[r] for r in regioes])[0]
        while True:
            nome = f"{rnd.choice(PREFIXOS)} {rnd.choice(SUFIXOS)}"
            if nome not in nomes_usados:
                break
            nome = f"{nome} {rnd.randint(2, 99)}"
            if nome not in nomes_usados:
                break
        nomes_usados.add(nome)
        clientes.append((cid, f"{nome} Ltda (fictícia)", rnd.choice(SEGMENTOS), rnd.choice(UFS[regiao]), regiao))
    con.executemany("INSERT INTO clientes VALUES (?,?,?,?,?)", clientes)

    produtos = []
    pid = 0
    for familia, (itens, (pmin, pmax)) in FAMILIAS.items():
        for desc in itens:
            for tamanho in ("P", "M", "G"):
                pid += 1
                fator = {"P": 0.7, "M": 1.0, "G": 1.5}[tamanho]
                preco = round(rnd.uniform(pmin, pmax) * fator, 2)
                produtos.append((pid, f"{familia[:3].upper()}-{pid:04d}", f"{desc} {tamanho}", familia, preco))
    con.executemany("INSERT INTO produtos VALUES (?,?,?,?,?)", produtos)

    # Poucos clientes grandes concentram a receita (curva ABC realista).
    peso_cliente = [1 / (i ** 0.9) for i in range(1, n_clientes + 1)]
    rnd.shuffle(peso_cliente)
    dias_total = (FIM - INICIO).days
    hoje = FIM

    pedidos, itens, entregas = [], [], []
    item_id = entrega_id = 0
    for ped_id in range(1, n_pedidos + 1):
        cli = rnd.choices(range(1, n_clientes + 1), weights=peso_cliente)[0]
        # Sazonalidade leve: mais pedidos no 2º semestre.
        while True:
            d = INICIO + timedelta(days=rnd.randint(0, dias_total))
            if d.month >= 7 or rnd.random() < 0.8:
                break
        prazo = rnd.choice([7, 10, 15, 20, 30])
        prometida = d + timedelta(days=prazo)
        canal = rnd.choices(CANAIS, weights=[5, 3, 2])[0]

        n_itens = rnd.randint(1, 5)
        qtd_total = 0
        for prod in rnd.sample(produtos, n_itens):
            item_id += 1
            qtd = rnd.randint(1, 40) if prod[3] != "Motores" else rnd.randint(1, 4)
            desconto = rnd.choice([0, 0, 0, 5, 8, 10, 12])
            preco = round(prod[4] * (1 - desconto / 100), 2)
            itens.append((item_id, ped_id, prod[0], qtd, preco, desconto))
            qtd_total += qtd

        if rnd.random() < 0.04:
            status = "cancelado"
        elif prometida + timedelta(days=10) > hoje and rnd.random() < 0.7:
            status = "aberto"
        else:
            status = "faturado"

        if status == "faturado":
            transp = rnd.choice(TRANSPORTADORAS)
            atraso_medio, chance_parcial = PERFIL_TRANSP[transp]
            atraso = max(-prazo + 1, round(rnd.gauss(atraso_medio, 2.5)))
            data_ent = prometida + timedelta(days=atraso)
            if rnd.random() < chance_parcial and qtd_total > 1:
                primeira = rnd.randint(1, qtd_total - 1)
                entrega_id += 1
                entregas.append((entrega_id, ped_id, data_ent.isoformat(), primeira, transp))
                if rnd.random() < 0.8:  # o restante chega depois; às vezes nunca chega
                    entrega_id += 1
                    resto_data = data_ent + timedelta(days=rnd.randint(3, 15))
                    entregas.append((entrega_id, ped_id, resto_data.isoformat(), qtd_total - primeira, transp))
            else:
                entrega_id += 1
                entregas.append((entrega_id, ped_id, data_ent.isoformat(), qtd_total, transp))

        pedidos.append((ped_id, cli, d.isoformat(), prometida.isoformat(), status, canal))

    con.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?,?)", pedidos)
    con.executemany("INSERT INTO itens_pedido VALUES (?,?,?,?,?,?)", itens)
    con.executemany("INSERT INTO entregas VALUES (?,?,?,?,?)", entregas)
    con.commit()
    con.close()
    return caminho

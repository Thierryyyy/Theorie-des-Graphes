import sys
import os
import copy
import time
import random
import csv
from collections import deque
import matplotlib.pyplot as plt

# SECTION 1: LECTURE DES DONNÉES

def lire_probleme(filename):

    try:
        with open(filename, 'r') as f:
            data = f.read().split()
    except FileNotFoundError:
        print(f"[ERREUR] Fichier '{filename}' introuvable.")
        return None

    idx = 0
    n = int(data[idx]); idx += 1
    m = int(data[idx]); idx += 1

    couts = []
    provisions = []
    for i in range(n):
        ligne = []
        for j in range(m):
            ligne.append(int(data[idx])); idx += 1
        couts.append(ligne)
        provisions.append(int(data[idx])); idx += 1

    commandes = []
    for j in range(m):
        commandes.append(int(data[idx])); idx += 1

    return n, m, couts, provisions, commandes


# SECTION 2: FONCTIONS D'AFFICHAGE

def _largeur(n, m, couts, provisions, commandes):
    max_val = max(
        max(couts[i][j] for i in range(n) for j in range(m)),
        max(provisions),
        max(commandes),
    )
    return max(7, len(str(max_val)) + 2)


def afficher_matrice_couts(couts, provisions, commandes, n, m):
    W = _largeur(n, m, couts, provisions, commandes)
    total_cols = m + 2
    ligne_sep = "+" + ("-" * W + "+") * total_cols
    titre = "MATRICE DES COÛTS"
    largeur_totale = total_cols * (W + 1) - 1

    print(ligne_sep)
    print("|" + titre.center(largeur_totale) + "|")
    print(ligne_sep)

    en_tete = "|" + " " * W + "|"
    for j in range(m):
        en_tete += f"{'C'+str(j+1):^{W}}|"
    en_tete += f"{'Prov':^{W}}|"
    print(en_tete)
    print(ligne_sep)

    for i in range(n):
        row = "|" + f"{'P'+str(i+1):^{W}}|"
        for j in range(m):
            row += f"{couts[i][j]:^{W}}|"
        row += f"{provisions[i]:^{W}}|"
        print(row)

    print(ligne_sep)
    dem = "|" + f"{'Dem':^{W}}|"
    for j in range(m):
        dem += f"{commandes[j]:^{W}}|"
    dem += " " * W + "|"
    print(dem)
    print(ligne_sep)
    print()


def afficher_transport(transport, provisions, commandes, n, m, titre="PROPOSITION DE TRANSPORT"):

    max_val = 0
    for i in range(n):
        for j in range(m):
            if transport[i][j] is not None:
                max_val = max(max_val, transport[i][j])
    max_val = max(max_val, max(provisions), max(commandes), 1)
    W = max(7, len(str(max_val)) + 2)

    total_cols = m + 2
    ligne_sep = "+" + ("-" * W + "+") * total_cols
    largeur_totale = total_cols * (W + 1) - 1

    print(ligne_sep)
    print("|" + titre.center(largeur_totale) + "|")
    print(ligne_sep)

    en_tete = "|" + " " * W + "|"
    for j in range(m):
        en_tete += f"{'C'+str(j+1):^{W}}|"
    en_tete += f"{'Prov':^{W}}|"
    print(en_tete)
    print(ligne_sep)

    for i in range(n):
        row = "|" + f"{'P'+str(i+1):^{W}}|"
        for j in range(m):
            v = transport[i][j]
            row += f"{'--' if v is None else v:^{W}}|"
        row += f"{provisions[i]:^{W}}|"
        print(row)

    print(ligne_sep)
    dem = "|" + f"{'Dem':^{W}}|"
    for j in range(m):
        dem += f"{commandes[j]:^{W}}|"
    dem += " " * W + "|"
    print(dem)
    print(ligne_sep)
    print()


def _largeur_table_affichage(elements, total_cols, titre, minimum=9):
    W = max(minimum, max(len(str(x)) for x in elements) + 2)
    while total_cols * (W + 1) - 1 < len(titre):
        W += 1
    return W

def afficher_couts_potentiels(couts, transport, u, v, n, m):
    titre = "TABLE DES COÛTS POTENTIELS  (u_i + v_j)"
    total_cols = m + 1   # 1 colonne pour u_i + m colonnes Cj

    elements = ["u_i"]
    elements += [f"v{j+1}={v[j]}" for j in range(m)]
    elements += [f"u{i+1}={u[i]}" for i in range(n)]
    elements += [f"C{j+1}" for j in range(m)]
    elements += [u[i] + v[j] for i in range(n) for j in range(m)]

    W = _largeur_table_affichage(elements, total_cols, titre)
    ligne_sep = "+" + ("-" * W + "+") * total_cols
    largeur_totale = total_cols * (W + 1) - 1

    print(ligne_sep)
    print("|" + titre.center(largeur_totale) + "|")
    print(ligne_sep)

    vrow = "|" + " " * W + "|"
    for j in range(m):
        vrow += f"{('v'+str(j+1)+'='+str(v[j])):^{W}}|"
    print(vrow)

    en_tete = "|" + f"{'u_i':^{W}}|"
    for j in range(m):
        en_tete += f"{('C'+str(j+1)):^{W}}|"
    print(en_tete)
    print(ligne_sep)

    for i in range(n):
        row = "|" + f"{('u'+str(i+1)+'='+str(u[i])):^{W}}|"
        for j in range(m):
            row += f"{(u[i] + v[j]):^{W}}|"
        print(row)

    print(ligne_sep)
    print()


def afficher_couts_marginaux(couts, transport, u, v, n, m):
    titre = "TABLE DES COÛTS MARGINAUX  (c_ij - u_i - v_j)"
    total_cols = m + 1   # 1 colonne pour Pi + m colonnes Cj

    elements = []
    elements += [f"P{i+1}" for i in range(n)]
    elements += [f"C{j+1}" for j in range(m)]
    elements += ["[BASE]"]
    for i in range(n):
        for j in range(m):
            if transport[i][j] is None:
                elements.append(couts[i][j] - u[i] - v[j])

    W = _largeur_table_affichage(elements, total_cols, titre)
    ligne_sep = "+" + ("-" * W + "+") * total_cols
    largeur_totale = total_cols * (W + 1) - 1

    print(ligne_sep)
    print("|" + titre.center(largeur_totale) + "|")
    print(ligne_sep)

    en_tete = "|" + " " * W + "|"
    for j in range(m):
        en_tete += f"{('C'+str(j+1)):^{W}}|"
    print(en_tete)
    print(ligne_sep)

    for i in range(n):
        row = "|" + f"{('P'+str(i+1)):^{W}}|"
        for j in range(m):
            if transport[i][j] is not None:
                row += f"{'[BASE]':^{W}}|"
            else:
                marg = couts[i][j] - u[i] - v[j]
                row += f"{marg:^{W}}|"
        print(row)

    print(ligne_sep)
    print()
# SECTION 3: COÛT TOTAL

def cout_total(transport, couts, n, m):
    total = 0
    for i in range(n):
        for j in range(m):
            if transport[i][j] is not None and transport[i][j] > 0:
                total += transport[i][j] * couts[i][j]
    return total


# SECTION 4: ALGORITHME NORD-OUEST

def nord_ouest(n, m, couts, provisions, commandes):

    print("\n" + "=" * 60)
    print("  ALGORITHME NORD-OUEST")
    print("=" * 60)

    prov = provisions[:]
    dem  = commandes[:]
    transport = [[None] * m for _ in range(n)]

    i, j = 0, 0
    while i < n and j < m:
        q = min(prov[i], dem[j])
        transport[i][j] = q
        prov[i] -= q
        dem[j]  -= q
        print(f"  Affectation P{i+1} -> C{j+1} : {q} unités")

        if prov[i] == 0 and dem[j] == 0:
            if i + 1 < n and j + 1 < m:
                print(f"  [Dégénérescence] P{i+1} et C{j+1} épuisés simultanément")
            i += 1
            j += 1
        elif prov[i] == 0:
            i += 1
        else:
            j += 1

    nb = sum(1 for ii in range(n) for jj in range(m) if transport[ii][jj] is not None)
    print(f"\n  Cases de base obtenues : {nb}  |  Requis : {n+m-1}")
    return transport


# SECTION 5: ALGORITHME BALAS-HAMMER

def _calculer_penalites(couts, lignes_actives, cols_actives):

    pen_l = {}
    for i in lignes_actives:
        vals = sorted(couts[i][jj] for jj in cols_actives)
        pen_l[i] = (vals[1] - vals[0]) if len(vals) >= 2 else vals[0]

    pen_c = {}
    for j in cols_actives:
        vals = sorted(couts[ii][j] for ii in lignes_actives)
        pen_c[j] = (vals[1] - vals[0]) if len(vals) >= 2 else vals[0]

    return pen_l, pen_c


def balas_hammer(n, m, couts, provisions, commandes):
    print("  ALGORITHME BALAS-HAMMER")
    prov = provisions[:]
    dem  = commandes[:]
    transport = [[None] * m for _ in range(n)]

    lignes_actives = list(range(n))
    cols_actives   = list(range(m))
    etape = 0

    while lignes_actives and cols_actives:
        etape += 1
        print(f"\n  --- Étape {etape} ---")

        pen_l, pen_c = _calculer_penalites(couts, lignes_actives, cols_actives)

        print("  Pénalités lignes   : " +
              "  ".join(f"P{i+1}={v}" for i, v in pen_l.items()))
        print("  Pénalités colonnes : " +
              "  ".join(f"C{j+1}={v}" for j, v in pen_c.items()))

        max_pl = max(pen_l.values())
        max_pc = max(pen_c.values())

        if max_pl >= max_pc:
            meil_lig = [i for i, v in pen_l.items() if v == max_pl]
            print(f"  Ligne(s) de pénalité max ({max_pl}) : "
                  f"{['P'+str(i+1) for i in meil_lig]}")
            bi, bj, bc = None, None, float('inf')
            for i in meil_lig:
                for j in cols_actives:
                    if couts[i][j] < bc:
                        bc, bi, bj = couts[i][j], i, j
        else:
            meil_col = [j for j, v in pen_c.items() if v == max_pc]
            print(f"  Colonne(s) de pénalité max ({max_pc}) : "
                  f"{['C'+str(j+1) for j in meil_col]}")
            bi, bj, bc = None, None, float('inf')
            for j in meil_col:
                for i in lignes_actives:
                    if couts[i][j] < bc:
                        bc, bi, bj = couts[i][j], i, j

        q = min(prov[bi], dem[bj])
        transport[bi][bj] = q
        prov[bi] -= q
        dem[bj]  -= q
        print(f"  Arête choisie : P{bi+1} -> C{bj+1} = {q}  (coût unitaire = {couts[bi][bj]})")

        if prov[bi] == 0 and dem[bj] == 0:
            print(f"  [Dégénérescence] P{bi+1} et C{bj+1} épuisés simultanément")
            lignes_actives.remove(bi)
            cols_actives.remove(bj)
        elif prov[bi] == 0:
            lignes_actives.remove(bi)
            print(f"  Ligne P{bi+1} saturée.")
        else:
            cols_actives.remove(bj)
            print(f"  Colonne C{bj+1} saturée.")

    nb = sum(1 for i in range(n) for j in range(m) if transport[i][j] is not None)
    print(f"\n  Cases de base obtenues : {nb}  |  Requis : {n+m-1}")
    return transport


# SECTION 6: UTILITAIRES GRAPHE BIPARTI

def cases_de_base(transport, n, m):
    return [(i, j) for i in range(n) for j in range(m)
            if transport[i][j] is not None]


def construire_adj(basic_cells, n, m):

    adj = [[] for _ in range(n + m)]
    for (i, j) in basic_cells:
        adj[i].append(n + j)
        adj[n + j].append(i)
    return adj


def _chemin_vers_racine(node, parent):

    path = [node]
    while parent[node] != -1:
        node = parent[node]
        path.append(node)
    return path


def _noeuds_vers_cellules(cycle_nodes, n):
    cells = []
    for k in range(len(cycle_nodes)):
        a = cycle_nodes[k]
        b = cycle_nodes[(k + 1) % len(cycle_nodes)]
        if a < n:
            cells.append((a, b - n))
        else:
            cells.append((b, a - n))
    return cells


# SECTION 7: DÉTECTION DE CYCLE (PARCOURS EN LARGEUR)

def detecter_cycle_bfs(transport, n, m):

    basic_cells = cases_de_base(transport, n, m)
    if not basic_cells:
        return False, None

    adj     = construire_adj(basic_cells, n, m)
    visited = [False] * (n + m)
    parent  = [-1]    * (n + m)

    for start in range(n + m):
        if visited[start] or not adj[start]:
            continue

        queue = deque([start])
        visited[start] = True

        while queue:
            node = queue.popleft()
            for nb in adj[node]:
                if not visited[nb]:
                    visited[nb] = True
                    parent[nb]  = node
                    queue.append(nb)
                elif nb != parent[node]:
                    path1 = _chemin_vers_racine(node, parent)
                    path2 = _chemin_vers_racine(nb,   parent)

                    set1 = {p: idx for idx, p in enumerate(path1)}
                    lca, lca_idx2 = None, 0
                    for idx, p in enumerate(path2):
                        if p in set1:
                            lca, lca_idx2 = p, idx
                            break

                    lca_idx1 = set1[lca]
                    cycle_nodes = list(reversed(path1[:lca_idx1 + 1])) + path2[:lca_idx2]
                    cycle_cells = _noeuds_vers_cellules(cycle_nodes, n)

                    noms_noeuds = [
                        'P'+str(nd+1) if nd < n else 'C'+str(nd-n+1)
                        for nd in cycle_nodes
                    ]
                    print(f"  [BFS] Cycle détecté : {noms_noeuds}")
                    print(f"  Cellules : {[(f'P{i+1}',f'C{j+1}') for i,j in cycle_cells]}")
                    return True, cycle_cells

    return False, None


# SECTION 8: MAXIMISATION SUR CYCLE

def maximiser_sur_cycle(transport, cycle_cells, n, m, cellule_entrante=None):

    cycle = list(cycle_cells)

    if cellule_entrante is not None and cellule_entrante in cycle:
        idx   = cycle.index(cellule_entrante)
        cycle = cycle[idx:] + cycle[:idx]

    plus_cells  = [cycle[k] for k in range(0, len(cycle), 2)]
    minus_cells = [cycle[k] for k in range(1, len(cycle), 2)]

    print(f"  Cases '+' : {[(f'P{i+1},C{j+1}',transport[i][j]) for i,j in plus_cells]}")
    print(f"  Cases '-' : {[(f'P{i+1},C{j+1}',transport[i][j]) for i,j in minus_cells]}")

    for (i, j) in minus_cells:
        if transport[i][j] is None:
            print(f"  [ERREUR] P{i+1},C{j+1} (signe -) n'est pas en base!")
            return transport

    delta = min(transport[i][j] for (i, j) in minus_cells)
    print(f"  delta = {delta}")

    if delta == 0:
        print("  [Dégénérescence] delta = 0 : la valeur du transport ne change pas.")

    for (i, j) in plus_cells:
        if transport[i][j] is None:
            transport[i][j] = 0
        transport[i][j] += delta

    for (i, j) in minus_cells:
        transport[i][j] -= delta

    supprimes = [(i, j) for (i, j) in minus_cells if transport[i][j] == 0]

    if len(supprimes) > 1:
        garde = supprimes[0]
        print(f"  [Dégénérescence] {len(supprimes)} cases = 0 → garde P{garde[0]+1},C{garde[1]+1} en base")
        for (i, j) in supprimes[1:]:
            transport[i][j] = None
            print(f"  Arête supprimée : P{i+1},C{j+1}")
    elif len(supprimes) == 1:
        i, j = supprimes[0]
        transport[i][j] = None
        print(f"  Arête supprimée : P{i+1},C{j+1}")

    return transport


# SECTION 9: TEST DE CONNEXITÉ (PARCOURS EN LARGEUR)

def tester_connexite_bfs(transport, n, m):
    basic_cells = cases_de_base(transport, n, m)
    if not basic_cells:
        return True, None

    adj = construire_adj(basic_cells, n, m)

    noeuds_actifs = set()
    for (i, j) in basic_cells:
        noeuds_actifs.add(i)
        noeuds_actifs.add(n + j)

    visited     = set()
    composantes = []

    for start in noeuds_actifs:
        if start in visited:
            continue
        composante = []
        queue = deque([start])
        visited.add(start)
        while queue:
            node = queue.popleft()
            composante.append(node)
            for nb in adj[node]:
                if nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        composantes.append(composante)

    if len(composantes) <= 1:
        return True, None
    return False, composantes


def corriger_connexite(transport, couts, n, m):
    connexe, composantes = tester_connexite_bfs(transport, n, m)
    if connexe:
        return transport

    print(f"\n  [CONNEXITÉ] Non connexe : {len(composantes)} composante(s)")
    for k, comp in enumerate(composantes):
        l = [f"P{nd+1}" for nd in comp if nd < n]
        c = [f"C{nd-n+1}" for nd in comp if nd >= n]
        print(f"  Composante {k+1} : {l + c}")

    while not connexe:
        noeud_comp = {}
        for k, comp in enumerate(composantes):
            for nd in comp:
                noeud_comp[nd] = k

        meilleure, meilleur_cout = None, float('inf')
        for i in range(n):
            for j in range(m):
                if transport[i][j] is None:
                    ci = noeud_comp.get(i)
                    cj = noeud_comp.get(n + j)
                    if ci is None or cj is None or ci != cj:
                        if couts[i][j] < meilleur_cout:
                            meilleur_cout = couts[i][j]
                            meilleure = (i, j)

        if meilleure is None:
            print("  [ERREUR] Impossible de corriger la connexité!")
            break

        i, j = meilleure
        transport[i][j] = 0
        print(f"  Ajout P{i+1}->C{j+1} = 0  (coût={couts[i][j]}) pour connexité")
        connexe, composantes = tester_connexite_bfs(transport, n, m)

    return transport


# SECTION 10: CALCUL DES POTENTIELS

def calculer_potentiels(transport, couts, n, m):
    u = [None] * n
    v = [None] * m
    u[0] = 0

    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(m):
                if transport[i][j] is not None:
                    if u[i] is not None and v[j] is None:
                        v[j] = couts[i][j] - u[i];  changed = True
                    elif v[j] is not None and u[i] is None:
                        u[i] = couts[i][j] - v[j];  changed = True

    for i in range(n):
        if u[i] is None:
            u[i] = 0
    for j in range(m):
        if v[j] is None:
            v[j] = 0

    return u, v


# SECTION 11: TROUVER LE CYCLE POUR LA CELLULE ENTRANTE

def trouver_chemin_arbre(transport, start_row, end_col, n, m):
    basic_cells = cases_de_base(transport, n, m)
    adj   = construire_adj(basic_cells, n, m)
    start = start_row
    end   = n + end_col

    parent = {start: None}
    queue  = deque([start])

    while queue:
        node = queue.popleft()
        if node == end:
            noeuds = []
            cur = end
            while cur is not None:
                noeuds.append(cur)
                cur = parent[cur]
            noeuds.reverse()

            cellules = []
            for k in range(len(noeuds) - 1):
                a, b = noeuds[k], noeuds[k + 1]
                cellules.append((a, b - n) if a < n else (b, a - n))
            return cellules

        for nb in adj[node]:
            if nb not in parent:
                parent[nb] = node
                queue.append(nb)

    return None


def trouver_cycle_cellule_entrante(transport, new_i, new_j, n, m):

    chemin = trouver_chemin_arbre(transport, new_i, new_j, n, m)
    if chemin is None:
        return None
    return [(new_i, new_j)] + list(reversed(chemin))


# SECTION 12: MÉTHODE DU MARCHE-PIED AVEC POTENTIEL

def marche_pied(n, m, couts, provisions, commandes, transport, max_iter=500):
    for iteration in range(1, max_iter + 1):

        print(f"  ITÉRATION {iteration}")

        afficher_transport(transport, provisions, commandes, n, m)
        cout = cout_total(transport, couts, n, m)
        print(f"  Coût total de la proposition : {cout}")

        nb_cycles = 0
        cycle_detecte, cycle = detecter_cycle_bfs(transport, n, m)
        while cycle_detecte:
            nb_cycles += 1
            print(f"\n  >> Élimination du cycle #{nb_cycles}")
            transport = maximiser_sur_cycle(transport, cycle, n, m)
            cycle_detecte, cycle = detecter_cycle_bfs(transport, n, m)
        if nb_cycles > 0:
            afficher_transport(transport, provisions, commandes, n, m,
                               "APRÈS ÉLIMINATION DES CYCLES")

        connexe, composantes = tester_connexite_bfs(transport, n, m)
        if not connexe:
            transport = corriger_connexite(transport, couts, n, m)
            afficher_transport(transport, provisions, commandes, n, m,
                               "APRÈS CORRECTION CONNEXITÉ")

        nb_base = sum(1 for i in range(n) for j in range(m)
                      if transport[i][j] is not None)
        statut  = "OK" if nb_base == n + m - 1 else "DÉGÉNÉRÉE"
        print(f"\n  Cases de base : {nb_base}  (requis : {n+m-1}) → [{statut}]")

        u, v = calculer_potentiels(transport, couts, n, m)
        print(f"\n  Potentiels u : {['u'+str(i+1)+'='+str(u[i]) for i in range(n)]}")
        print(f"  Potentiels v : {['v'+str(j+1)+'='+str(v[j]) for j in range(m)]}")

        afficher_couts_potentiels(couts, transport, u, v, n, m)
        afficher_couts_marginaux(couts, transport, u, v, n, m)

        meilleur_marg, meilleure_cellule = 0, None
        for i in range(n):
            for j in range(m):
                if transport[i][j] is None:
                    marg = couts[i][j] - u[i] - v[j]
                    if marg < meilleur_marg:
                        meilleur_marg = marg
                        meilleure_cellule = (i, j)

        if meilleure_cellule is None:
            print("\n  ✓ Tous les coûts marginaux >= 0 : PROPOSITION OPTIMALE !\n")
            break

        ie, je = meilleure_cellule
        print(f"\n  Arête améliorante : P{ie+1} -> C{je+1}  "
              f"(coût marginal = {meilleur_marg})")

        cycle = trouver_cycle_cellule_entrante(transport, ie, je, n, m)
        if cycle is None:
            print(f"  [ERREUR] Cycle introuvable pour P{ie+1},C{je+1} — arête ajoutée avec 0")
            transport[ie][je] = 0
            continue

        print(f"  Cycle : {[(f'P{i+1}',f'C{j+1}') for i,j in cycle]}")
        transport[ie][je] = 0
        transport = maximiser_sur_cycle(transport, cycle, n, m,
                                        cellule_entrante=(ie, je))
    else:
        print(f"\n  [AVERTISSEMENT] Limite d'itérations ({max_iter}) atteinte.")

    return transport


# SECTION 13: RÉSOLUTION COMPLÈTE D'UN PROBLÈME

def resoudre(filename, methode='NO'):

    print(f" FICHIER : {filename}   |   MÉTHODE INITIALE : {methode}")


    result = lire_probleme(filename)
    if result is None:
        return None
    n, m, couts, provisions, commandes = result

    somme_p = sum(provisions)
    somme_c = sum(commandes)
    print(f"  Fournisseurs n={n}, Clients m={m}")
    print(f"  Σ provisions = {somme_p}  |  Σ commandes = {somme_c}")

    if somme_p != somme_c:
        print("  [ERREUR] Problème non équilibré !")
        return None
    print("  Problème équilibré : OK\n")

    afficher_matrice_couts(couts, provisions, commandes, n, m)

    t0 = time.perf_counter()
    if methode == 'NO':
        transport_init = nord_ouest(n, m, couts, provisions, commandes)
    else:
        transport_init = balas_hammer(n, m, couts, provisions, commandes)
    t_init = time.perf_counter() - t0

    afficher_transport(transport_init, provisions, commandes, n, m,
                       f"PROPOSITION INITIALE ({methode})")
    cout_init = cout_total(transport_init, couts, n, m)
    print(f"  Coût initial : {cout_init}")
    print(f"  Temps {methode} : {t_init*1000:.4f} ms\n")

    t0 = time.perf_counter()
    transport_opt = marche_pied(n, m, couts, provisions, commandes,
                                copy.deepcopy(transport_init))
    t_mp = time.perf_counter() - t0

    cout_opt = cout_total(transport_opt, couts, n, m)
    print("  SOLUTION OPTIMALE")
    afficher_transport(transport_opt, provisions, commandes, n, m,
                       f"SOLUTION OPTIMALE  (init: {methode})")
    print(f"  Coût optimal : {cout_opt}")
    print(f"  Temps marche-pied : {t_mp*1000:.4f} ms")
    print(f"  Temps total : {(t_init+t_mp)*1000:.4f} ms\n")

    return transport_opt, cout_opt, t_init, t_mp


# SECTION 14: GÉNÉRATION ALÉATOIRE + ÉTUDE DE COMPLEXITÉ

def generer_probleme_aleatoire(n):
    couts = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    temp  = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    provisions = [sum(temp[i]) for i in range(n)]
    commandes  = [sum(temp[i][j] for i in range(n)) for j in range(n)]
    return n, n, couts, provisions, commandes


def generer_graphique_complexite(resultats, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)

    ns = sorted(resultats.keys())

    max_thNO = [max(resultats[n]['thNO']) * 1000 for n in ns]
    max_thBH = [max(resultats[n]['thBH']) * 1000 for n in ns]
    max_tNO  = [max(resultats[n]['tNO'])  * 1000 for n in ns]
    max_tBH  = [max(resultats[n]['tBH'])  * 1000 for n in ns]
    total_NO = [max_thNO[i] + max_tNO[i] for i in range(len(ns))]
    total_BH = [max_thBH[i] + max_tBH[i] for i in range(len(ns))]

    csv_path = os.path.join(output_dir, "complexite_transport.csv")
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "n",
            "max_thNO_ms",
            "max_thBH_ms",
            "max_tNO_ms",
            "max_tBH_ms",
            "total_NO_ms",
            "total_BH_ms"
        ])
        for i, n in enumerate(ns):
            writer.writerow([
                n,
                f"{max_thNO[i]:.6f}",
                f"{max_thBH[i]:.6f}",
                f"{max_tNO[i]:.6f}",
                f"{max_tBH[i]:.6f}",
                f"{total_NO[i]:.6f}",
                f"{total_BH[i]:.6f}"
            ])

    plt.figure(figsize=(12, 7))
    plt.plot(ns, total_NO, marker='o', linewidth=2, label='Total NO')
    plt.plot(ns, total_BH, marker='o', linewidth=2, label='Total BH')
    plt.plot(ns, max_thNO, marker='s', linestyle='--', label='Init NO')
    plt.plot(ns, max_thBH, marker='s', linestyle='--', label='Init BH')
    plt.plot(ns, max_tNO, marker='^', linestyle=':', label='MP NO')
    plt.plot(ns, max_tBH, marker='^', linestyle=':', label='MP BH')

    plt.title("Complexité mesurée des algorithmes de transport")
    plt.xlabel("Taille n")
    plt.ylabel("Temps maximal (ms)")
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()

    png_path = os.path.join(output_dir, "complexite_transport.png")
    plt.savefig(png_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"\n  Graphique enregistré : {png_path}")
    print(f"  Données enregistrées : {csv_path}")


def etude_complexite():
    import sys as _sys


    print("  ÉTUDE DE LA COMPLEXITÉ")

    valeurs_n = [10, 40, 100, 400, 1000, 4000, 10000]
    nb_tests  = 100

    stdout_orig = _sys.stdout
    with open(os.devnull, 'w') as devnull:
        resultats = {n: {'thNO': [], 'thBH': [], 'tNO': [], 'tBH': []}
                     for n in valeurs_n}

        for n in valeurs_n:
            print(f"\n  n = {n:>6}  ({nb_tests} tests en cours...)")
            for _ in range(nb_tests):
                nn, mm, couts, prov, comm = generer_probleme_aleatoire(n)

                _sys.stdout = devnull

                t0 = time.perf_counter()
                tr_NO = nord_ouest(nn, mm, couts, prov, comm)
                thNO  = time.perf_counter() - t0

                t0 = time.perf_counter()
                tr_BH = balas_hammer(nn, mm, couts, prov, comm)
                thBH  = time.perf_counter() - t0

                t0 = time.perf_counter()
                marche_pied(nn, mm, couts, prov, comm,
                            copy.deepcopy(tr_NO), max_iter=300)
                tNO = time.perf_counter() - t0

                t0 = time.perf_counter()
                marche_pied(nn, mm, couts, prov, comm,
                            copy.deepcopy(tr_BH), max_iter=300)
                tBH = time.perf_counter() - t0

                _sys.stdout = stdout_orig

                resultats[n]['thNO'].append(thNO)
                resultats[n]['thBH'].append(thBH)
                resultats[n]['tNO'].append(tNO)
                resultats[n]['tBH'].append(tBH)

    print("  COMPLEXITÉ DANS LE PIRE DES CAS (valeurs maximales sur 100 réalisations)")
    hdr = (f"{'n':>8} | {'max θNO (ms)':>14} | {'max θBH (ms)':>14} | "
           f"{'max tNO (ms)':>14} | {'max tBH (ms)':>14} | "
           f"{'(θ+t)NO':>10} | {'(θ+t)BH':>10} | {'ratio':>8}")
    print(hdr)


    for n in valeurs_n:
        mthNO = max(resultats[n]['thNO']) * 1000
        mthBH = max(resultats[n]['thBH']) * 1000
        mtNO  = max(resultats[n]['tNO'])  * 1000
        mtBH  = max(resultats[n]['tBH'])  * 1000
        totNO = mthNO + mtNO
        totBH = mthBH + mtBH
        ratio = totNO / totBH if totBH > 0 else float('inf')
        print(f"{n:>8} | {mthNO:>14.4f} | {mthBH:>14.4f} | "
              f"{mtNO:>14.4f} | {mtBH:>14.4f} | "
              f"{totNO:>10.4f} | {totBH:>10.4f} | {ratio:>8.4f}")

    print("=" * 90)
    print("""
  Interprétation :
  - θNO  environ O(n+m)  = O(n)   linéaire  (boucle unique)
  - θBH  environ O(n²·m) = O(n³)  polynomiale (pénalités recalculées à chaque étape)
  - tNO, tBH dépendent du nombre d'itérations du marche-pied
  - En général : tBH < tNO (Balas-Hammer donne une meilleure solution initiale)
""")

    generer_graphique_complexite(resultats)


# SECTION 15: PROGRAMME PRINCIPAL

def main():

    print("  Projet RO - Département de Mathématiques EFREI Paris S6")


    while True:
        print("""
MENU 
1-12  : Résoudre le problème N                            
c     : Étude de complexité                               
q     : Quitter                                           
  """)
        choix = input("  Votre choix : ").strip().lower()

        if choix == 'q':
            print("\n  Au revoir !\n")
            break

        elif choix == 'c':
            etude_complexite()

        else:
            try:
                num = int(choix)
                if not 1 <= num <= 12:
                    print("  Numéro invalide (1-12).")
                    continue
            except ValueError:
                print("  Entrée invalide.")
                continue

            print("\n  Algorithme pour la proposition initiale :")
            print("  1 : Nord-Ouest")
            print("  2 : Balas-Hammer")
            algo = input("  Votre choix (1/2) : ").strip()
            methode = 'BH' if algo == '2' else 'NO'

            filename = f"problem{num:02d}.txt"
            resoudre(filename, methode)

            print("\n  Appuyez sur Entrée pour continuer...", end='')
            input()

if __name__ == "__main__":
    main()
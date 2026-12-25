"""Añade los descendientes de los hijos de Manuel Salvador y María Teresa: nietos, bisnietos, tataranietos…

Se escriben en contenido/historia.json → hijos_raiz[].hijos. Cada persona puede llevar a su vez «hijos» y
«apellidos_hijos», sin límite de generaciones.

build_site.py llama a agregar(). También se puede correr solo, sin los PDF de los cuadros, para
actualizar los descendientes y la narrativa en un familia.json ya generado:

Uso: python -P scripts/nietos.py contenido/historia.json docs/data/familia.json
"""
import sys, json


def _hijos(P, padre, h, pref, nuevos):
    padre['children'] = []
    # primero los que tienen número en la lista manuscrita; los demás, en el orden en que están escritos
    for k, n in enumerate(sorted(h.get('hijos', []), key=lambda n: n.get('orden', 99)), 1):
        q = dict(id=f'{pref}-{k}', name=f"{n['nombre']} {h['apellidos_hijos']}", gen=padre['gen'] - 1, line=-1, extra=True, desc=True,
                 sex=n.get('sexo'), nick=n.get('apodo'), spouseName=n.get('conyuge'), note=n.get('nota'),
                 variants=[n['escrito']] if n.get('escrito') else [])
        q['father' if padre['sex'] == 'M' else 'mother'] = padre['id']
        q = {a: b for a, b in q.items() if b not in (None, [])}
        padre['children'].append(q['id'])
        P[q['id']] = q
        nuevos.append(q)
        if n.get('hijos'): _hijos(P, q, n, q['id'], nuevos)


def agregar(P, H):
    """P: personas por id (los hijos ya son d1, d2…). Devuelve los descendientes añadidos."""
    nuevos = []
    for i, h in enumerate(H['hijos_raiz'], 1):
        padre = P[f'd{i}']
        assert padre['name'] == h['nombre'], (padre['name'], h['nombre'])
        if h.get('nota'): padre['note'] = h['nota']
        else: padre.pop('note', None)
        _hijos(P, padre, h, f'n{i}', nuevos)
    return nuevos


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    hist, dst = sys.argv[1:3]
    H = json.load(open(hist, encoding='utf-8'))
    D = json.load(open(dst, encoding='utf-8'))
    P = {p['id']: p for p in D['people'] if not p.get('desc') and not p.get('grandchild')}
    nuevos = agregar(P, H)
    for p in P.values():
        if p.get('child') and not p['children']: del p['children']
    D['people'] = list(P.values()); D['historia'] = H
    json.dump(D, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('descendientes', len(nuevos), 'personas', len(P))

import json, sys
P = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/canvas.json"


def load():
    return json.load(open(P))


def save(c):
    json.dump(c, open(P, "w"), ensure_ascii=False, separators=(",", ":"))


def ensure_pages(c):
    want = [{"id": "exploracion", "name": "Exploración"}, {"id": "identidad", "name": "Identidad"},
            {"id": "producto", "name": "onda uno"}, {"id": "piezas", "name": "Piezas"}]
    have = {p["id"] for p in c.get("pages", [])}
    for p in want:
        if p["id"] not in have:
            c.setdefault("pages", []).append(p)
    # boards with no page live on the first page (Exploración) already


def add(c, name, page, x, y, w, h, title):
    c["boards"][name] = {"x": x, "y": y, "w": w, "h": h, "title": title, "page": page}
    if name not in c["order"]:
        c["order"].append(name)


if __name__ == "__main__":
    c = load()
    ensure_pages(c)
    for spec in sys.argv[1:]:
        name, page, x, y, w, h, title = spec.split("|")
        add(c, name, page, int(x), int(y), int(w), int(h), title)
    c["launch"] = {"view": "canvas", "page": "identidad"}
    save(c)
    print(json.dumps(c["pages"]), len(c["boards"]))

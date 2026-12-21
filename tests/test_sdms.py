from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from threading import Barrier

from PIL import Image
from pypdf import PdfWriter


def post(api, path, body):
    response = api.post(path, json=body)
    assert response.status_code == 201, response.text
    return response.json()


def references(api):
    zone = post(api, "/zones/", {"nom": "Marrakech", "code_postal": "04000"})
    other = post(api, "/zones/", {"nom": "Rabat", "code_postal": "10000"})
    contact = {
        "nom": "Alaoui", "prenom": "Salma", "telephone": "0600000000",
        "email": "salma@example.com", "adresse": "Rue Exemple",
    }
    client = post(api, "/clients-expediteurs/", contact)
    destinataire = post(api, "/destinataires/", contact)
    livreur_body = {"nom": "Amrani", "prenom": "Omar", "telephone": "0600000001", "vehicule": "Vélo"}
    livreur = post(api, "/livreurs/", {**livreur_body, "id_zone": zone["id"]})
    second = post(api, "/livreurs/", {**livreur_body, "nom": "Samir", "id_zone": zone["id"]})
    hors_zone = post(api, "/livreurs/", {**livreur_body, "id_zone": other["id"]})
    return zone, other, client, destinataire, livreur, second, hors_zone


def colis_body(zone, destinataire):
    return {
        "description": "Manuels scolaires", "ville_destination": "Marrakech",
        "poids": "1.25", "priorite": "HAUTE", "id_destinataire": destinataire["id"],
        "id_zone": zone["id"],
    }


def create_colis(api, zone, client, destinataire):
    return post(api, f"/clients-expediteurs/{client['id']}/colis", colis_body(zone, destinataire))


def assign(api, colis_id, livreur_id):
    return api.patch(f"/colis/{colis_id}/affectation", json={"id_livreur": livreur_id})


def transition(api, colis_id, livreur_id, statut):
    return api.patch(f"/livreurs/{livreur_id}/colis/{colis_id}/statut", json={"statut": statut})


def simultaneous(*actions):
    barrier = Barrier(len(actions))

    def submit(action):
        barrier.wait(timeout=5)
        return action().status_code

    with ThreadPoolExecutor(len(actions)) as pool:
        tasks = [pool.submit(submit, action) for action in actions]
        return [task.result(timeout=10) for task in tasks]


def test_swagger_and_reference_crud(api):
    assert api.get("/docs").status_code == 200
    operations = api.get("/openapi.json").json()["paths"]
    assert "/suivi/{numero_suivi}" in operations
    status_docs = operations["/livreurs/{livreur_id}/colis/{colis_id}/statut"]["patch"]["responses"]
    assert {"200", "403", "404", "409", "422", "500"} <= set(status_docs)
    zone, other, client, destinataire, livreur, _, _ = references(api)
    assert api.get("/zones/", params={"q": "040", "size": 1}).json()["items"] == [zone]
    invalide = api.get("/zones/", params={"size": 0})
    assert invalide.status_code == 422
    assert invalide.json() == {"error": {"code": "VALIDATION_ERROR", "message": "Données invalides"}}
    assert api.get("/zones/", params={"sort": "autre"}).status_code == 422
    absente = api.get("/zones/999")
    assert absente.status_code == 404 and absente.json()["error"]["code"] == "NOT_FOUND"
    doublon = api.post("/zones/", json={"nom": "Doublon", "code_postal": "04000"})
    assert doublon.status_code == 409 and doublon.json()["error"]["code"] == "CONFLICT"
    methode = api.put("/zones/")
    assert methode.status_code == 405 and methode.json()["error"]["code"] == "METHOD_NOT_ALLOWED"
    assert methode.headers["allow"]
    assert api.delete(f"/zones/{zone['id']}").status_code == 409
    assert api.patch(f"/zones/{zone['id']}", json={"nom": None}).status_code == 422
    assert api.patch(f"/zones/{zone['id']}", json={"nom": "Médina"}).json()["nom"] == "Médina"
    for path, resource in [("clients-expediteurs", client), ("destinataires", destinataire), ("livreurs", livreur)]:
        assert api.get(f"/{path}/{resource['id']}").status_code == 200
        assert api.get(f"/{path}/", params={"q": resource["nom"]}).json()["total"] >= 1
        assert api.patch(f"/{path}/{resource['id']}", json={"prenom": "Nour"}).json()["prenom"] == "Nour"
        assert api.delete(f"/{path}/{resource['id']}").status_code == 204
    assert api.delete(f"/zones/{other['id']}").status_code == 409

    duplicate = {key: value for key, value in client.items() if key != "id"}
    post(api, "/clients-expediteurs/", duplicate)
    duplicate["email"] = duplicate["email"].upper()
    assert api.post("/clients-expediteurs/", json=duplicate).status_code == 409


def test_full_delivery_lifecycle(api, tmp_path):
    zone, other, client, destinataire, livreur, second, hors_zone = references(api)
    body = colis_body(zone, destinataire)
    creation_url = f"/clients-expediteurs/{client['id']}/colis"
    assert api.post("/clients-expediteurs/999/colis", json=body).status_code == 404
    assert api.post(creation_url, json={**body, "id_destinataire": 999}).status_code == 404
    assert api.post(creation_url, json={**body, "id_zone": 999}).status_code == 404
    for poids in ("0", "0.001", "-1.00", "NaN"):
        assert api.post(creation_url, json={**body, "poids": poids}).status_code == 422

    colis = create_colis(api, zone, client, destinataire)
    colis_id = colis["id"]
    colis_url = f"/colis/{colis_id}"
    proof_url = f"/livreurs/{second['id']}/colis/{colis_id}/preuve"
    assert colis["statut"] == "CREE" and colis["id_livreur"] is None
    assert colis["poids"] == "1.25"
    assert api.patch(colis_url, json={"numero_suivi": "MANUEL"}).status_code == 422
    assert api.patch(colis_url, json={"statut": "LIVRE"}).status_code == 422
    assert assign(api, colis_id, hors_zone["id"]).status_code == 422
    assert assign(api, colis_id, livreur["id"]).status_code == 200
    assert assign(api, colis_id, second["id"]).status_code == 200
    assert api.patch(f"/livreurs/{second['id']}", json={"id_zone": other["id"]}).status_code == 409
    for path, item in [("clients-expediteurs", client), ("destinataires", destinataire), ("livreurs", second)]:
        assert api.delete(f"/{path}/{item['id']}").status_code == 409
    interdit = transition(api, colis_id, livreur["id"], "COLLECTE")
    assert interdit.status_code == 403 and interdit.json()["error"]["code"] == "FORBIDDEN"
    assert transition(api, colis_id, second["id"], "EN_STOCK").status_code == 409
    assert api.post(proof_url, files={"fichier": ("test.png", b"invalid", "image/png")}).status_code == 409

    assert transition(api, colis_id, second["id"], "COLLECTE").status_code == 200
    assert api.patch(colis_url, json={"description": "Autre"}).status_code == 409
    assert api.patch(colis_url, json={"priorite": "BASSE"}).status_code == 200
    assert api.delete(colis_url).status_code == 409
    assert transition(api, colis_id, second["id"], "CREE").status_code == 409
    for statut in ("EN_STOCK", "EN_TRANSIT"):
        assert transition(api, colis_id, second["id"], statut).json()["statut"] == statut
    assert assign(api, colis_id, livreur["id"]).status_code == 409
    assert transition(api, colis_id, second["id"], "LIVRE").status_code == 422

    wrong_proof_url = f"/livreurs/{livreur['id']}/colis/{colis_id}/preuve"
    files = {"fichier": ("test.png", b"invalid", "image/png")}
    assert api.post(wrong_proof_url, files=files).status_code == 403
    assert api.post(proof_url, files=files).status_code == 422
    assert api.post(proof_url, files={"fichier": ("x.pdf", b"%PDF-1.7\n%%EOF", "application/pdf")}).status_code == 422
    assert api.post(proof_url, files={"fichier": ("large.png", b"x" * (5 * 1024 * 1024 + 1))}).status_code == 422

    png = BytesIO()
    Image.new("RGB", (1, 1)).save(png, format="PNG")
    upload = api.post(proof_url, files={"fichier": ("../../identite.png", png.getvalue(), "image/png")})
    assert upload.status_code == 200, upload.text
    assert upload.json()["preuve_deposee"] is True
    first_file, = tmp_path.iterdir()
    assert first_file.suffix == ".png" and len(first_file.stem) == 32

    jpeg = BytesIO()
    Image.new("RGB", (2, 2)).save(jpeg, format="JPEG")
    assert api.post(proof_url, files={"fichier": ("preuve.jpeg", jpeg.getvalue())}).status_code == 200
    second_file, = tmp_path.iterdir()
    assert second_file.suffix == ".jpg" and not first_file.exists()

    pdf = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=20, height=20)
    writer.write(pdf)
    assert api.post(proof_url, files={"fichier": ("preuve.pdf", pdf.getvalue())}).status_code == 200
    active_file, = tmp_path.iterdir()
    assert active_file.suffix == ".pdf" and not second_file.exists()
    assert transition(api, colis_id, second["id"], "LIVRE").status_code == 200
    assert api.patch(colis_url, json={"priorite": "HAUTE"}).status_code == 409

    historique = api.get(f"{colis_url}/historique").json()
    assert [event["statut"] for event in historique] == [
        "CREE", "CREE", "CREE", "COLLECTE", "EN_STOCK", "EN_TRANSIT", "LIVRE",
    ]
    assert api.post(f"{colis_url}/historique", json={}).status_code == 405
    public = api.get(f"/suivi/{colis['numero_suivi']}").json()
    assert public["statut"] == "LIVRE"
    assert set(public["historique"][-1]) == {"statut", "date_changement"}
    assert "id_client" not in public and "chemin_preuve_livraison" not in public

    filtres = {"q": "manuels", "statut": "LIVRE", "id_zone": zone["id"], "ville": "marrakech",
               "priorite": "BASSE", "id_livreur": second["id"], "sort": "desc", "size": 1}
    page = api.get("/colis/", params=filtres).json()
    assert set(page) == {"items", "total", "page", "size", "pages"}
    assert page["total"] == page["pages"] == 1
    assert page["items"][0]["id"] == colis_id
    assert api.get(f"/clients-expediteurs/{client['id']}/colis").json()["total"] == 1
    assert api.get(f"/livreurs/{second['id']}/colis").json()["total"] == 1
    assert api.get(f"/livreurs/{livreur['id']}/colis").json()["total"] == 0


def test_zone_change_and_delete_cascade(api, database):
    from sqlalchemy import text

    zone, other, client, destinataire, livreur, _, _ = references(api)
    colis_id = create_colis(api, zone, client, destinataire)["id"]
    assert assign(api, colis_id, livreur["id"]).status_code == 200
    changed = api.patch(f"/colis/{colis_id}", json={"id_zone": other["id"]})
    assert changed.json()["id_livreur"] is None
    events = api.get(f"/colis/{colis_id}/historique").json()
    assert len(events) == 3 and "annulée" in events[-1]["commentaire"]
    assert api.delete(f"/colis/{colis_id}").status_code == 204
    with database.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM historique_livraison")) == 0


def test_history_failure_rolls_back_flushed_parcel_and_event(api, monkeypatch, caplog):
    from app.modules.historique.repository import HistoriqueRepository

    zone, _, client, destinataire, livreur, _, _ = references(api)
    colis_id = create_colis(api, zone, client, destinataire)["id"]
    original = HistoriqueRepository.append

    def fail_after_flush(self, *args):
        original(self, *args)
        raise RuntimeError("test interne volontaire")

    monkeypatch.setattr(HistoriqueRepository, "append", fail_after_flush)
    error = assign(api, colis_id, livreur["id"])
    assert error.status_code == 500
    assert error.json() == {"error": {"code": "INTERNAL_ERROR", "message": "Erreur interne du serveur"}}
    assert "RuntimeError" in caplog.text
    assert "test interne volontaire" not in caplog.text
    assert api.get(f"/colis/{colis_id}").json()["id_livreur"] is None
    assert len(api.get(f"/colis/{colis_id}/historique").json()) == 1


def test_racing_writes_are_serialized(api):
    zone, _, client, destinataire, livreur, _, _ = references(api)
    colis_id = create_colis(api, zone, client, destinataire)["id"]
    assert assign(api, colis_id, livreur["id"]).status_code == 200

    def collect():
        return transition(api, colis_id, livreur["id"], "COLLECTE")

    def duplicate_zone():
        return api.post("/zones/", json={"nom": "Course", "code_postal": "77777"})

    assert sorted(simultaneous(collect, collect)) == [200, 409]
    assert sorted(simultaneous(duplicate_zone, duplicate_zone)) == [201, 409]
    assert len(api.get(f"/colis/{colis_id}/historique").json()) == 3


def test_assignment_and_courier_zone_change_are_serialized(api):
    zone, other, client, destinataire, livreur, _, _ = references(api)
    colis_id = create_colis(api, zone, client, destinataire)["id"]

    def claim():
        return assign(api, colis_id, livreur["id"])

    def move():
        return api.patch(f"/livreurs/{livreur['id']}", json={"id_zone": other["id"]})

    assignment, moved = simultaneous(claim, move)
    assert (assignment, moved) in {(200, 409), (422, 200)}
    colis = api.get(f"/colis/{colis_id}").json()
    livreur_apres = api.get(f"/livreurs/{livreur['id']}").json()
    assert colis["id_livreur"] is None or colis["id_zone"] == livreur_apres["id_zone"]


def test_failed_proof_replacement_keeps_previous_file(api, tmp_path, monkeypatch):
    from app.modules.colis.repository import ColisRepository

    zone, _, client, destinataire, livreur, _, _ = references(api)
    colis_id = create_colis(api, zone, client, destinataire)["id"]
    assert assign(api, colis_id, livreur["id"]).status_code == 200
    for statut in ("COLLECTE", "EN_STOCK", "EN_TRANSIT"):
        assert transition(api, colis_id, livreur["id"], statut).status_code == 200
    proof_url = f"/livreurs/{livreur['id']}/colis/{colis_id}/preuve"
    image = BytesIO()
    Image.new("RGB", (2, 2)).save(image, format="PNG")
    files = {"fichier": ("preuve.png", image.getvalue())}
    assert api.post(proof_url, files=files).status_code == 200
    initial_files = set(tmp_path.iterdir())
    original = ColisRepository.update

    def fail_after_flush(self, *args):
        original(self, *args)
        raise RuntimeError("échec volontaire après enregistrement du fichier")

    monkeypatch.setattr(ColisRepository, "update", fail_after_flush)
    assert api.post(proof_url, files=files).status_code == 500
    assert set(tmp_path.iterdir()) == initial_files
    assert api.get(f"/colis/{colis_id}").json()["preuve_deposee"] is True
